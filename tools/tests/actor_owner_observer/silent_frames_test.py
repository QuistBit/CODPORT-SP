"""A suspended tick, reentrant packet boundary and one catch-up publication."""
from silent_frames import decode
from slice_intervals import HEADER, RECORD


def trace(events):
    rows = sorted(events, key=lambda x: x[0])
    return HEADER.pack(3, len(rows), 512, 20, 1000) + b"".join(RECORD.pack(*row) for row in rows)


def test():
    rows = []
    def mark(t, k, val, thread=1):
        rows.append((t, thread, k, val))
    def span(begin, end, k, k2, arg, arg2=None):
        mark(begin, k, arg)
        mark(end, k2, arg if arg2 is None else arg2)
    span(1, 3, 11, 12, 0)
    span(4, 110, 7, 10, 1)
    span(10, 18, 2, 3, 0, 50)
    mark(16, 28, 50)
    span(21, 30, 13, 14, 50)
    span(22, 28, 21, 22, 100)
    mark(23, 29, 1)
    mark(29, 25, 1)
    span(33, 37, 26, 27, 1)
    span(41, 50, 2, 3, 50, 100)
    span(42, 46, 23, 24, 100)
    mark(47, 28, 100)
    span(60, 96, 2, 3, 100, 200)
    span(63, 70, 23, 24, 150)
    mark(72, 28, 150)
    span(74, 87, 23, 24, 200)
    mark(80, 29, 2)
    span(81, 85, 26, 27, 2)
    mark(92, 28, 200)
    for t in (20, 36, 52, 68, 84):
        mark(t, 1, 0, 2)
    measured = decode(trace(rows), include_cadence=True)
    assert measured["logical_ms"] == [100, 200] and measured["tick_service_ms"]["n"] == 3
    assert measured["qpc"] == [16, 92] and measured["renderer_fps"] == 62.5
    # Total = 2 + 9 + 4 + 9 + 32. The packet inside GAME 200 adds zero.
    assert measured["tick_service_ms"]["mean"] == 56 / 3
    cadence = measured["cadence"]
    assert cadence["completed_ticks"] == 3 and cadence["wall_seconds"] == 0.076
    assert cadence["active_ticks_over_logical_period"] == cadence["renderer_intervals_over_60hz"] == 0
    assert cadence["server_entries_with_multiple_window_completions"] == 1
    assert cadence["max_window_completions_per_entry"] == 2
    assert cadence["renderer_intervals"] == 4 and cadence["continuous_server_over_60hz_frame"] == 1
    slower = [(t * 4, tid, kind, val) for t, tid, kind, val in rows]
    cadence = decode(trace(slower), include_cadence=True)["cadence"]
    assert cadence["active_ticks_over_logical_period"] > 0 and cadence["renderer_intervals_over_60hz"] == 4
    buckets = measured["exclusive_ms"]
    assert buckets["game_frame_calls"]["mean"] == 30 / 3
    assert buckets["incoming_packets"]["mean"] == 4 / 3
    assert measured["longest_server_service_ms"] == 32
    for reject in ([(t,tid,k,v) for t,tid,k,v in rows if not (k==28 and v==150)],
                   rows + [(75, 1, 28, 150)], rows + [(45, 1, 29, 1)]):
        try:
            decode(trace(reject))
        except ValueError:
            continue
        raise AssertionError("Accepted a malformed route or catch-up boundary")
    print("Silent route, catch-up completion, asynchronous frames and nested packet accounting verified")


if __name__ == "__main__":
    test()

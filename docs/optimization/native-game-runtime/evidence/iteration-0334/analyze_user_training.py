import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

FRAME = re.compile(
    r"\[OPT_FRAME\] stage=(\w+) epoch=(\d+) first=(\d+) last=(\d+) hz=(\d+) "
    r"ticks=(\d+) calls=(\d+) paused=(\d+) failed=(\d+) sum_ticks=(\d+) "
    r"max_tick_ticks=(\d+) max_call_ticks=(\d+)"
)


def analyze(path):
    data = path.read_bytes()
    lines = data.decode("utf-8", errors="replace").splitlines()
    report = "\n".join(lines)
    start = re.search(r"\[GSC R77\] started at game time (\d+)ms", report)
    fail = re.search(r"\[native frame\] tick=(\d+) failed phase=(\d+)", report)
    assert start and fail and "got1carbine" in report and "got2carbine" not in report
    start, (failed, phase) = int(start[1]), tuple(map(int, fail.groups()))
    stages = defaultdict(list)
    for line in lines:
        match = FRAME.fullmatch(line)
        if not match:
            continue
        name, *values = match.groups()
        epoch, first, last, hz, ticks, calls, paused, refused, total, peak, call_peak = map(int, values)
        if first >= start and last < failed:
            stages[name].append((epoch, first, last, hz, ticks, calls, paused, refused, total, peak, call_peak))
    result = {}
    for name, rows in stages.items():
        worst = max(rows, key=lambda row: row[9] / row[3])
        ticks = sum(row[4] for row in rows)
        result[name] = dict(windows=len(rows), ticks=ticks, calls=sum(row[5] for row in rows),
            mean_ms=round(sum(row[8] / row[3] * 1000 for row in rows) / ticks, 6),
            max_tick_ms=round(worst[9] / worst[3] * 1000, 6), peak_window_ms=list(worst[1:3]))
    outliers = {}
    for name in ("game", "gsc", "native", "course", "actors", "bucket_vm"):
        row = next(row for row in stages[name] if row[1:3] == (112300, 112500))
        outliers[name] = round(row[9] / row[3] * 1000, 6)
    return dict(raw_bytes=len(data), raw_sha256=hashlib.sha256(data).hexdigest(),
        lines=len(lines), gsc_start_ms=start, failure_host_ms=failed, failure_logical_ms=failed-start, failure_phase=phase,
        first_pickup_marker=True, second_pickup_marker=False, full_server_or_client_frame_samples=False,
        scope="complete logged stage windows before first refusal. Stages are nested elapsed-counter intervals, not additive or exclusive CPU, and separate maxima need not fall on the same tick.",
        actor_count_per_tick_available=False, loaded_GAME_binary_hash_available=False,
        renderer="zink / Turnip / Adreno 840", stages=result,
        worst_game_window=dict(window_ms=[112300, 112500], per_stage_maxima_ms=outliers))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("console", type=Path)
    print(json.dumps(analyze(parser.parse_args().console), indent=2))

"""Intersect slow SwapBuffers intervals with the archived V3 server and GAME calls."""
from bisect import bisect_left, bisect_right
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TRACE = HERE.parents[1] / "typed-faceframe/no-text"
sys.path.insert(0, str(HERE.parents[5] / "tools/tests/actor_owner_observer"))
from silent_frames import decode
from slice_intervals import integrated_time, outside, parse, union


def measure(label):
    path = TRACE / f"{label}-qpc.bin.gz"
    raw = gzip.decompress(path.read_bytes())
    route = decode(raw)
    _, hz, _, spans, swaps, _, _, _, _ = parse(raw)
    lo, hi = route["qpc"]
    swaps = swaps[bisect_left(swaps, lo):bisect_right(swaps, hi)]
    count = len(swaps) - 1
    archived = json.loads((TRACE / f"{label}.json").read_bytes())
    assert count == archived["renderer_frame_ms"]["n"] and [lo,hi] == archived["qpc"]

    def intervals(*names):
        return union([(max(a,lo), min(b,hi)) for name in names for a,b,*_ in spans[name]
                      if a < hi and b > lo])

    game = intervals("game_open", "game_partial", "game_finish")
    packets = intervals("incoming_packet")
    whole = union(intervals("frame", "barrier", "client_slice") + packets)
    # Only the packet portion outside GAME contributes to its own subtotal.
    packet_self = outside(packets, game)
    other_server = outside(whole, game + packet_self)
    components = {"server": whole, "game": game, "packet_self": packet_self,
                  "other_server": other_server}
    cumulative = {key: integrated_time(interval, swaps) for key,interval in components.items()}
    rows = []
    for i,(start,end) in enumerate(zip(swaps,swaps[1:]), 1):
        elapsed = end - start
        assert elapsed > 0
        if elapsed * 30 <= hz:
            continue
        durations = {name: values[i]-values[i-1] for name,values in cumulative.items()}
        assert durations["game"]+durations["packet_self"]+durations["other_server"] == durations["server"] <= elapsed
        rows.append({"swap_interval":i, "start_qpc":start, "end_qpc":end, "duration_qpc":elapsed,
                     **{k+"_qpc":v for k,v in durations.items()}})
    longest = max(rows, key=lambda r:r["duration_qpc"])
    summary = {k:round(sum(r[k] for r in rows)*1000/hz,6) for k in
               ("duration_qpc", "server_qpc", "game_qpc", "packet_self_qpc", "other_server_qpc")}
    return {"source":path.name, "source_gzip_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "hz":hz, "logical_ms":route["logical_ms"], "intervals":count, "over_1000_over_30_ms":len(rows),
            "with_server_overlap":sum(r["server_qpc"]>0 for r in rows),
            "with_game_overlap":sum(r["game_qpc"]>0 for r in rows),
            "server_overlap_percent":round(100*sum(r["server_qpc"] for r in rows)/sum(r["duration_qpc"] for r in rows),4),
            "long_frame_sums_ms":{k.removesuffix("_qpc"):v for k,v in summary.items()},
            "longest_swap_interval":longest["swap_interval"],"long_frames":rows}


if __name__ == "__main__":
    report = {label:measure(label) for label in ("control","candidate")}
    result = HERE / "observations.json"
    if sys.argv[1:] == ["--write"]:
        result.write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    elif sys.argv[1:]:
        raise SystemExit("usage: python verify.py [--write]")
    else:
        assert json.loads(result.read_bytes()) == report
    for label, r in report.items():
        longest = max(r["long_frames"], key=lambda v:v["duration_qpc"])
        print(label, r["over_1000_over_30_ms"], "/", r["intervals"], r["long_frame_sums_ms"],
              "with server/GAME", r["with_server_overlap"], r["with_game_overlap"],
              "longest/frame/server/GAME ms", longest["swap_interval"],
              *(round(longest[k]*1000/r["hz"],4) for k in ("duration_qpc","server_qpc","game_qpc")))

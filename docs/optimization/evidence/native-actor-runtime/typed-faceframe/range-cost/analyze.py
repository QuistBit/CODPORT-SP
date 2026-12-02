"""Replay the exact range expressions removed from the preceding B01 binary."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "tools/tests/actor_owner_observer"))
from silent_frames import decode
from slice_intervals import dist, integrated_time, parse, union

SITES = (
    "read_clone", "face_select", "face_begin", "public_step_read", "public_drain_read",
    "scripted_select", "scripted_sample", "turret_inspect", "controller_prepared_read",
    "controller_step_read", "controller_drain_read", "normal_record_read", "source_publish_read",
    "controller_step_arguments", "public_step_resume_private", "source_publish_arguments",
)

def analyze(folder):
    raw = gzip.decompress((folder / "qpc.bin.gz").read_bytes())
    baseline = decode(raw)
    hz = baseline["qpc_hz"]
    lo, hi = baseline["qpc"]
    first, last = baseline["logical_ms"]
    _, _, _, spans, _, _, _, _, ticks = parse(raw)
    marks = [(q, t) for q, t in ticks if lo <= q <= hi]
    times = [t for _, t in marks[1:]]
    assert times == list(range(first, last+1, 50))
    selected = [t for t in times if (t//50)%8 == ((t//400)*5+3)%8]
    totals = defaultdict(int)
    per_site = {s: {"calls": 0, "measured": 0, "qpc": 0} for s in SITES}
    seen = set()
    cal = set()
    data = gzip.decompress((folder / "ranges.csv.gz").read_bytes())
    for row in csv.DictReader(data.decode("ascii").splitlines()):
        tick = int(row["tick"])
        if tick < first or tick > last:
            continue
        assert int(row["epoch"]) == 1 and not int(row["overlaps"]) and int(row["hz"]) == hz
        site, calls, timed, qpc = row["site"], int(row["calls"]), int(row["timed"]), int(row["self_qpc"])
        assert site in SITES and (tick,site) not in seen
        assert int(row["sampled"]) == (tick in selected) and calls > 0
        assert (timed == calls and qpc > 0) if tick in selected else (timed == qpc == 0)
        seen.add((tick,site))
        cal.add(int(row["calibration_4096"]))
        cell = per_site[site]
        cell["calls"] += calls; cell["measured"] += timed; cell["qpc"] += qpc
        totals[tick] += qpc
    assert len(cal) == 1 and seen
    factor = 1000/hz
    clocks = [q for q, _ in marks]
    def active(names):
        merged = union([(max(a,lo),min(b,hi)) for name in names for a,b,*_ in spans[name] if a < hi and b > lo])
        cumulative = integrated_time(merged, clocks)
        return {t:(y-x)*factor for t,x,y in zip(times,cumulative,cumulative[1:])}
    game = active(("game_open","game_partial","game_finish"))
    server = active(("frame","barrier","client_slice","incoming_packet"))
    removed = [totals[t]*factor for t in selected]
    assert all(0 <= v <= game[t] + .001 for t,v in zip(selected,removed))
    for cell in per_site.values():
        cell["calls_per_logical_tick"] = round(cell["calls"]/len(times),5)
        cell["ms_per_selected_tick"] = round(cell["qpc"]*factor/len(selected),6)
    assert sum(n["qpc"] for n in per_site.values()) == sum(totals.values())
    game_sum = sum(game[t] for t in selected)
    server_sum = sum(server[t] for t in selected)
    return {
        "range_csv_sha256": hashlib.sha256(data).hexdigest(), "usable_engine_trace_sha256": hashlib.sha256(raw).hexdigest(),
        "logical_ms": [first,last], "simulation_ticks": len(times), "timed_ticks": len(selected), "hz": hz,
        "bare_counter_ns": round(next(iter(cal))*1.e9/(hz*4096),3), "unexpected_nested_sites": 0,
        "exact_calls": sum(v["calls"] for v in per_site.values()),
        "measured_calls": sum(v["measured"] for v in per_site.values()),
        "removed_range_ms": dist(removed), "game_ms_same_selected_ticks": round(game_sum/len(selected),6),
        "server_ms_same_selected_ticks": round(server_sum/len(selected),6),
        "game_fraction_percent": round(100*sum(removed)/game_sum,4),
        "server_fraction_percent": round(100*sum(removed)/server_sum,4),
        "sites": per_site,
    }

if __name__ == "__main__":
    report = analyze(HERE)
    if "--write" in sys.argv:
        (HERE/"summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    else:
        assert report == json.loads((HERE/"summary.json").read_bytes())
    print(report["simulation_ticks"], report["timed_ticks"], report["removed_range_ms"], report["server_fraction_percent"])

"""Locate pacing in actual matched ENGINE and CGAME R241 scopes."""
import json
import re
import math
import statistics
from pathlib import Path
from replay import check, r241


def analyse(folder):
    em, engine = r241(folder / "engine.csv.gz")
    gm, game = r241(folder / "cgame.csv.gz")
    check(em["start"] == gm["start"] and em["id"] == gm["id"], "common capture")
    worlds = [e for e in engine if int(e["cg_count"])]
    check(len(worlds) == len(game), "world rows")
    counts = dict(world_rows=len(game), pacing_observed=0, before_cg=0, in_cg_before_prediction=0,
                  in_cg_before_view=0, cg_pace_view_world_swap=0, recorded_a_b_when_cg_pace=0,
                  in_cg_with_positive_server_scope=0, outer_sv_before_cg=0, other=0)
    for e, g in zip(worlds, game):
        check(e["cg0_time"] == g["cg_time"] and e["cg0_stereo"] == g["stereo"], "time/stereo")
        counts["outer_sv_before_cg"] += 0 < int(e["sv_enter"]) <= int(e["sv_exit"]) <= int(g["begin"])
        if not int(e["pace_seen"]):
            continue
        counts["pacing_observed"] += 1
        begin, enter, leave, view, world, end, swap = map(int, (g["begin"], e["pace_qpc_enter"], e["pace_qpc_leave"],
                                                               g["view"], g["world"], g["end"], e["swap_exit"]))
        if leave <= begin:
            counts["before_cg"] += 1
        elif begin <= enter <= leave <= view:
            counts["in_cg_before_view"] += 1
            counts["in_cg_before_prediction"] += leave <= int(g["predict_begin"])
            counts["cg_pace_view_world_swap"] += view <= world <= end <= swap
            counts["recorded_a_b_when_cg_pace"] += 0 < int(g["snap_time"]) < int(g["next_time"])
            counts["in_cg_with_positive_server_scope"] += int(e["server_self"]) > 0
        else:
            counts["other"] += 1
    log = (folder / "console.txt").read_text()
    groups = re.findall(r"\[frame smoothing\] opened=(\d+) partial=(\d+) repeated=(\d+) finished=(\d+) barriers=(\d+) aborted=(\d+)", log)
    counts["map_exit"] = [dict(zip(("opened","partial","repeated","finished","barriers","aborted"), map(int,v))) for v in groups]
    windows = json.loads((folder / "windows.json").read_text())
    counts["within_input_windows"] = {}
    freq, start = int(em["frequency"]), int(em["start"])
    for window in windows:
        exits = [int(e["swap_exit"]) for e in worlds if window["start_ns"] <=
                 (start + int(e["swap_exit"])) * 10**9 // freq < window["end_ns"]]
        intervals = sorted((b-a) * 1000 / freq for a,b in zip(exits,exits[1:]))
        check(intervals and min(intervals) > 0, window["name"])
        counts["within_input_windows"][window["name"]] = dict(intervals=len(intervals),
            p50_ms=round(statistics.median(intervals), 5),
            p95_ms=round(intervals[math.ceil(.95*len(intervals))-1], 5),
            max_ms=round(intervals[-1], 5))
    return counts


if __name__ == "__main__":
    root = Path(__file__).parent
    print(json.dumps({d:analyse(root / d) for d in ("candidate-03-00","candidate-12")}, indent=2))

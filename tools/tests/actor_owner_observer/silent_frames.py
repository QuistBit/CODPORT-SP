"""Measure a normal Training route with both per-tick text profilers disabled."""
from bisect import bisect_left, bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import gzip
import hashlib
import json

from slice_intervals import HEADER, RECORD, dist, integrated_time, outside, parse, union

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from console_log import console_log_path


def decode(raw, *, include_cadence=False):
    version, count, capacity, stride, hz = HEADER.unpack_from(raw)
    if version != 3 or count >= capacity or stride != RECORD.size:
        raise ValueError("Expected a complete unsaturated V3 buffer")
    markers = []
    _, _, _, spans, swaps, _, unfinished, _, ticks = parse(raw, markers)
    if [kind for _, kind in markers] != [1, 2]:
        raise ValueError(f"Expected one ordered pair of gameplay markers, got {markers}")
    a, z = (value for value, _ in markers)
    tick_clocks = [q for q, _ in ticks]
    first, last = bisect_left(tick_clocks, a), bisect_left(tick_clocks, z)
    if first == 0 or last >= len(ticks) or last <= first:
        raise ValueError("Missing a completed simulation tick around a route marker")
    selected = ticks[first - 1:last + 1]
    quantum = selected[1][1] - selected[0][1]
    if quantum <= 0 or any(bq <= aq or bt - at != quantum
                            for (aq, at), (bq, bt) in zip(selected, selected[1:])):
        raise ValueError("Incomplete or repeated logical step within the route")
    clocks = [q for q, _ in selected]
    lo, hi = clocks[0], clocks[-1]
    if any(lo <= t <= hi for _, _, t in unfinished):
        raise ValueError("Unclosed bracket inside the route")
    # Check published simulation time independently of the per-completion marks.
    accounted = []
    completions_by_entry = []
    for start, end, old, new, _ in spans["frame"]:
        if end < lo or start > hi:
            continue
        contained = ticks[bisect_left(tick_clocks, start):bisect_right(tick_clocks, end)]
        if [target for _, target in contained] != list(range(old + quantum, new + 1, quantum)):
            raise ValueError(f"Completed marks disagree with outer SV_Frame: {old}, {new}")
        accounted.extend(q for q, _ in contained if lo <= q <= hi)
        if include_cadence:
            completions_by_entry.append(sum(lo < q <= hi for q, _ in contained))
    if accounted != clocks:
        raise ValueError("A completion mark has no unique enclosing server frame")

    ms = 1000 / hz
    def intervals(names):
        return union([(max(l, lo), min(r, hi)) for name in names for l, r, *_ in spans[name]
                      if l < hi and r > lo])

    calls = intervals(("frame", "barrier", "client_slice"))
    packets = intervals(("incoming_packet",))
    whole = union(calls + packets)
    game = intervals(("game_open", "game_partial", "game_finish"))
    packet_part = outside(packets, game)
    engine_part = outside(whole, game + packet_part)

    def per_tick(regions):
        series = integrated_time(regions, clocks)
        return [v - u for u, v in zip(series, series[1:])]

    active = per_tick(whole)
    categories = {"game_frame_calls": per_tick(game), "incoming_packets": per_tick(packet_part),
                  "other_server": per_tick(engine_part)}
    for ix, total in enumerate(active):
        if sum(part[ix] for part in categories.values()) != total:
            raise ValueError(f"Inconsistent exclusive partition at {selected[ix + 1][1]}")
    presents = swaps[bisect_left(swaps, lo):bisect_right(swaps, hi)]
    frames = dist([(y - x) * ms for x, y in zip(presents, presents[1:])])
    if frames.get("n", 0) < 2:
        raise ValueError("Missing renderer frames")
    by_frame = []
    cuts = intervals(("cap_wait",))
    cut_starts = [a for a, _ in cuts]
    for left, right, *_ in spans["main"]:
        if left < hi and right > lo:
            l, r = max(left, lo), min(right, hi)
            ix = bisect_left(cut_starts, l)
            relevant = cuts[max(0, ix - 1):bisect_right(cut_starts, r)]
            by_frame.extend((b-a)*ms for a, b in outside([(l, r)], relevant))
    result = {"trace_records": count, "qpc_hz": hz, "marker_qpc": [a, z], "qpc": [lo, hi],
            "logical_ms": [selected[1][1], selected[-1][1]], "quantum_ms": quantum,
            "tick_service_ms": dist([x * ms for x in active]),
            "exclusive_ms": {k: dist([x * ms for x in v]) for k, v in categories.items()},
            "longest_server_service_ms": max(b - a for a, b in whole) * ms,
            "main_runs_excluding_frame_cap_ms": dist(by_frame),
            "renderer_frame_ms": frames, "renderer_fps": 1000 / frames["mean"],
            "spawn_ms": (spans["spawn"][0][1] - spans["spawn"][0][0]) * ms if spans["spawn"] else None}
    if include_cadence:
        gaps = [right - left for left, right in zip(clocks, clocks[1:])]
        frame_gaps = [right - left for left, right in zip(presents, presents[1:])]
        result["cadence"] = {
            "completed_ticks": len(gaps),
            "wall_seconds": (hi - lo) / hz,
            "completed_per_wall_second": len(gaps) * hz / (hi - lo),
            "completion_spacing_ms": {key: value for key, value in dist([x * ms for x in gaps]).items()
                                      if key != "over2"},
            "continuous_server_over_60hz_frame": sum((end - start) * 60 > hz for start, end in whole),
            "active_ticks_over_logical_period": sum(x * 1000 > hz * quantum for x in active),
            "server_entries_with_multiple_window_completions": sum(n > 1 for n in completions_by_entry),
            "max_window_completions_per_entry": max(completions_by_entry),
            "renderer_intervals": len(frame_gaps),
            "renderer_intervals_over_60hz": sum(x * 60 > hz for x in frame_gaps),
            "renderer_intervals_over_two_60hz_periods": sum(x * 30 > hz for x in frame_gaps),
        }
    return result


def sampled(result, memory, cpu):
    lo, hi = result["qpc"]
    def window(data):
        columns = data["columns"]
        return [dict(zip(columns, row)) for row in data["samples"]
                if lo <= row[0] * result["qpc_hz"] / 1e9 <= hi]
    mem = window(memory)
    ticks = window(cpu)
    if len(ticks) < 2 or len(mem) < 2:
        raise ValueError("Missing external process samples")
    delta = lambda key: ticks[-1][key] - ticks[0][key]
    total = delta("system_kernel_incl_idle") + delta("system_user")
    game = delta("game_kernel") + delta("game_user")
    return {"peak_working_set_mib": max(r["working_set"] for r in mem) / 1048576,
            "peak_private_mib": max(r["private_usage"] for r in mem) / 1048576,
            "cpu_other_percent": 100 * (total - delta("system_idle") - game) / total,
            "cpu_game_percent": 100 * game / total}


def route_receipt(run):
    raw_log = console_log_path(run / "profile").read_bytes()
    lines = raw_log.decode("latin1").splitlines()
    if any("[GSC_TICK]" in row or "[OPT_FRAME]" in row for row in lines):
        raise ValueError("Text profiling occurred during the route")
    settings = {"g_cod1FrameProfile": 0, "sv_gscTickProfile": 0,
                "sv_framerate_smoothing": 1, "g_cod1GscStackVm": 1,
                "g_cod1SharedDObj": 0, "cg_cod1SharedDObjRender": 0, "cg_cod1SharedDObjCompare": 0}
    observed = {}
    for name, value in settings.items():
        matches = [row for row in lines if f'"{name}" is:"{value}^7"' in row]
        if not matches:
            raise ValueError(f"Missing readback for {name}")
        observed[name] = matches[0]
    moves = [row for row in lines if row.startswith("Cvar_Set2: g_debugMove ")]
    if not moves or any(row != "Cvar_Set2: g_debugMove 0" for row in moves):
        raise ValueError("Unexpected movement diagnostics")
    observed["g_debugMove"] = moves[-1]
    route = json.loads((run / "result.json").read_bytes())
    if not route["ok"] or route["exit"] != 0:
        raise ValueError("Unfinished normal route")
    steps = route["steps"]
    required = ["Foley briefing", "first M1 confirmed by original script",
                "second M1 confirmed by original script", "Moody gave the next range instruction"]
    advance = iter(steps)
    if not all(item in advance for item in required):
        raise ValueError("Missing a normal input checkpoint")
    modules = json.loads((run / "modules.json").read_bytes())
    return {"log_sha256": hashlib.sha256(raw_log).hexdigest(), "setting_readbacks": observed,
            "profile_records": 0, "required_steps": required, "exit": route["exit"],
            "startup": json.loads((run / "stage6-settings.json").read_bytes()), "modules": modules}

def record(folder, label, run):
    folder.mkdir(parents=True, exist_ok=True)
    raw = (run / "timestamps.bin").read_bytes()
    result = decode(raw)
    receipt = route_receipt(run)
    usable = HEADER.size + result["trace_records"] * RECORD.size
    streams = {name: (run / f"{name}.json").read_bytes() for name in ("memory", "cpu")}
    result.update(sampled(result, json.loads(streams["memory"]), json.loads(streams["cpu"])))
    result["modules"] = receipt["modules"]
    # Keep the previous run intact if capture validation or encoding fails.
    # Install the summary last so replay can detect an interrupted replacement.
    with TemporaryDirectory(dir=folder) as temporary:
        staged = Path(temporary)
        (staged / f"{label}-qpc.bin.gz").write_bytes(gzip.compress(raw[:usable], mtime=0))
        for name, data in streams.items():
            (staged / f"{label}-{name}.json.gz").write_bytes(gzip.compress(data, mtime=0))
        (staged / f"{label}-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf8")
        summary = staged / f"{label}.json"
        summary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
        for output in staged.iterdir():
            if output != summary:
                output.replace(folder / output.name)
        summary.replace(folder / summary.name)
    return result


def replay(folder, label):
    load = lambda ending: gzip.decompress((folder / f"{label}-{ending}.gz").read_bytes())
    actual = decode(load("qpc.bin"))
    actual.update(sampled(actual, json.loads(load("memory.json")), json.loads(load("cpu.json"))))
    expected = json.loads((folder / f"{label}.json").read_bytes())
    receipt = json.loads((folder / f"{label}-receipt.json").read_bytes())
    actual["modules"] = receipt["modules"]
    assert receipt["exit"] == receipt["profile_records"] == 0
    assert receipt["startup"]["shared_render"] == receipt["startup"]["debug_move"] == 0
    assert receipt["startup"]["g_cod1GscStackVm"] == receipt["startup"]["sv_framerate_smoothing"] == 1
    for key, value in actual.items():
        if expected[key] != value:
            raise ValueError(f"Mismatch in {label}/{key}")
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("label")
    parser.add_argument("--record", type=Path)
    options = parser.parse_args()
    if options.record:
        record(options.folder, options.label, options.record)
    r = replay(options.folder, options.label)
    print(r["logical_ms"], r["tick_service_ms"], r["renderer_fps"])

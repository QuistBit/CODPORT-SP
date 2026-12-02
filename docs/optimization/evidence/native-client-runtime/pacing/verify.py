"""Replay paired scheduler phase and sleep captures."""
import json
from pathlib import Path
from statistics import fmean
from measure_sleep import inspect, read_capture
from client_frame_trace import analyze, join

HERE = Path(__file__).resolve().parent
MATRIX = HERE.parent / "training/matrix"


def separate_draw_intervals(engine, cgame):
    meta, rows = join(engine, cgame)
    scale = 1000 / meta["frequency"]
    groups = {"up_to_22_ms": [], "over_22_ms": []}
    for (previous, _), (current, _) in zip(rows, rows[1:]):
        if int(current["frame"]) != int(previous["frame"]) + 1:
            continue
        sample = lambda key: int(current[key])
        old_swap, new_swap = int(previous["swap_exit"]), sample("swap_exit")
        cap_enter, cap_exit, draw = (sample(key) for key in ("cap_enter", "cap_exit", "draw_qpc_enter"))
        if not old_swap <= cap_enter <= cap_exit <= draw <= new_swap:
            raise ValueError("Misordered QPC boundaries")
        elapsed = (new_swap - old_swap) * scale
        row = {"whole": elapsed, "before_cap": (cap_enter - old_swap) * scale,
               "cap": (cap_exit - cap_enter) * scale, "cap_end_to_draw": (draw - cap_exit) * scale,
               "draw_to_swap": (new_swap - draw) * scale, "server_self": sample("server_self") * scale,
               "secondary_wait_self": sample("draw_wait_self") * scale}
        groups["over_22_ms" if elapsed > 22 else "up_to_22_ms"].append(row)
    return {name: {"count": len(items), "mean_ms": {key: fmean(row[key] for row in items) for key in items[0]}
                   if items else {}} for name, items in groups.items()}


def report():
    results = {}
    for label in ("legacy", "single"):
        active = {}
        for engine in sorted((MATRIX / f"{label}-s1-r0").glob("**/*-engine.csv.gz")):
            cg = engine.with_name(engine.name.replace("-engine.", "-cgame."))
            rates = {int(row["maxfps"]) for row in read_capture(engine)[1] if row["partial"] == "0"}
            if len(rates) != 1:
                raise ValueError(f"More than one measured rate for {engine}")
            rate, = rates
            if str(rate) in active:
                raise ValueError(f"Repeated evidence window for {label}/{rate}")
            active[str(rate)] = {"file": engine.name, "wait": inspect(engine), "frame": analyze(engine, cg, rate)}
            if rate == 60:
                active[str(rate)]["draw_interval_parts"] = separate_draw_intervals(engine, cg)
        if set(active) != {"60", "90", "120"}:
            raise ValueError(f"Missing pacing windows for {label}")
        results[label] = active
    return results


if __name__ == "__main__":
    data = report()
    if data != json.loads((HERE / "wait-and-phases.json").read_bytes()):
        raise SystemExit("Replayed frame timings differ")
    for label, modes in data.items():
        for rate, row in modes.items():
            print(label, rate, row["wait"]["secondary_wait_calls"], row["frame"]["swap_return_ms"]["p99"])

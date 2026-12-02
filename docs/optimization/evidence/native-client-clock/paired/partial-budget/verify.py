"""Localize the spent draw allowance using recorded R241 data and millisecond timestamps."""
import argparse
import bisect
from collections import Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import statistics

HERE = Path(__file__).resolve().parent
PAIRED = HERE.parent


def authenticated(run, receipt, name):
    raw = (run / name).read_bytes()
    lf = raw.replace(b"\r\n", b"\n") if name.endswith(".txt") else raw
    possible = (raw, lf, lf.replace(b"\n", b"\r\n")) if name.endswith(".txt") else (raw,)
    if not any(hashlib.sha256(data).hexdigest() == receipt["files"][name] for data in possible):
        raise ValueError(f"{run.name}: {name} differs from capture receipt")
    return raw


def trace(run, receipt, name):
    lines = gzip.decompress(authenticated(run, receipt, name)).decode("ascii").splitlines()
    meta = dict(item.split("=", 1) for item in lines[0][1:].split(","))
    rows = list(csv.DictReader(lines[1:-1]))
    assert (meta["overflow"], meta["invalid"], int(meta["count"])) == ("0", "0", len(rows))
    assert lines[-1] == f"#END,id={meta['id']},rows={len(rows)}"
    return meta, rows


def distribution(values):
    ordered = sorted(values)
    return {"p50": round(statistics.median(ordered), 4),
            "p95": round(ordered[math.ceil(.95 * len(ordered)) - 1], 4)}


def analyze(mode):
    run = PAIRED / ("candidate-" + mode)
    receipt = json.loads((run / "receipt.json").read_bytes())
    e_meta, engine = trace(run, receipt, "engine.csv.gz")
    c_meta, cgame = trace(run, receipt, "cgame.csv.gz")
    for key in ("pid", "id", "map", "start", "frequency"):
        assert e_meta[key] == c_meta[key]
    assert e_meta["cg_lost"] == "0" and e_meta["cg_ack"] == "1"
    console = authenticated(run, receipt, "console.txt").decode()
    line, = re.findall(r"\[frame smoothing\] ([^\r\n]+)", console)
    lifecycle = {k: int(n) for k, n in re.findall(r"(\w+)=(\d+)", line)}
    hz = int(e_meta["frequency"])
    def ms(ticks):
        return ticks * 1000.0 / hz

    begins = [int(c["begin"]) for c in cgame]
    assert begins == sorted(set(begins))
    used = set()
    counts = Counter()
    histogram = Counter()
    wait, residue, before_predict, durations, margin = [], [], [], [], []
    for e in engine:
        if any(int(e[key]) != val for key, val in
               (("partial", 0), ("mask", 255), ("cg_count", 1), ("state", 8), ("keycatchers", 0))):
            continue
        start, end = int(e["cg0_begin"]), int(e["cg0_end"])
        i = bisect.bisect_left(begins, start)
        if i >= len(cgame) or not (start <= begins[i] <= int(cgame[i]["end"]) <= end):
            raise ValueError(f"unmatched engine frame {e['frame']}")
        assert i not in used and (i+1 == len(cgame) or begins[i+1] > end)
        used.add(i)
        c = cgame[i]
        counts["matched_active_complete"] += 1
        if int(c["next_time"]) <= int(c["snap_time"]):
            continue
        counts["with_future_B"] += 1
        budget = int(e["slice_budget_ms"])
        histogram[budget] += 1
        if budget <= 0:
            continue
        counts["positive_budget"] += 1
        assert int(e["pace_seen"]) == 1
        ep, xp = int(e["pace_qpc_enter"]), int(e["pace_qpc_leave"])
        assert int(e["sv_enter"]) <= int(e["sv_exit"]) <= ep <= xp <= start <= begins[i]
        elapsed = (int(e["pace_exit_ms"]) - int(e["pace_entry_ms"])) % 2**32
        counts["wait_ms_ge_budget"] += elapsed >= budget
        counts["wait_ms_gt_budget"] += elapsed > budget
        counts["pending_at_sv_exit"] += int(e["pending_before_draw"]) != 0
        qwait = ms(xp - ep)
        gap = ms(begins[i] - int(e["sv_exit"]))
        wait.append(qwait)
        durations.append(gap)
        residue.append(gap - qwait)
        margin.append(budget - elapsed)
        prediction = int(c["predict_begin"])
        assert begins[i] <= prediction <= int(c["end"])
        # Pessimistic bracket: server ENTRY precedes offering, and prediction follows trap 252.
        pre_predict_work = ms(prediction - int(e["sv_enter"])) - qwait
        before_predict.append(pre_predict_work)
        counts["bracket_without_wait_under_budget_minus_1ms"] += pre_predict_work < budget - 1
    return {"input_module": receipt["modules"]["modules"]["WolfSP.exe"],
            "engine_csv_gz_sha256": receipt["files"]["engine.csv.gz"],
            "cgame_csv_gz_sha256": receipt["files"]["cgame.csv.gz"],
            "lifecycle": lifecycle, "counts": dict(counts),
            "budget_ms_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "wait_qpc_ms": distribution(wait), "sv_exit_to_cg_begin_ms": distribution(durations),
            "sv_exit_to_cg_begin_minus_wait_ms": distribution(residue),
            "sv_enter_to_predict_begin_minus_wait_ms": distribution(before_predict),
            "budget_minus_wait_timer_ms": distribution(margin)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", action="store_true", dest="display")
    settings = parser.parse_args()
    result = {mode: analyze(mode) for mode in ("00", "10", "11")}
    if settings.display:
        print(json.dumps(result, indent=2))
    else:
        assert result == json.loads((HERE / "observations.json").read_bytes())
        print("Three paired captures, checksums and budget bounds verified.")

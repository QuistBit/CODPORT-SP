"""Check the original command clock across consecutive coherent WGL observations."""
import csv
import gzip
import json
import math
import statistics
import struct
from pathlib import Path


def wrapped(deg):
    return (deg + 180) % 360 - 180


def describe(values):
    ordered = sorted(values)
    return dict(count=len(values), median=round(statistics.median(values), 8),
                p95=round(ordered[math.ceil(.95 * len(values)) - 1], 8), max=round(max(values), 8))


def summarise(pairs):
    prior = sum(prev["cg_ms"] == curr["cmd_ms"] for prev, curr in pairs)
    sequence = sum(int(curr["cmd_before"]) - int(prev["cmd_before"]) == 1 for prev, curr in pairs)
    errors = []
    field28 = []
    for prev, curr in pairs:
        old, new = (bytes.fromhex(row["cmd_bytes"]) for row in (prev, curr))
        theta = lambda row: math.degrees(math.atan2(float(row["forward_y"]), float(row["forward_x"])))
        word_yaw = lambda buf: struct.unpack_from("<I", buf, 12)[0] * 360 / 65536
        delta = wrapped(theta(curr) - theta(prev))
        errors.append(abs(wrapped(delta - wrapped(word_yaw(new) - word_yaw(old)))))
        field28.append(abs(wrapped(struct.unpack_from("<f", new, 28)[0] - theta(prev))))
    return dict(pairs=len(pairs), sequential_commands=sequence, command_matches_prior_cg=prior,
                delta_view_minus_delta_slot12_deg=describe(errors), slot28_minus_prior_view_deg=describe(field28))


def check(base):
    with gzip.open(base / "swap.csv.gz", "rt") as f:
        rows = list(csv.DictReader(f))
    assert all(r["cmd_before"] == r["cmd_after"] and r["cmd_coherent"] == "1" and
               r["cg_ms"] == r["cl_ms"] == r["refdef_ms"] for r in rows)
    bounds = json.loads((base / "windows.json").read_text())
    def stamp(r):
        return int(r["present_qpc"]) * 10**9 // int(r["hz"])
    all_pairs = list(zip(rows, rows[1:]))
    result = {"all": summarise(all_pairs)}
    for w in bounds:
        result[w["name"]] = summarise([(a, b) for a, b in all_pairs
                                      if w["start_ns"] <= stamp(a) and stamp(b) < w["end_ns"]])
    assert result["all"]["pairs"] == result["all"]["sequential_commands"] == result["all"]["command_matches_prior_cg"]
    return result


if __name__ == "__main__":
    print(json.dumps(check(Path(__file__).parent / "retail-command"), indent=2))

"""Compare B02 and B03 GAME transaction routing through the second M1.

The B02 observer and ordered-input key are kept unchanged. Classify the old
route as well as the new one to isolate commands that moved to the sparse
dispatcher. All QPC values cover the whole GAME transaction.
"""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import hashlib
import gzip
import json
from pathlib import Path
import runpy
import struct


HERE = Path(__file__).resolve().parent
previous = runpy.run_path(str(HERE.parent / "stage-2/compare-gsc-command-seam.py"))


def label(row):
    if row[2]:
        return "native"
    return "compatibility " + (row[3] if row[3] != "none" else "unclassified")


def family(key):
    kind, method, node = key[:3]
    if kind == 1 and method == 2 and 1610 <= node <= 1614:
        return "generic eye SET"
    if kind == 2:
        return "FACE provider"
    return f"provider {kind} method {method}"


def totals(actors):
    counts = Counter((family(r[0]), label(r), r[0][-1]) for rows in actors.values() for r in rows)
    return [{"family": f, "route": route, "accepted": accepted, "count": n}
            for (f, route, accepted), n in sorted(counts.items())]


def eyes_by_actor(actors):
    counts = Counter((owner, gen, label(row), row[0][-1])
                     for (owner, gen), rows in actors.items() for row in rows
                     if family(row[0]) == "generic eye SET")
    return [{"owner": owner, "generation": gen, "route": route, "accepted": ok, "count": n}
            for (owner, gen, route, ok), n in sorted(counts.items())]


def flagged_weights(actors):
    counts=Counter()
    for rows in actors.values():
        for key,*_ in rows:
            if key[1] not in (6,11,12,16):
                continue
            weight=struct.unpack("<f",struct.pack("<I",key[4]))[0]
            category="zero" if weight==0 else "positive below .001" if 0<weight<.001 else "other"
            counts[category]+=1
    return {s:counts[s] for s in ("zero","positive below .001","other")}


def eye_tick_cost(path):
    """Inclusive transaction wall time on ticks where this actor issued eye SET."""
    sums = defaultdict(lambda: defaultdict(list))
    pattern = previous["PATTERN"]
    with (gzip.open if path.suffix == ".gz" else open)(path, "rb") as stream:
        for line in stream:
            if line.startswith(b"z:        got2carbine"):
                break
            m = pattern.search(line)
            if not m or m[4] != b"1" or m[5] != b"2" or not 1610 <= int(m[6]) <= 1614 or m[14] != b"1":
                continue
            sums[int(m[2]), int(m[3])][int(m[1])].append(1000 * int(m[15]) / int(m[16]))
    return [{"owner": owner, "generation": gen, "active_ticks": len(ticks),
             "calls_per_tick": dict(sorted(Counter(map(len,ticks.values())).items())),
             "sum_on_active_ticks_ms": previous["percentiles"]([sum(v) for v in ticks.values()])}
            for (owner,gen),ticks in sorted(sums.items())]


def compare(before, after, routing_only=False):
    a, _ = previous["read"](before)
    b, _ = previous["read"](after)
    report = {"b02_sha256": hashlib.sha256(before.read_bytes()).hexdigest(),
              "b03_sha256": hashlib.sha256(after.read_bytes()).hexdigest(),
              "b02_calls": sum(map(len, a.values())), "b03_calls": sum(map(len, b.values())),
              "b02_routes": totals(a), "b03_routes": totals(b),
              "b02_eyes": eyes_by_actor(a), "b03_eyes": eyes_by_actor(b),
              "b02_flagged_inputs": flagged_weights(a), "b03_flagged_inputs": flagged_weights(b)}
    if routing_only:
        return report
    timings = defaultdict(list)
    matched = 0
    for actor in sorted(set(a) & set(b)):
        left, right = a[actor], b[actor]
        matcher = SequenceMatcher(None, [r[0] for r in left], [r[0] for r in right], autojunk=False)
        for i, j, length in matcher.get_matching_blocks():
            matched += length
            for delta in range(length):
                old, new = left[i + delta], right[j + delta]
                if new[0][-1]:
                    timings[family(new[0]), label(old), label(new)].append((old[1], new[1]))
    summary = []
    for (case, old, new), pairs in sorted(timings.items()):
        summary.append({"family": case, "before": old, "after": new, "matched": len(pairs),
                        "b02_ms": previous["percentiles"]([v[0] for v in pairs]),
                        "b03_ms": previous["percentiles"]([v[1] for v in pairs])})
    report.update(b02_eye_ticks=eye_tick_cost(before), b03_eye_ticks=eye_tick_cost(after),
                  ordered_matching_calls=matched, paired_transactions=summary)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("b02", type=Path)
    parser.add_argument("b03", type=Path)
    parser.add_argument("--routing-only", action="store_true",
                        help="omit QPC comparisons for a run with an additional observer")
    args = parser.parse_args()
    print(json.dumps(compare(args.b02, args.b03, args.routing_only), indent=2))


if __name__ == "__main__":
    main()

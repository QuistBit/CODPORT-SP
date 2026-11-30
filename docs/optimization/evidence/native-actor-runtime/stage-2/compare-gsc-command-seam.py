"""Summarize GSC transaction timings from two route logs or their filtered gzip extracts.

Within each actor allocation, match maximal ordered runs of equal operations.
The key contains the dispatcher, method, target, stop ordinal, exact three
numeric arguments, notification-name hash, most recent course assignment, and acceptance status. Tick numbers
may differ between runs with physical player input.
"""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import median

PATTERN = re.compile(
    rb"\[GSC seam\] t=(\d+) owner=(\d+) gen=(\d+) k=(\d+) m=(\d+) n=(\d+) stop=(\d+)"
    rb" w=([0-9a-fA-F]+) b=([0-9a-fA-F]+) rate=([0-9a-fA-F]+) name=([0-9a-fA-F]+)"
    rb" direct=([01]) compat=(.*?) ok=([01]) ticks=(\d+) hz=(\d+)"
)
ASSIGNMENT = re.compile(rb"\[runner course goal\] owner=(\d+)/(\d+) tick=\d+ serial=\d+ step=(\d+)")


def read(path):
    actors = defaultdict(list)
    routes = Counter()
    assignments = {}
    total = 0
    data = (gzip.open if path.suffix == ".gz" else open)(path, "rb")
    with data as lines:
        for line in lines:
            if line.startswith(b"z:        got2carbine"):
                break
            assignment = ASSIGNMENT.search(line)
            if assignment:
                owner, gen, step = map(int, assignment.groups())
                assignments[(owner, gen)] = step
                continue
            m = PATTERN.search(line)
            if not m:
                continue
            fields = m.groups()
            tick, owner, generation = (int(value) for value in fields[:3])
            key = (tuple(int(value) for value in fields[3:7])
                   + tuple(int(value, 16) for value in fields[7:11])
                   + (assignments.get((owner, generation), 0), int(fields[13])))
            direct = fields[11] == b"1"
            compat = fields[12].decode("ascii")
            ticks, hz = int(fields[14]), int(fields[15])
            if not hz:
                raise ValueError(f"zero QPC frequency at game tick {tick}")
            actors[(owner, generation)].append((key, 1000*ticks/hz, direct, compat))
            routes[(direct, compat, key[-1])] += 1
            total += 1
    if not total:
        raise ValueError(f"No GSC seam measurements in {path}")
    return actors, routes


def archive(path, output):
    reached = False
    count = 0
    with open(path, "rb") as log, open(output, "xb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as saved:
            for line in log:
                if line.startswith(b"z:        got2carbine"):
                    reached = True
                    saved.write(line.strip() + b"\n")
                    break
                marker = PATTERN.search(line)
                if marker:
                    saved.write(marker.group() + b"\n")
                    count += 1
                else:
                    assignment = ASSIGNMENT.search(line)
                    if assignment:
                        saved.write(assignment.group() + b"\n")
    if not reached or not count:
        output.unlink()
        raise ValueError(f"Missing command observations or second M1 marker in {path}")


def percentiles(times):
    times = sorted(times)
    if not times:
        return {}
    return {"mean_ms": sum(times)/len(times), "p50_ms": median(times),
            "p95_ms": times[math.ceil(.95*len(times))-1], "max_ms": times[-1]}


def compare(control_path, candidate_path):
    control, _ = read(control_path)
    candidate, routes = read(candidate_path)
    classes = defaultdict(list)
    method_direct = defaultdict(list)
    owners = []
    for actor in sorted(control.keys() | candidate.keys()):
        a, b = control[actor], candidate[actor]
        keys_a = [r[0] for r in a]
        keys_b = [r[0] for r in b]
        matcher = SequenceMatcher(None, keys_a, keys_b, autojunk=False)
        aligned = matched_direct = 0
        for first_a, first_b, length in matcher.get_matching_blocks():
            for i in range(length):
                row_a, row_b = a[first_a+i], b[first_b+i]
                aligned += 1
                if not row_b[0][-1]:
                    continue
                label = "direct" if row_b[2] else ("compatibility " + row_b[3])
                pair = row_a[1], row_b[1]
                classes[label].append(pair)
                if row_b[2]:
                    matched_direct += 1
                    method_direct[row_b[0][1]].append(pair)
        owners.append({"owner": actor[0], "generation": actor[1], "control_rows": len(a),
                       "candidate_rows": len(b), "matched": aligned, "matched_accepted_direct": matched_direct})

    def pair_stats(pairs):
        return {"matched": len(pairs), "control": percentiles([x[0] for x in pairs]),
                "candidate": percentiles([x[1] for x in pairs]),
                "median_paired_delta_ms": median([y-x for x, y in pairs])}

    return {
        "control_file_sha256": hashlib.sha256(control_path.read_bytes()).hexdigest(),
        "candidate_file_sha256": hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
        "control_rows": sum(x["control_rows"] for x in owners),
        "candidate_rows": sum(x["candidate_rows"] for x in owners),
        "matched": sum(x["matched"] for x in owners),
        "candidate_routes": [{"direct": d, "compatibility": c, "accepted": ok, "count": n}
                             for (d, c, ok), n in sorted(routes.items())],
        "accepted_by_candidate_route": {label: pair_stats(pairs) for label, pairs in sorted(classes.items())},
        "direct_by_method": {str(m): pair_stats(pairs) for m, pairs in sorted(method_direct.items())},
        "owners": owners,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--archive-to", type=Path,
                        help="save diagnostic rows through second M1 and summarize the extracts")
    args = parser.parse_args()
    if args.archive_to:
        for name in ("control", "candidate"):
            target = args.archive_to / f"gsc-command-seam-{name}.log.gz"
            archive(getattr(args, name), target)
            setattr(args, name, target)
    print(json.dumps(compare(args.control, args.candidate), indent=2))


if __name__ == "__main__":
    main()

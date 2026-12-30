#!/usr/bin/env python3
"""Compare the ordered, rounded GAME pose observations in two campaign logs."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

from campaign_log import MAP, extract, PLATFORMS
from report import require

AREA = re.compile(r"^\[map pose\] owner=(\d+) tick=(\d+) clip=(\d+) phase=(-?\d+\.\d{5}) "
                  r"leaves=(\d+) models=(\d+) wire=(-?\d+) at=(-?\d+\.\d -?\d+\.\d -?\d+\.\d)$")
HEADER = re.compile(r"^\[GSC R203\] ACTOR_PREFIX_COMPLETE placed=(\d+) returned=(\d+) resources=(\d+) hooks=(\d+);")
BAD = ("ERROR:", "[GSC R77] frame failed", "[GSC R77] start failed", "[map pose] refused",
       "[map pose] no channels", "Campaign GSC failed")


def signature(rows):
    return hashlib.sha256(("\n".join("/".join(x) for x in rows)+"\n").encode("ascii")).hexdigest()


def read_pose(data, name, platform, start, stop):
    """Only one session per input. Exclude all free text, paths and player names."""
    require(start >= 0 and stop > start and data.endswith(b"\n"), "invalid bounds or truncated log")
    meta = extract(data, name, platform, start=start, stop=stop)
    require(meta["runs"] == 1 and meta["observed"]["step_ms"] == 50, "need one complete 20 Hz run")
    events = []
    header = None
    other = re.compile(r"^\[GSC_TICK\] map=("+MAP+r") ")
    for i, line in enumerate(data.decode("latin1").splitlines(), 1):
        require(not line.startswith(BAD), f"game failure in line {i}")
        m = other.match(line)
        require(not m or m[1].lower() == name.lower(), "mixed map log")
        h = HEADER.match(line)
        if h:
            require(header is None and not events, "duplicate or late Actor startup")
            header = tuple(map(int, h.groups()))
            require(header[0] == header[1] and header[0] > 0, "incomplete placed Actor startup")
        if not line.startswith("[map pose] owner="):
            continue
        row = AREA.fullmatch(line)
        require(row and len(line)<256 and header, f"invalid pose observation at line {i}")
        tick = int(row[2])
        require(int(row[1]) < 2048 and int(row[3]) and int(row[5]) and int(row[6]),
                f"invalid pose payload at line {i}")
        if start <= tick < stop:
            require((tick-start) % 50 == 0 and (not events or tick >= int(events[-1][1])),
                    f"out of order or off-grid pose in line {i}")
            events.append(row.groups())
    require(header and events, "no pose evidence, enable g_debugMove 1 and select an active scene")
    owners = defaultdict(list)
    for row in events:
        owners[row[0]].append(row)
    summary = {}
    for key, rows in owners.items():
        first = tuple(float(x) for x in rows[0][-1].split())
        changed = None
        for row in rows[1:]:
            p = tuple(float(x) for x in row[-1].split())
            if sum((a-b)**2 for a,b in zip(first,p))>625:
                changed = int(row[1])
                break
        summary[key] = dict(n=len(rows), first_ms=int(rows[0][1]), last_ms=int(rows[-1][1]),
                            displacement_over_25_ms=changed, sha256=signature(rows))
    return dict(log_sha256=meta["source_sha256"], map=name.lower(), platform=platform, window=[start, stop],
                settings=meta["settings"], startup=list(header), observations=len(events),
                ordered_sha256=signature(events), slots=summary), events


def compare(left, right, name, platform, start, stop):
    records, a = read_pose(left, name, platform, start, stop)
    candidate, b = read_pose(right, name, platform, start, stop)
    keys = ("resolution", "software", "driver")
    require(all(records["settings"].get(k) == candidate["settings"].get(k) for k in keys),
            "different render settings")
    equal = a == b and records["startup"] == candidate["startup"]
    changed = sorted(int(slot) for slot in set(records["slots"]) | set(candidate["slots"])
                     if records["slots"].get(slot)!=candidate["slots"].get(slot))
    first = next((i for i in range(min(len(a),len(b))) if a[i] != b[i]), min(len(a),len(b)))
    def event(rows):
        if first == len(rows):
            return None
        return dict(owner=int(rows[first][0]), tick=int(rows[first][1]))
    mismatch = None if a == b else dict(row=first+1, before=event(a), after=event(b))
    return dict(schema="actor-pose-observations-v1", status="OBSERVED_MATCH" if equal else "DIFFERENT",
                changed_slots=changed, first_difference=mismatch,
                before=records, after=candidate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--map", required=True)
    parser.add_argument("--platform", required=True, choices=PLATFORMS)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--stop", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(args.baseline.resolve() != args.candidate.resolve(), "use different log files")
        report = compare(args.baseline.read_bytes(), args.candidate.read_bytes(),
                         args.map, args.platform, args.start, args.stop)
        encoded = json.dumps(report, indent=2, allow_nan=False)
        with args.out.open("x", encoding="utf-8", newline="\n") as f:
            f.write(encoded + "\n")
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(report["status"], report["changed_slots"])
    return int(report["status"] != "OBSERVED_MATCH")


if __name__ == "__main__":
    raise SystemExit(main())

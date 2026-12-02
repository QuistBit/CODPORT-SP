"""Compare stock Training's obstacle-course traces through the second M1 pickup."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re


GOAL = re.compile(r"\[runner course goal\] owner=(\d+/\d+) tick=\d+ serial=\d+ step=(\d+) node=(\d+)")
LADDER = re.compile(r"\[(\w+) ladder\] grounded owner=\d+/\d+ assignment=(\d+) xyz=([-\d.,]+)")
WALK = re.compile(r"\[572 Foley walk wire\].*? moving=1 blocked=0 arrived=0 active=1 phase=([\d.]+) distance=([\d.]+)")


def capture(path):
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    training = text.split("Server: training", 1)
    if len(training) != 2:
        raise ValueError(f"{path}: missing Training start")
    training = training[1].split("Server: us_intro", 1)[0]
    pickup = re.search(r"^z:[ \t]+got2carbine\b", training, re.M)
    if not pickup:
        raise ValueError(f"{path}: missing second M1 pickup")
    course = training[:pickup.end()]
    goals, landings = defaultdict(list), defaultdict(list)
    for owner, step, node in GOAL.findall(course):
        goals[owner].append((step, node))
    for name, assignment, xyz in LADDER.findall(course):
        landings[name].append((assignment, xyz))
    if len(goals) != 7 or any(len(trace) != 22 for trace in goals.values()):
        raise ValueError(f"{path}: incomplete runner route")
    if len(landings) != 7 or any(len(trace) != 2 for trace in landings.values()):
        raise ValueError(f"{path}: incomplete ladder landings")
    moving = [(phase, distance) for phase, distance in WALK.findall(course)
              if float(phase) > 0 and float(distance) > 0]
    if not moving:
        raise ValueError(f"{path}: no moving Foley walk phase")
    return goals, landings, len(moving)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("control", type=Path)
    ap.add_argument("stack", type=Path)
    args = ap.parse_args()
    try:
        reference = capture(args.control)
        candidate = capture(args.stack)
        for kind, before, after in zip(("runner goals", "ladder landings"), reference, candidate):
            for actor in sorted(before.keys() | after.keys()):
                if before.get(actor) != after.get(actor):
                    raise ValueError(f"{kind} differ for {actor}: {before.get(actor)} / {after.get(actor)}")
        print(json.dumps({"runners": len(reference[0]), "matching_goals": sum(map(len, reference[0].values())),
                          "matching_landings": sum(map(len, reference[1].values())),
                          "moving_foley_samples": {"control": reference[2], "stack": candidate[2]}}))
    except (OSError, ValueError) as exc:
        ap.exit(1, str(exc) + "\n")


if __name__ == "__main__":
    main()

"""Compare observed animation deliveries and allowed stances on two normal Training routes."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LABELS = ("predecessor", "candidate")
M1 = b"z:        got2carbine"
GOAL = re.compile(r"\[runner course goal\] owner=(\d+/\d+) tick=(\d+) serial=\d+ step=(\d+) node=(\d+)")
NOTE = re.compile(r"\[Foley note\] owner=(\d+/\d+) tick=(\d+) ordinal=(\d+) event=(.*?) payload=(.*?) accepted=(\d+) woken=(\d+) error=(.*)")
BUCKET = re.compile(r"\[Foley note bucket\] (committed script retirement )?owner=(\d+/\d+) tick=(\d+) (.*)")
STANCE = re.compile(r"\[allowed stances\] owner=(\d+/\d+) tick=(\d+) assignment=(\d+) previous=(\d+) mask=(\d+)")
PREFIXES = (b"[runner course goal]", b"[Foley note]", b"[Foley note bucket]", b"[allowed stances]")

def capture(source, label):
    raw = source.read_bytes()
    selected = bytearray()
    for line in raw.splitlines(keepends=True):
        if line.startswith(M1):
            selected.extend(line)
            break
        if line.startswith(PREFIXES):
            selected.extend(line)
    else:
        raise ValueError(f"Missing second M1 in {source}")
    (ROOT / f"{label}.log.gz").write_bytes(gzip.compress(selected, mtime=0))
    return hashlib.sha256(raw).hexdigest()


def analyze(label):
    groups = defaultdict(list)
    stances = defaultdict(list)
    goals = {}
    last_delivery = None
    counts = Counter()
    with gzip.open(ROOT / f"{label}.log.gz", "rt", encoding="ascii") as lines:
        for line in lines:
            line = line.rstrip()
            if line.startswith(M1.decode("ascii")):
                break
            if m := GOAL.fullmatch(line):
                owner, _, step, node = m.groups()
                goals[owner] = (int(step), int(node))
                counts["goals"] += 1
            elif m := NOTE.fullmatch(line):
                owner, tick, ordinal, event, payload, accepted, woken, error = m.groups()
                assert accepted == "1" and not error and int(woken) >= 0, line
                last_delivery = (owner, tick)
                if owner in goals:
                    groups[(owner, *goals[owner])].append((int(ordinal), event, payload, int(woken)))
                counts["accepted"] += 1
                counts["woken_threads"] += int(woken)
                counts["waking_deliveries"] += int(int(woken) != 0)
            elif m := BUCKET.fullmatch(line):
                retired, owner, tick, result = m.groups()
                if retired:
                    assert result.startswith("frame="), line
                    counts["retirements"] += 1
                else:
                    assert (owner, tick) == last_delivery and result == "result=1 error=", line
                    counts["immediate_buckets"] += 1
            elif m := STANCE.fullmatch(line):
                owner, _, assignment, old, new = m.groups()
                sequence = stances[owner]
                assert not sequence or sequence[-1][2] == int(old), line
                sequence.append([int(assignment), int(old), int(new)])
            else:
                raise ValueError(line)
        else:
            raise ValueError("Incomplete route")
    assert counts["goals"] == 154 and len(goals) == len(stances) == 7
    assert all(len(transitions) == 4 for transitions in stances.values())
    return dict(counts), dict(stances), groups


def compare():
    left, right = [analyze(label) for label in LABELS]
    assert left[1] == right[1]
    keys = sorted(set(left[2]) | set(right[2]))
    same = collapsed = 0
    for key in keys:
        a, b = left[2][key], right[2][key]
        same += a == b
        collapsed += [v for v, _ in groupby(a)] == [v for v, _ in groupby(b)]
    return {"delivery": dict(zip(LABELS, (left[0], right[0]))), "stance_changes": right[1],
            "cadet_owner_step_node_groups": len(keys), "identical_groups": same,
            "identical_after_run_collapse": collapsed}

def check_training_exercises():
    ordered = ("first M1 confirmed by original script", "second M1 confirmed by original script",
               "carbine1 from the firing line", "carbine2 from the firing line",
               "Springfield collected on foot", "sniper1 from rifle fire", "sniper2 from rifle fire",
               "Thompson collected on foot", "ten Thompson hits from firing line",
               "physical grenade target 1", "physical grenade target 2", "physical grenade target 3",
               "wall accepted charge on foot", "wall breached on foot", "original victory screen request",
               "us_intro server and script", "client acknowledged the first briefing voice")
    for label in ("predecessor", "control", "candidate"):
        route = json.loads((ROOT.parent / "paired" / f"{label}-route.json").read_bytes())
        assert route["ok"] and route["exit"] == 0
        steps = iter(route["steps"])
        assert all(step in steps for step in ordered), label
        assert "count of distinct grenade pickup notifications 5" in route["steps"], label


if __name__ == "__main__":
    check_training_exercises()
    args = argparse.ArgumentParser()
    args.add_argument("--capture", nargs=2, type=Path, metavar=("PREDECESSOR_LOG", "CANDIDATE_LOG"))
    opts = args.parse_args()
    dst = ROOT / "comparison.json"
    if opts.capture:
        sources = {label: capture(src, label) for label, src in zip(LABELS, opts.capture)}
        dst.write_bytes((json.dumps({"input_logs_sha256": sources, "result": compare()}, indent=2) + "\n").encode())
    actual = compare()
    assert actual == json.loads(dst.read_bytes())["result"]
    print(json.dumps({k:v for k,v in actual.items() if k != "stance_changes"}))

"""Validate and summarize a same-input run through the second M1 pickup."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re


def summarize(path, archive=None, clock_only=False):
    opener = gzip.open if path.suffix == ".gz" else open
    output = gzip.open(archive, "wt", encoding="utf-8", compresslevel=9) if archive else None
    ops, queue, cursor, goal, goals, names = {}, {}, {}, {}, defaultdict(list), {}
    by_owner, ladder, stats = defaultdict(Counter), defaultdict(Counter), Counter()
    bucket = set()
    sequence = hashlib.sha256()
    reached = False
    def add(owner, label, count=1):
        by_owner[owner][label] += count
        stats[label] += count
        if goal.get(owner) in (19, 20, 21):
            ladder[owner][label] += count
    try:
        with opener(path, "rt", encoding="latin1") as f:
            for line in f:
                if "[CLOCK_SHADOW_FAIL]" in line or re.match(r"^ERROR:|\[GSC R77\] (start|frame|prepare) failed", line):
                    raise ValueError(line)
                if line.startswith("z:        got2carbine"):
                    if output: output.write(line)
                    reached = True
                    break
                if not (line.startswith(("[CLOCK_SHADOW", "[runner course goal]", "[Foley note]", "[Foley note bucket]"))
                        or " ladder] grounded owner=" in line):
                    continue
                if output: output.write(line)
                owner = re.search(r"\bowner=(\d+/\d+)", line)[1]
                args = dict(re.findall(r"\b(\w+)=(-?\d+)(?=\s|$)", line))
                t = int(args.get("tick", -1))
                if line.startswith("[runner course goal]"):
                    goal[owner] = int(args["step"])
                    goals[owner].append(goal[owner])
                elif " ladder] grounded owner=" in line:
                    names[owner] = line[1:line.index(" ladder]")]
                    add(owner, "landings")
                elif line.startswith("[Foley note bucket]"):
                    if line.startswith("[Foley note bucket] committed script retirement "):
                        if t < 0 or "frame" not in args:
                            raise ValueError("Incomplete script retirement: " + line)
                        add(owner, "script_retirements")
                    elif args["result"] == "1":
                        bucket.add((owner,t))
                elif line.startswith("[Foley note]"):
                    if args["woken"] == "1":
                        add(owner, "waking_logged")
                elif line.startswith("[CLOCK_SHADOW]"):
                    if owner in queue and not (ops[owner][1] == len(queue[owner]) == cursor[owner]):
                        raise ValueError(f"Undelivered packet before next update: {owner}, {t}")
                    kind = "begin" if args["begin"] == "1" else "step"
                    add(owner, kind)
                    if args["partial"] == "1": add(owner, "after_partial")
                    if args["repeat"] == "1" and args["partial"] == "0": add(owner, "after_reopen")
                    if kind == "step" and (owner,t) in bucket:
                        add(owner, "steps_after_bucket_same_tick")
                    ops[owner] = (t, int(args["notes"]))
                    queue[owner], cursor[owner] = [], 0
                elif line.startswith("[CLOCK_SHADOW_NOTE]"):
                    tick, count = ops[owner]
                    if tick != t or len(queue[owner]) != int(args["index"]) or len(queue[owner]) >= count:
                        raise ValueError(f"Out-of-sequence note: {line}")
                    queue[owner].append(line)
                    sequence.update(line.encode("utf-8"))
                    add(owner, "notes")
                elif line.startswith("[CLOCK_SHADOW_RECEIPT]"):
                    tick, count = ops[owner]
                    if tick != t or int(args["index"]) != cursor[owner] or len(queue[owner]) != count:
                        raise ValueError(f"Out-of-sequence delivery: {line}")
                    if args["accepted"] != "1": raise ValueError("Refused packet: " + line)
                    cursor[owner] += 1
                    add(owner, "accepted")
    finally:
        if output: output.close()
    if not reached or not stats["after_partial"] or not stats["notes"]:
        raise ValueError("Missing second M1, partial update, or notetrack")
    if not clock_only:
        if not stats["steps_after_bucket_same_tick"]:
            raise ValueError("Missing same-tick update after scripting")
        if len(goals) != 7 or any(steps != list(range(1,23)) for steps in goals.values()):
            raise ValueError("Incomplete seven-actor course")
        for who in goals:
            if by_owner[who]["landings"] != 2 or not ladder[who]["step"] or not ladder[who]["begin"]:
                raise ValueError(f"Incomplete ladder coverage: {who}")
    if any(ops[k][1] != len(v) or len(v) != cursor[k] for k,v in queue.items()) or stats["notes"] != stats["accepted"]:
        raise ValueError("Incomplete receipt sequence")
    return {"counts": stats, "note_lines_sha256": sequence.hexdigest(), "owners": dict(sorted(by_owner.items())),
            "course": {names.get(who, who): {"owner": who, "goals": len(goals[who]), "ladder_steps_19_to_21": ladder[who]}
                       for who in sorted(goals)}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--archive", type=Path, help="compress the required log rows in original order")
    parser.add_argument("--clock-only", action="store_true",
                        help="check exact clocks, packets and receipts on a g_debugMove=0 run")
    args = parser.parse_args()
    print(json.dumps(summarize(args.log, args.archive, args.clock_only), indent=2, ensure_ascii=False))

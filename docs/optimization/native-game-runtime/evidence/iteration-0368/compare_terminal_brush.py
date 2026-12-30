"""Verify matching retail and native terminal brush calls and states."""
import argparse
from collections import Counter
import json
from pathlib import Path


def compare(retail, plain, asan):
    assert plain.read_bytes() == asan.read_bytes()
    source = json.loads(retail.read_text(encoding="utf-8"))
    rows = {}
    seen = None
    status = "PASS terminal brush launcher, adjusted origin, cause, zero damage and lifetime"
    lines = plain.read_text(encoding="utf-8").splitlines()
    assert lines.pop() == status
    for line in lines:
        if seen is None:
            seen = line
            assert seen not in rows
            rows[seen] = {"calls": [], "receivers": {}}
            continue
        if line == "end":
            seen = None
            continue
        name, *raw = line.split()
        if name == "area":
            rows[seen]["calls"].append([name, *map(float, raw)])
        elif name == "receiver":
            slot, deadline, think, health = map(int, raw)
            rows[seen]["receivers"][str(slot)] = dict(deadline=deadline, think=think, health=health)
        else:
            rows[seen]["calls"].append([name, *map(int, raw)])
    assert rows == source["terminal"], (rows, source)
    count = Counter(row[0] for data in rows.values() for row in data["calls"])
    assert count == {"area": 4, "contact": 10, "damage": 9, "queue": 4, "rng": 1}
    return {"original_game_sha256": source["original_game_sha256"], "matched": list(rows),
            "calls": dict(count), "x86_and_asan_stdout_identical": True,
            "controls": ["stale launcher at admission", "contact and adjusted origin swapped", "wrong cause",
                         "zero damage", "launcher retired at notify", "owner changed at trace", "time changed at area"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("retail", "plain", "asan"):
        parser.add_argument(name, type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))

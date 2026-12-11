"""Compare the composed GAME bodies against the observed retail segment."""
import argparse
from collections import Counter
import json
from pathlib import Path


def compare(retail, plain, asan):
    assert plain.read_bytes() == asan.read_bytes()
    source = json.loads(retail.read_text(encoding="utf-8"))
    witness = source["cases"]
    rows = {}
    seen = None
    for line in plain.read_text(encoding="utf-8").splitlines():
        if line.startswith("PASS "):
            assert seen is None
            continue
        if seen is None:
            seen = line
            assert seen not in rows
            rows[seen] = {"calls": [], "receivers": {}}
            continue
        if line == "end":
            seen = None
            continue
        name, *raw = line.split()
        values = list(map(int, raw))
        if name == "receiver":
            slot, deadline, think, health = values
            rows[seen]["receivers"][str(slot)] = dict(deadline=deadline, think=think, health=health)
        else:
            rows[seen]["calls"].append([name, *values])
    open_case = "retains_special_think25"
    assert set(rows) == set(witness) - {open_case}
    totals = Counter()
    for case, actual in rows.items():
        expected = witness[case]
        translated = []
        for name, *values in expected["calls"]:
            if name == "area":
                translated.append([name, *values[0], *values[1]])
            elif name in {"contact", "damage", "queue", "rng"}:
                translated.append([name, *values])
            else:
                assert name in {"push_source", "push_damage", "activate"}
        assert actual["calls"] == translated, (case, actual["calls"], translated)
        assert actual["receivers"] == expected["receivers"], (case, actual["receivers"], expected["receivers"])
        totals.update(row[0] for row in translated)
    assert totals == {"area": 5, "contact": 11, "damage": 10, "queue": 5, "rng": 2}
    assert "PASS native segment lifetime refusals, integer deadline, expiry and rearm" in plain.read_text(encoding="utf-8")
    return {"original_game_sha256": source["original_game_sha256"], "matched": list(rows),
            "original_only": [open_case], "ordered_calls": dict(totals),
            "x86_and_asan_stdout_identical": True,
            "port_controls": ["missile replacement after area", "second receiver replacement during notify",
                              "missile replacement during notify", "integer time after float precision limit",
                              "deferred free at deadline", "positive-delay rearm"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("retail", "plain", "asan"):
        parser.add_argument(name, type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))

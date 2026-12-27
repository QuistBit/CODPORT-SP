from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import link_check
import plans


def fixture(ms, mode):
    shot = plans.Shot("link", "E", ms=ms, anim=f"link/{mode}")
    records = []
    after = ms >= 3000
    state = [("attach", 0), ("follow", min(ms, 3000))]
    if after:
        state.extend([("before", 3000), ("after", 3000), ("hold", min(ms, 6000))])
    tag = "0,1,0,-1,0,0,0,0,1,100,200,30"
    local = "1,0,0,0,1,0,0,0,1,2,7,5"
    world = "0,1,0,-1,0,0,0,0,1,93,202,35"
    for phase, sample in state:
        base = dict(zone="E", mode=str(mode), time=str(ms), phase=phase, sample=str(sample),
                    tick="550" if phase in ("attach", "follow") else "600")
        attached = phase not in ("after", "hold")
        records.append(dict(base, stage="link", page="-1", parent="90", child="95", pgen="3",
                            cgen="5", tag="tag_driver", bone="9", ok="1", attached=str(int(attached))))
        if phase == "attach":
            data = dict(tag=tag, local=local)
        elif phase in ("follow", "hold"):
            data = dict(tag=tag, expected=world, world=world)
        else:
            data = dict(world=world)
        for kind, values in data.items():
            records.append(dict(base, stage="link_matrix", kind=kind, matrix=values))
    cases = []
    for i, member in enumerate(("90", "95")):
        bound = i and not after
        game = {"ent": member, "class": "script_model", "time": str(ms), "xyz": "93,202,35",
                "visible": "1", "linked": "1", "parent": "90" if bound else "-1",
                "tag": "tag_driver" if bound else "-"}
        cases.append(dict(case=f"E/-1/{i}", game=game, flags=[], status="NOT_TESTED"))
    return shot, records, cases


class PairTests(unittest.TestCase):
    def test_selectors(self):
        for shot in (plans.Shot("link", "A", anim="link/1"),
                     plans.Shot("link", "E", anim="link/3"),
                     plans.Shot("link", "E", slot=0, anim="LINK/2"),
                     plans.Shot("link", "E", page=0, anim="link/1")):
            with self.assertRaises(ValueError):
                shot.validate()

    def test_attach_and_hold(self):
        for mode in (1, 2):
            for ms in (0, 1000, 2999, 3000, 3001, 6000, 8000):
                shot, events, cases = fixture(ms, mode)
                self.assertEqual(plans.decode(plans.encode([shot])), [shot])
                errors = []
                link_check.observe(shot, events, cases, errors)
                self.assertEqual(errors, [])
                self.assertEqual(cases[0]["link_state"]["role"], "parent")
                self.assertEqual(cases[1]["link_state"]["role"], "child")
                self.assertEqual(cases[1]["status"], "NOT_TESTED")

    def test_rejects_stale_matrices_and_recycled_owners(self):
        shot, events, cases = fixture(6000, 2)
        for i, key, bad in [(0, "ok", "0"), (0, "bone", "-1"), (1, "tick", "360"),
                            (2, "matrix", "nan"), (2, "matrix", "1,0,0,0,1,0,0,0,1,3,7,5"),
                            (3, "cgen", "6"), (4, "mode", "1"), (5, "phase", "after"),
                            (6, "matrix", "0,1,0,-1,0,0,0,0,1,93,202,34"),
                            (8, "kind", "tag"), (9, "attached", "1"), (10, "sample", "3001"),
                            (11, "parent", "95"), (12, "matrix", "1,0,0,0,1,0,0,0,0,0,0,0"),
                            (13, "matrix", "0,1,0,-1,0,0,0,0,1,94,202,35")]:
            with self.subTest(i=i, key=key):
                altered, rows, errors = deepcopy(events), deepcopy(cases), []
                altered[i][key] = bad
                link_check.observe(shot, altered, rows, errors)
                self.assertTrue(errors)
                self.assertEqual(rows[1]["outcome"], "unavailable")
                self.assertNotIn("link_state", rows[0])
        for bad in (cases[:1], cases[::-1]):
            with self.assertRaises(ValueError):
                link_check.verify(shot, events, bad)
        for key, bad in [("ent", "90"), ("parent", "90"), ("xyz", "3,4,5"), ("linked", "0")]:
            rows = deepcopy(cases)
            rows[1]["game"][key] = bad
            with self.assertRaises(ValueError):
                link_check.verify(shot, events, rows)


if __name__ == "__main__":
    unittest.main()

"""Synthetic controller and evidence checks. No installed game files."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plans
import vehicle_check as v


def fixture():
    shot = plans.Shot("truck", "E", ms=375, anim="vehicle/germanfordtruck")
    common = dict(stage="vehicle", zone="E", page="-1", definition=v.TRUCK, parent="57",
                  pgen="3", time="375", tag="tag_driver", ok="1")
    pair = dict(common, child="60", cgen="5", attached="1", bone="9")
    events = [dict(common, phase="spawn", tick="200", attached="0"),
              dict(pair, phase="seat", tick="200", settled="0"),
              dict(pair, phase="ready", tick="250", settled="1")]
    for kind, m in (("tag", "0,1,0,-1,0,0,0,0,1,23,54,30"),
                    ("local", "1,0,0,0,1,0,0,0,1,2,-1,5"),
                    ("world", "0,1,0,-1,0,0,0,0,1,24,56,35")):
        events.append(dict(stage="vehicle_matrix", zone="E", phase="ready", tick="250",
                           time="375", kind=kind, matrix=m))
    rows = []
    for i, g in enumerate([("57", "script_vehicle", v.BODY, "-1", "-", "-", "0,0,0"),
                           ("60", "script_model", v.RIDER, "57", "tag_driver", v.DRIVE, "24,56,35")]):
        game = dict(zip(("ent", "class", "name", "parent", "tag", "anim", "xyz"), g))
        game.update(visible="1", linked="1", model=str(i+4), time="375")
        rows.append(dict(case=f"E/-1/{i}", game=game, status="NOT_TESTED", flags=[]))
    return shot, events, rows


class VehicleTests(unittest.TestCase):
    def test_select(self):
        shot = fixture()[0]
        self.assertIs(shot.validate(), shot)
        for kwargs in ({"page": 2}, {"slot": 0}, {"zone": "D"},
                       {"anim": "vehicle/tank"}, {"anim": "vehicle/"}):
            with self.assertRaises(ValueError):
                plans.Shot(**{**vars(shot), **kwargs}).validate()

    def test_seat(self):
        shot, events, rows = fixture()
        errors = []
        v.observe(shot, events, rows, errors)
        self.assertFalse(errors)
        self.assertEqual(rows[1]["vehicle_role"], "driver")
        self.assertEqual(len(rows[0]["vehicle_visits"]), 3)
        self.assertTrue(all(row["status"] == "NOT_TESTED" for row in rows))

    def test_reject(self):
        for slot, key, value in ((0, "pgen", "2"), (0, "phase", "seat"),
                                 (1, "bone", "-1"), (1, "attached", "0"),
                                 (2, "cgen", "3"), (2, "settled", "0"),
                                 (2, "child", "57"), (2, "tag", "tag_body"),
                                 (2, "definition", "other"), (2, "ok", "0"),
                                 (3, "tick", "150"), (3, "kind", "world"),
                                 (4, "matrix", "1,0,0,0,1,0,0,0,1,2,1,5"),
                                 (5, "matrix", "0,1,0,-1,0,0,0,0,1,24,nan,35"),
                                 (6, "class", "script_model"), (6, "visible", "0"),
                                 (7, "parent", "-1"), (7, "linked", "0"),
                                 (7, "anim", "-"), (7, "xyz", "24,55,35")):
            with self.subTest(slot=slot, key=key):
                shot, events, rows = fixture()
                record = events[slot] if slot < 6 else rows[slot-6]["game"]
                record[key] = value
                errors = []
                v.observe(shot, events, rows, errors)
                self.assertEqual(len(errors), 1)
                self.assertEqual(rows[0]["outcome"], "unavailable")
                self.assertTrue(all(r["status"] == "NOT_TESTED" for r in rows))


if __name__ == "__main__":
    unittest.main()

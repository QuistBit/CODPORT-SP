"""Synthetic audit fixtures only. No game files or screens are required."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catalog
import scenarios as live


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.item = catalog.Entry("D", 1, 2, "weapon", "weapon", "sample")
        self.fx = catalog.Entry("G", 4, 6, "fx", "fx", "sample")
        self.db = {r.key: r for r in (self.item, self.fx)}

    def test_selects_single_matching_resource(self):
        for mode, choice in (("pickup", self.item), ("clock", self.fx)):
            self.assertEqual(list(live.subjects(self.db, mode, ["SAMPLE"])), [choice])
        for bad in (["sample", "Sample"], ["absent"], ["../sample"], ["sample;quit"]):
            with self.assertRaises(ValueError):
                list(live.subjects(self.db, "pickup", bad))
        self.db["duplicate"] = self.item
        with self.assertRaises(ValueError):
            list(live.subjects(self.db, "pickup", ["sample"]))

    def test_local_launch(self):
        args = live.run.parser().parse_args(["--game", "G", "--port", "P", "--out", "O"])
        args.native_view = True
        for code, expected in ((1, "+spdevmap"), (2, "+spmap")):
            cmd = live.run.command(args, args.out, (640, 480), scenario=(code, "sample"))
            self.assertNotIn("rt_batch", cmd)
            self.assertNotIn("+wait", cmd)
            self.assertEqual(cmd[-2:], [expected, "render_test"])
            self.assertEqual(cmd[cmd.index("rt_scenario")+1], str(code))
        with self.assertRaises(ValueError):
            live.run.command(args, args.out, (640, 480), scenario=(1, "x;quit"))

    def fixture(self, mode):
        code, _, _, _, labels = live.MODES[mode]
        lines = [f"probe-start mode={code} name=sample"]
        for i, label in enumerate(labels):
            common = f"probe shot={label} tick={1000*(i+1)} "
            if mode == "pickup":
                amt = (0, 0, 0, 3, 3, 3)[i]
                bonus = 3 if i == 5 else 0
                hint = (0, 26, 26, 0, 27, 0)[i]
                ent = (44, 44, 44, -1, 45, -1)[i]
                cam = (5, 5, 0, 0, 5, 0)[i]
                serial = (1, 1, 1, 2, 3, 4)[i]
                if i in (0, 4):
                    lines.append("plan zone=D page=1 slot=2 solo=1 rows=1")
                    for tr, ground in ((6, 0), (0, 1022)):
                        lines.append(f"game zone=D page=1 slot=2 ent={ent} class=demo name=sample "
                                     f"model=3 item=9 xyz=a angles=b trajectory={tr} ground={ground} "
                                     "clip=3 reserve=0")
                if i in (3, 5):
                    lines.append(f"retired zone=D page=1 slot=2 name=sample ent={44 if i==3 else 45}")
                common += (f"serial={serial} time=100 camera={cam} ent={ent} seen=1 submitted=1 "
                           f"wp=4 owned={int(i>=3)} clip={amt} reserve={bonus} held=4 select=4 "
                           f"hint={hint} cursor={hint} value=9 fx=0 fixed=0")
            else:
                if not i:
                    lines.append("plan zone=G page=4 slot=6 solo=1 rows=1")
                fx = (1, 1, 0, 2, 2, 2)[i]
                age = (300, 300, 600, 100, 850, 100)[i]
                if fx == 2:
                    lines.append(f"efx-clock page=4 slot=6 serial=3 name=sample age={age} live=2")
                common += (f"time={age} serial=3 camera=1 ent=-1 seen=0 submitted=1 wp=0 owned=0 "
                           f"clip=-1 reserve=-1 held=0 select=0 hint=0 cursor=0 value=0 fx={fx} fixed={int(fx>0)}")
            lines += [common, f"capture w=640 h=480 path=screenshots/{label}.jpg"]
        lines.append(f"probe-end mode={code} name=sample captured=6 expected=6 reason=complete")
        return "".join("[render_test] stage="+line+"\n" for line in lines)

    def audit(self, mode, change=None, drift=False):
        text = self.fixture(mode)
        if change:
            self.assertIn(change[0], text)
            text = text.replace(*change, 1)
        (self.root/"console.log").write_text(text, encoding="ascii")

        def photo(path):
            label = path.stem
            if not drift:
                label = {"g_hold2": "g_hold1", "g_time3": "g_time1"}.get(label, label)
            return dict(width=640, height=480, sha256=label)

        with patch.object(live, "measure", side_effect=photo):
            result = live.inspect(self.root, self.item if mode == "pickup" else self.fx, mode, (640, 480))
        self.assertEqual(result["status"], "NOT_TESTED")
        return result

    def test_pickup_receipts(self):
        self.assertTrue(self.audit("pickup")["complete"])
        line = "plan zone=D page=1 slot=2 solo=1 rows=1"
        twice = self.audit("pickup", (line, line+"\n[render_test] stage="+line))
        self.assertIn("missing-or-duplicate-selection", twice["errors"])
        for change in (("retired zone=D", "retired zone=E"), ("trajectory=6", "trajectory=2"),
                       ("hint=26", "hint=0"), ("reserve=3", "reserve=9"),
                       ("ent=44 seen=1", "ent=44 seen=0"), ("ent=45 seen=1", "ent=46 seen=1"),
                       ("select=4 hint=27", "select=4 hint=26"), ("camera=0", "camera=5")):
            self.assertFalse(self.audit("pickup", change)["complete"], change)

    def test_capacity_from_definition(self):
        full = self.audit("pickup")
        first = dict(slot="primary", classname="demo", clip=3, reserve=12, clip_only=False, shared=0)
        live.verify_rules(full, first)
        self.assertTrue(full["complete"])
        for bad in (dict(first, classname="other"), dict(first, clip_only=True), dict(first, reserve=2)):
            item = self.audit("pickup")
            live.verify_rules(item, bad)
            self.assertFalse(item["complete"])
        revised = self.audit("pickup")
        revised["shots"][5].update(ent=45, received=0, reserve=0)
        revised["warnings"].append("second-item-retained-check-capacity")
        live.verify_rules(revised, dict(first, clip_only=True))
        self.assertTrue(revised["complete"])
        self.assertTrue(revised["shots"][5]["retained_at_capacity"])
        self.assertEqual(revised["warnings"], [])

    def test_live_and_seek(self):
        self.assertTrue(self.audit("clock")["complete"])
        self.assertEqual(set(self.audit("clock", drift=True)["errors"]), {"live-hold-drift", "seek-drift"})
        for change in (("time=300", "time=290"), ("fx=2", "fx=1"), ("age=850", "age=849"),
                       ("g_time1.jpg", "g_time2.jpg"), ("tick=2000", "tick=1070")):
            self.assertFalse(self.audit("clock", change)["complete"], change)
        with self.assertRaises(ValueError):
            self.audit("clock", ("probe-end", "probe-lost"))


if __name__ == "__main__":
    unittest.main()

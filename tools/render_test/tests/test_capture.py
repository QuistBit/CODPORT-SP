"""Synthetic event streams and a minimal raw pixel buffer. No retail data."""
import gzip
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catalog
import evidence
import plans
import reports
import run


def pixels(value=30):
    # 2x1, true-color TGA.
    return struct.pack("<BBB9xHHBB6B", 0, 0, 2, 2, 1, 24, 0, 0, 1, 2, 3, 4, value)


def lines(*items):
    return "".join("[render_test] stage="+i+"\n" for i in items).encode()


class CaptureTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.run = self.root/"run"
        cat = self.run/"catalog"
        cat.mkdir(parents=True)
        head = b"#render_test_v1\n"
        row = b"D\t0\t0\tweapon\tweapon\tprobe rifle\n"
        (cat/catalog.CATALOG[0]).write_bytes(head+row)
        (cat/catalog.CATALOG[1]).write_text(f"D 0 {len(head)} {len(row)}\n", encoding="ascii")
        (cat/catalog.CATALOG[2]).write_bytes(b"#render_test_links_v2\n")
        self.pages = plans.by_page(catalog.read_catalog(cat))
        self.shot = plans.Shot("test", "D", 0, 0)
        self.home = self.run/"2x1/0000-001/main"
        (self.home/"screenshots").mkdir(parents=True)
        (self.home/"screenshots/test.tga").write_bytes(pixels())
        self.plan = plans.encode([self.shot], self.pages)
        (self.home/"render_test.plan").write_bytes(self.plan)
        self.log = lines(
            "select shot=test zone=D page=0 slot=0 time=850",
            "client zone=D page=0 slot=0 ent=1 handle=7 route=old received=1 submitted=1",
            "plan zone=D page=0 slot=0 solo=1 rows=1",
            "game zone=D page=0 slot=0 ent=100 type=2 model=7 item=3 visible=1 name=probe rifle",
            "snapshot ent=100 type=2 model=3 item=7 visible=1",
            "snapshot ent=100 type=2 model=7 item=3 visible=1",
            "renderer ent=100 handle=1 material=77 route=old",
            "renderer ent=100 handle=2 material=55 shader=skins/steel route=surface lod=0",
            "client zone=D page=0 slot=0 ent=100 handle=2 received=1 submitted=1 route=weapon-drop",
            "frame serial=7 time=850 camera=1",
            "capture w=2 h=1 path=screenshots/test.tga",
            "saved shot=test serial=7",
            "complete captured=1 expected=1 ok=1")
        self.console = self.home/"console.log"
        self.console.write_bytes(self.log)
        spec = dict(schema="render_test_run_v1", chunks=[evidence.digest(self.plan)],
                    resolutions=[[2, 1]], port=dict(files={"main/"+n: evidence.digest((cat/n).read_bytes())
                                                         for n in catalog.CATALOG}))
        run.store(self.run/"run.json", spec)
        run.store(self.run/"index.json", {"2x1/0000": "2x1/0000-001"})
        self.key = "2x1/0000"
        self.code = "2x1/test/D/0/0"

    def read(self):
        return evidence.evidence(self.home, self.pages)

    def commit(self):
        record = self.read()
        record["key"] = self.key
        run.store(self.home.parent/"evidence.json", record)

    def test_plans(self):
        self.assertEqual(plans.decode(self.plan, self.pages), [self.shot])
        for bad in (self.plan[:-1], self.plan.replace(b"test", b"../me"),
                    self.plan.replace(b"\t0\t0\t1", b"\t0\t1\t1"),
                    self.plan.replace(b"\n", b"\r\n")):
            with self.assertRaises(ValueError):
                plans.decode(bad, self.pages)
        with self.assertRaises(ValueError):
            plans.encode([self.shot, plans.Shot("TEST", "A")])
        with self.assertRaises(ValueError):
            plans.encode([plans.Shot("z", "A", distance=63)])
        rows = [plans.Shot(f"x{k}", "A", k//8, k%8) for k in range(16000)]
        batches = list(plans.segments(rows, 19, 2))
        self.assertEqual(rows, [s for group in batches for s in group])
        self.assertTrue(all(len(b) <= 19 and len({s.page for s in b}) <= 2 for b in batches))

    def test_capture_is_not_a_visual_pass(self):
        self.commit()
        self.assertTrue(run.is_current(self.home.parent, self.key, self.plan))
        row, = reports.observations(self.run)
        self.assertEqual(row["game"]["name"], "probe rifle")
        self.assertEqual(row["client"]["route"], "weapon-drop")
        self.assertEqual(row["materials"], [["55", "skins/steel"]])
        self.assertEqual(row["snapshot"]["item"], "3")
        self.assertEqual(row["status"], "NOT_TESTED")
        self.assertEqual(row["outcome"], "captured")
        reports.summarize(self.run)
        self.assertEqual(json.loads(gzip.decompress(
            (self.run/"results.jsonl.gz").read_bytes()))["status"], "NOT_TESTED")

    def test_reuse_and_rejection(self):
        self.console.write_bytes(self.log.replace(b"snapshot ent=100 type=2 model=7", b"snapshot ent=98 type=2 model=7"))
        self.assertIn("snapshot-unobserved", self.read()["shots"][0]["cases"][0]["flags"])
        self.console.write_bytes(self.log.replace(b"item=3 visible=1 name=", b"item=3 reason=inventory-slot name="))
        r = self.read()["shots"][0]["cases"][0]
        self.assertEqual(r["outcome"], "unavailable")
        self.assertNotIn("renderer", r)
        self.commit()
        with self.assertRaises(ValueError):
            reports.record_review(self.run, self.code, "PASS", "invalid", "test")

    def test_review(self):
        self.commit()
        for ref in (None, self.home/"screenshots/test.tga"):
            with self.assertRaises(ValueError):
                reports.record_review(self.run, self.code, "VERIFIED", "match", "test", ref, "same pose")
        base = self.root/"baseline.tga"
        base.write_bytes(pixels(31))
        result = evidence.compare(self.home/"screenshots/test.tga", base)
        self.assertEqual(result["max_error"], 1)
        self.assertAlmostEqual(result["mean_absolute_error"], 1/6, places=4)
        reports.record_review(self.run, self.code, "VERIFIED", "synthetic input", "test", base, "test only")
        self.assertEqual(reports.summarize(self.run)["zones"]["D"]["VERIFIED"], 1)
        base.write_bytes(pixels(32))
        with self.assertRaises(ValueError):
            reports.summarize(self.run)

    def test_incomplete(self):
        for old, new in ((b"serial=7 time", b"serial=8 time"), (b"ok=1", b"ok=0"),
                         (b"w=2", b"w=640"), (b"test.tga", b"wrong.tga")):
            self.console.write_bytes(self.log.replace(old, new))
            self.assertFalse(self.read()["complete"])
        self.console.write_bytes(self.log)
        self.commit()
        (self.home/"screenshots/test.tga").write_bytes(pixels()[:-1])
        self.assertFalse(self.read()["complete"])
        self.assertFalse(run.is_current(self.home.parent, self.key, self.plan))
        with self.assertRaises(ValueError):
            reports.summarize(self.run)


if __name__ == "__main__":
    unittest.main()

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


class ViewTests(unittest.TestCase):
    def test_delivery_matches_published_scene(self):
        shot = plans.Shot("truck", "E", slot=0)
        frame = {"serial": "8", "traceVersion": "2"}
        game = "game zone=E page=-1 slot=0 ent=80 type=6 model=22"
        snap = "snapshot ent=80 type=6 model=22"
        client = "client zone=E page=-1 slot=0 ent=80 received=1 submitted=1 handle=16"
        surface = "renderer ent=80 handle=16 route=skeleton"
        for stale in (" serial=7", ""):
            events = list(evidence.events(lines(
                game, snap+stale, client+stale, surface+" material=22 shader=stale"+stale,
                game, snap+" serial=8", client+" serial=8",
                surface+" serial=8 material=3 shader=chassis levels=1,0",
                surface+" serial=8 material=4 shader=cab levels=1,0",
                surface+" material=9 shader=other default=1"+stale).decode()))
            current = list(evidence.same_scene(events, frame))
            case = evidence.case_evidence(shot, 0, None, current)
            self.assertEqual(len(current), 6)
            self.assertEqual(case["flags"], [])
            self.assertEqual(case["status"], "NOT_TESTED")
            self.assertEqual(case["materials"], [("3", "chassis"), ("4", "cab")])
            self.assertEqual(case["renderer_samples"][1]["levels"], "1,0")
            current[-1]["default"] = "1"
            self.assertEqual(evidence.case_evidence(shot, 0, None, current)["flags"],
                             ["renderer/default-shader"])
            old = list(evidence.same_scene(events[:4], frame))
            self.assertEqual(evidence.case_evidence(shot, 0, None, old)["flags"],
                             ["snapshot-unobserved", "client-unobserved"])
            legacy = list(evidence.same_scene(events[:4], {"serial": "8"}))
            self.assertEqual(len(legacy), 1 if stale else 4)

    def test_isolated_view_muzzle(self):
        shot = plans.Shot("test", "F", slot=1, ms=50, anim="view/mp40")
        for active, tag, expect in [("3", "0", []), ("0", "0", []),
                                    ("-1", "0", ["view-muzzle-unavailable"]),
                                    ("1", "1", ["view-muzzle-tag-mismatch"])]:
            stream = lines("view-muzzle slot=1 tag=0 age=25 active=1",
                           "view-muzzle slot=2 tag=0 age=50 active=1",
                           f"view-muzzle slot=1 tag={tag} age=50 active={active}",
                           "client zone=F page=-1 slot=1 kind=viewweapon route=view-native2 handle=29 accepted=1 name=mp40",
                           "view-pose slot=1 age=50 flash=0 clip=viewmodel_mp40_fire")
            case = evidence.case_evidence(shot, 1, None, list(evidence.events(stream.decode())))
            self.assertEqual(case["flags"], expect)
            self.assertEqual(case["view_muzzle"]["active"], active)
            self.assertEqual(case["status"], "NOT_TESTED")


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

    def test_seed_requested_explicitly_for_batch(self):
        import argparse

        def args(*options):
            a = run.parser().parse_args(["--game", "G", "--port", "P", "--out", "O",
                                         "--drop", *options])
            a.native_view = False
            return a

        plain = args()
        self.assertNotIn("rt_seed", run.command(plain, plain.out, (640, 480)))
        for number in ("1", "2003", "2147483647"):
            a = args("--seed", number)
            cmd = run.command(a, a.out, (640, 480))
            self.assertEqual(cmd.count("rt_seed"), 1)
            i = cmd.index("rt_seed")
            self.assertEqual(cmd[i-1:i+2], ["+set", "rt_seed", number])
            self.assertEqual(cmd[-2:], ["+spmap", "render_test"])
            with self.assertRaises(ValueError):
                run.command(a, a.out, (640, 480), scenario=(1, "sample"))
            with self.assertRaises(ValueError):
                run.command(a, a.out, (640, 480), {"map": "training"})
        for value in ("", "0", "00", "01", "-1", "+1", " 1", "2.0", "1x", "1\n",
                      "2147483648", "17"+"0"*200, "1;quit"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                run.batch_seed(value)

    def test_seed_receipt_and_resume(self):
        marker = lines("seed value=2003")
        valid = marker + self.log
        for log in (self.log, lines("seed value=2004")+self.log, marker+valid,
                    self.log+marker, lines("seed value=0")+self.log):
            self.console.write_bytes(log)
            result = evidence.evidence(self.home, self.pages, seed=2003)
            self.assertFalse(result["complete"])
            self.assertIn("seed-mismatch", {x["reason"] for x in result["errors"]})
        self.console.write_bytes(valid)
        record = evidence.evidence(self.home, self.pages, seed=2003)
        self.assertTrue(record["complete"])
        self.assertEqual(record["rt_seed"], 2003)
        record["key"] = self.key
        run.store(self.home.parent/"evidence.json", record)
        self.assertTrue(run.is_current(self.home.parent, self.key, self.plan, seed=2003))
        self.assertFalse(run.is_current(self.home.parent, self.key, self.plan, seed=1))
        self.assertFalse(run.is_current(self.home.parent, self.key, self.plan))
        self.console.write_bytes(self.log)
        self.commit()
        self.assertFalse(run.is_current(self.home.parent, self.key, self.plan, seed=2003))

    def test_require_live_fog(self):
        def read():
            return evidence.evidence(self.home, self.pages, fog=True)
        for marker in (b"", b" fog=0", b" fog=1"):
            self.console.write_bytes(self.log.replace(b"camera=1", b"camera=1"+marker))
            expected = marker == b" fog=1"
            self.assertEqual(read()["complete"], expected)
            self.assertTrue(self.read()["complete"])
            if not expected:
                self.assertIn("fog-not-active", {x["reason"] for x in read()["errors"]})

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

    def test_inspection_requires_current_files(self):
        import viewer
        self.commit()
        message = "clip </script><script>unexpected</script> & текст"
        reports.record_review(self.run, self.code, "PARTIAL", message, "test")
        path, count, pairs = viewer.build(self.run)
        self.assertEqual((count, pairs), (1, 0))
        page = path.read_text(encoding="utf-8")
        self.assertNotIn("<script>unexpected", page)
        rows = json.loads(page.split('id="data">', 1)[1].split('</script>', 1)[0])
        self.assertEqual(rows[0]["review"]["reason"], message)
        self.assertEqual(rows[0]["status"], "PARTIAL")
        self.assertNotIn("before", rows[0])
        self.assertFalse((self.run/"results.jsonl.gz").exists())
        self.console.write_bytes(b"modified")
        with self.assertRaises(ValueError):
            viewer.build(self.run)

    def test_inspection_compares_only_matching_frames(self):
        import shutil
        import viewer
        self.commit()
        other = self.root/"old profile"
        spec = run.load(self.run/"run.json")
        spec.update(settings={}, archives=[], compare=str(other))
        run.store(self.run/"run.json", spec)
        shutil.copytree(self.run, other)
        prior = other/"2x1/0000-001/main"
        (self.home/"screenshots/test.tga").write_bytes(pixels(31))
        result = evidence.evidence(self.home, self.pages, baseline=prior)
        result["key"] = self.key
        run.store(self.home.parent/"evidence.json", result)
        row, = viewer.collect(self.run, other)
        self.assertTrue(row["before"].startswith("../old%20profile/"))
        self.assertEqual(row["comparison"]["max_error"], 1)
        self.assertEqual(row["status"], "NOT_TESTED")
        spec["settings"]["rt_fog"] = 1
        run.store(other/"run.json", spec)
        with self.assertRaises(ValueError):
            viewer.collect(self.run, other)
        spec["settings"].clear()
        run.store(other/"run.json", spec)
        (prior/"screenshots/test.tga").write_bytes(pixels(32))
        with self.assertRaises(ValueError):
            viewer.collect(self.run, other)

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

"""Synthetic installed-world fixtures. Never launch the game."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bsp_pages as bsp
import catalog
import evidence
import plans
import run


class BSPTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.main = self.root / "Main"
        self.main.mkdir()
        self.path = "maps/base.bsp"
        self.pages = {
            ("I", 0): [catalog.Entry("I", 0, 0, "xmodel", "lod", "crate")],
            ("I", 1): [catalog.Entry("I", 1, 0, "bsp", "world", self.path),
                       catalog.Entry("I", 1, 1, "bsp", "world", "maps/mp/other.bsp")],
            ("I", 2): [catalog.Entry("I", 2, 0, "bsp", "world", "maps/base2.bsp")],
        }
        for archive in ("pak0.pk3", "pak1.pk3", "mp_only.pk3"):
            with ZipFile(self.main / archive, "w") as f:
                f.writestr(self.path, archive)
                f.writestr("maps/base2.bsp", archive)

    def options(self, *args):
        return run.parser().parse_args(["--port", "p", "--game", "g", "--out", "o", *args])

    def test_isolation(self):
        args = self.options("--world", "--camera", "1", "3")
        shots = bsp.select(self.pages, args)
        chunks = list(bsp.split(shots, self.pages, 10, 4))
        self.assertEqual([[s.key for s in g] for g in chunks],
                         [["I/1/0", "I/1/0"], ["I/2/0", "I/2/0"]])
        first, second = bsp.sources(self.root, chunks, self.pages)
        self.assertEqual(first["archive"], "pak1.pk3")
        self.assertEqual(first["path"], self.path)
        args.native_view = False
        command = run.command(args, self.root, (960, 540), first)
        self.assertEqual(command[-3:], ["+sprtmap", "base", first["crc"]])
        self.assertNotIn("+spmap", command)
        with self.assertRaises(ValueError):
            run.command(args, self.root, (960, 540))
        args.world = False
        with self.assertRaises(ValueError):
            run.command(args, self.root, (960, 540), first)
        self.assertEqual(run.command(args, self.root, (960, 540))[-2:], ["+spmap", "render_test"])
        marker = self.main/bsp.MARKER
        marker.write_bytes(bsp.marker(first))
        self.assertTrue(bsp.current(self.main, first, dict(bsp=first)))
        self.assertFalse(bsp.current(self.main, second, dict(bsp=first)))
        self.assertFalse(bsp.current(self.main, None, {}))
        marker.write_bytes(bsp.marker(second))
        self.assertFalse(bsp.current(self.main, first, dict(bsp=first)))
        for args in (["--zone", "A"], ["--page", "0"], ["--drop"], ["--camera", "0"],
                     ["--page", "1", "--slot", "1"]):
            with self.assertRaises(ValueError):
                bsp.select(self.pages, self.options("--world", *args))

    def test_wrong_input(self):
        for name in ("maps/../base.bsp", "maps/foo;quit.bsp", "maps/render_test.bsp", "maps/mp/map.bsp"):
            self.pages["I", 1][0].name = name
            with self.assertRaises(ValueError):
                bsp.select(self.pages, self.options("--world", "--page", "1"))

    def test_inline_slots_and_grouping(self):
        for zone, mode in (("A", "inline"), ("B", "script_brushmodel")):
            self.pages[zone, 0] = [
                catalog.Entry(zone, 0, 0, "inline", mode, "maps/base.bsp#*3"),
                catalog.Entry(zone, 0, 1, "inline", mode, "maps/base2.bsp#*3"),
                catalog.Entry(zone, 0, 2, "inline", mode, "maps/mp/other.bsp#*2")]
        opts = self.options("--inline", "--time", "0", "800")
        shots = bsp.select(self.pages, opts)
        groups = list(bsp.split(shots, self.pages, 64, 8))
        self.assertEqual(len(shots), 8)
        self.assertEqual(len(groups), 2)
        self.assertEqual([bsp.subject(s, self.pages) for s in groups[0]], ["maps/base.bsp"]*4)
        one = bsp.select(self.pages, self.options("--inline", "--zone", "A", "--map", "base"))
        self.assertEqual([s.key for s in one], ["A/0/0"])
        for bad in ("*0", "*02", "*510", "*-2", "*2#3", "*1;quit"):
            self.pages["A", 0][0].name = "maps/base.bsp#"+bad
            with self.assertRaises(ValueError):
                bsp.select(self.pages, opts)

    def test_inline_range_is_inclusive_and_never_uses_model_configstrings(self):
        names = [1, 255, 256, 378, 509]
        self.pages["B", 2] = [
            catalog.Entry("B", 2, i, "inline", "script_brushmodel", f"{self.path}#*{n}")
            for i, n in enumerate(names)]
        opts = self.options("--inline", "--inline-range", "256", "509")
        shots = bsp.select(self.pages, opts)
        self.assertEqual([s.slot for s in shots], [2, 3, 4])
        opts.inline_range = [378, 378]
        hit, = bsp.select(self.pages, opts)
        self.assertEqual(hit.slot, 3)
        opts.plan = self.root/"probe.plan"
        opts.plan.write_bytes(plans.encode(shots))
        with self.assertRaisesRegex(ValueError, "outside"):
            bsp.select(self.pages, opts)
        for limits in (["0", "1"], ["1", "510"], ["509", "511"], ["257", "256"]):
            with self.assertRaisesRegex(ValueError, "1..509"):
                bsp.select(self.pages, self.options("--inline", "--inline-range", *limits))
        for mode in ([], ["--world"], ["--static"]):
            with self.assertRaisesRegex(ValueError, "--inline"):
                bsp.requested(self.options(*mode, "--inline-range", "256", "509"))

    def test_motion_without_authored_pivot_stays_near_the_subject(self):
        plan = dict(origin="0,0,0", angles="0,0,0", authored="0")
        shot = plans.Shot("moving", "B", 2, 1, ms=3600)
        # Rz(90) sends (10000, -20000, 5) to (20000, 10000, 5).
        # Compensate that change in addition to the sinusoidal slide.
        game = dict(source="7", visible="1", linked="1", time="3600",
                    xyz="-10039.827,-30000,0", angles="0,90,0", forward="0,1,0",
                    pivot="center", mid="10000,-20000,5")
        pose = bsp.brush_pose(shot, plan, game)
        self.assertAlmostEqual(pose["origin"][1], -30000, places=2)
        authored = dict(game, pivot="source", xyz="-39.827,0,0")
        self.assertAlmostEqual(bsp.brush_pose(shot, dict(plan, authored="1"), authored)["origin"][0],
                               -39.827, places=2)
        for p, sample in ((plan, authored), (dict(plan, authored="1"), game),
                          (dict(plan, origin="20,0,0"), game), (plan, dict(game, xyz="-39.827,0,0")),
                          (plan, dict(game, mid="10000,inf,0")), (plan, dict(game, mid="10000,0,0")),
                          (dict(plan, authored="unknown"), game)):
            with self.assertRaises((ValueError, KeyError)):
                bsp.brush_pose(shot, p, sample)

    def test_rotation_cancels_at_zero_even_for_sloped_brush(self):
        g = dict(source="4", visible="1", linked="1", time="0", xyz="0,0,0",
                 angles="30,90,40", forward="0,.8660,-.5", pivot="center", mid="70,-4100,22")
        plan = dict(origin="0,0,0", angles="30,90,40", authored="0")
        shot = plans.Shot("moving", "B", 1, 2, ms=0)
        self.assertEqual(bsp.brush_pose(shot, plan, g)["origin"], [0, 0, 0])

    def test_inline_motion_uses_bsp_pivot_and_time(self):
        pose = dict(origin="100,20,3", angles="0,90,7")
        g = dict(source="4", visible="1", linked="1", time="1500",
                 xyz="189.775,20,3", angles="0,127.50,7", forward="-.6088,.7934,0")
        moving = plans.Shot("moving", "B", 1, 2, ms=1500)
        fixed = plans.Shot("fixed", "A", 1, 2, ms=1500)
        base = dict(g, xyz="100,20,3", angles="0,90,7", forward="0,1,0")
        self.assertAlmostEqual(bsp.brush_pose(moving, pose, g)["origin"][0], 189.775, places=3)
        self.assertEqual(bsp.brush_pose(fixed, pose, base)["angles"], [0, 90, 7])
        for shot, row in ((fixed, g), (moving, base), (moving, dict(g, time="1499")),
                          (moving, dict(g, forward="0,1,0")), (moving, dict(g, source="0")),
                          (moving, dict(g, xyz="nan,20,3")), (moving, dict(g, linked="0")),
                          (moving, dict(g, angles="0,127.50,8")), (moving, dict(g, visible="0"))):
            with self.assertRaises(ValueError):
                bsp.brush_pose(shot, pose, row)

    def test_inline_submit_requires_same_world_entity_and_pose(self):
        path = "maps/base.bsp"
        self.pages["B", 0] = [catalog.Entry("B", 0, 0, "inline", "script_brushmodel", path+"#*3")]
        shot = plans.Shot("test", "B", 0, 0, ms=0)
        source = dict(path=path)
        stages = [
            "game zone=B page=0 slot=0 ent=80 type=4 model=3 source=15 class=script_brushmodel pose=move time=0 angles=0,0,0 "
            "xyz=100,20,3 forward=1,0,0 visible=1 linked=1 name=*3",
            "bsp_plan zone=B page=0 slot=0 serial=5 source=15 class=script_brushmodel origin=100,20,3 angles=0,0,0 clear=1 "
            "eye=32,54,30 name=maps/base.bsp#*3",
            "snapshot ent=80 type=4 model=3 visible=1",
            "bsp_draw serial=5 map=maps/base.bsp surfaces=62 eye=32,54,30",
            "renderer ent=80 handle=8 lod=0 material=17 route=brush shader=wood",
            "brush_draw serial=5 map=maps/base.bsp ent=80 handle=8 model=*3 surface=0 "
            "xyz=100,20,3 forward=1,0,0 material=17 shader=wood",
            "client zone=B page=0 slot=0 ent=80 route=brush handle=8 received=1 submitted=1"]

        def observe(bad=-1, old="", new=""):
            text = "\n".join("[render_test] stage="+(s.replace(old, new) if i == bad else s)
                             for i, s in enumerate(stages))
            return bsp.observation(shot, self.pages, source, list(evidence.events(text)), "5", [], evidence.case_evidence)

        good = observe()
        self.assertEqual(good["status"], "PARTIAL")
        self.assertEqual(good["materials"], [("17", "wood")])
        self.assertEqual(good["brush_surfaces"][0]["model"], "*3")
        for change in [(0, "source=15", "source=16"), (2, "model=3", "model=4"),
                       (0, "time=0", "time=1500"), (1, "origin=100", "origin=101"),
                       (5, "serial=5", "serial=4"), (5, "maps/base.", "maps/base2."),
                       (5, "ent=80", "ent=81"), (5, "model=*3", "model=*4"),
                       (5, "100,20", "101,20"), (5, "1,0,0", "0,1,0"), (6, "submitted=1", "submitted=0")]:
            row = observe(*change)
            self.assertEqual(row["status"], "NOT_TESTED", change)
            self.assertNotIn("brush_surfaces", row)

    def inline_capture(self, rows, route, client="maps/base.bsp#*3", serial="5"):
        path = self.path
        self.pages["A", 0] = [catalog.Entry("A", 0, 0, "inline", "inline", path+"#*3")]
        shot = plans.Shot("test", "A", 0, 0, ms=0)
        pose = " xyz=100,20,3 forward=1,0,0"
        stages = [
            "game zone=A page=0 slot=0 ent=80 type=4 model=3 source=15 class=script_brushmodel "
            "pose=source time=0 angles=0,0,0 visible=1 linked=1 name=*3"+pose,
            "bsp_plan zone=A page=0 slot=0 serial=5 source=15 class=script_brushmodel origin=100,20,3 "
            "angles=0,0,0 clear=1 eye=32,54,30 name=maps/base.bsp#*3",
            "snapshot ent=80 type=4 model=3 visible=1",
            "bsp_draw serial=5 map=maps/base.bsp surfaces=62 eye=32,54,30",
            "renderer ent=80 handle=8 lod=0 serial="+serial+" "+route+pose,
            *rows,
            "client zone=A page=0 slot=0 ent=80 route=brush handle=8 received=1 submitted=1 name="+client]
        text = "\n".join("[render_test] stage="+s for s in stages)
        return bsp.observation(shot, self.pages, dict(path=path), list(evidence.events(text)), "5", [],
                               evidence.case_evidence)

    prefix = " serial=5 map=maps/base.bsp ent=80 handle=8 model=*3 xyz=100,20,3 forward=1,0,0 "
    clip = ("brush_skip"+prefix+"surface=0 material=-1 shader=- default=-1 reason=nodraw "
            "surfaceCount=1 soup=31 bspMaterial=7 flags=000040a0 contents=20020000 bspName=textures/common/clipmonster")
    empty = "route=brush-skip material=-1 shader=- default=-1"
    wood = ("brush_draw"+prefix+"surface=1 material=17 shader=wood default=0 reason=queued "
            "surfaceCount=2 soup=32 bspMaterial=9 flags=00000000 contents=00000001 bspName=textures/common/metal")
    rendered = "route=brush material=17 shader=wood default=0"

    def test_flag_skip_is_no_geometry_and_keeps_source_identity(self):
        row = self.inline_capture([self.clip], self.empty)
        self.assertEqual((row["status"], row["outcome"]), ("NOT_TESTED", "unavailable"))
        self.assertEqual(row["bsp_materials"], [("7", "textures/common/clipmonster")])
        self.assertEqual(row["materials"], [])
        self.assertNotIn("brush_surfaces", row)
        self.assertIn("renderer/brush-skip", row["flags"])
        self.assertIn("brush-nodraw", row["flags"])
        self.assertNotIn("renderer/default-shader", row["flags"])
        self.assertNotIn("brush-submission-unobserved", row["flags"])
        first = self.clip.replace("surfaceCount=1", "surfaceCount=2")
        second = ("brush_skip"+self.prefix+"surface=1 material=-1 shader=- default=-1 reason=skip "
                  "surfaceCount=2 soup=32 bspMaterial=8 flags=00000200 contents=00000000 bspName=textures/common/skip")
        row = self.inline_capture([first, second], self.empty)
        self.assertEqual([s["soup"] for s in row["brush_skips"]], ["31", "32"])
        self.assertIn("brush-skip", row["flags"])
        self.assertNotIn("brush-submission-unobserved", row["flags"])
        self.assertEqual(row["status"], "NOT_TESTED")
        for partial in ([first], [first, first], [first, second.replace("serial=5", "serial=4")]):
            row = self.inline_capture(partial, self.empty)
            self.assertIn("brush-submission-unobserved", row["flags"])

    def test_mixed_brush_keeps_real_fallback(self):
        first = self.clip.replace("surfaceCount=1", "surfaceCount=2")
        row = self.inline_capture([first, self.wood], self.rendered)
        self.assertEqual(row["status"], "PARTIAL")
        self.assertEqual(row["materials"], [("17", "wood")])
        self.assertNotIn("renderer/default-shader", row["flags"])
        self.assertEqual([s["surface"] for s in row["brush_surfaces"]], ["1"])
        self.assertEqual(len(row["brush_skips"]), 1)
        fallback = self.wood.replace("material=17 shader=wood default=0", "material=0 shader=<default> default=1")
        row = self.inline_capture([first, fallback], "route=brush material=0 shader=<default> default=1")
        self.assertEqual(row["status"], "PARTIAL")
        self.assertIn("renderer/default-shader", row["flags"])
        self.assertEqual(row["materials"], [("0", "<default>")])
        self.assertEqual(len(row["bsp_materials"]), 2)
        row = self.inline_capture([first], "route=brush-culled material=-1 shader=- default=-1")
        self.assertEqual(row["status"], "NOT_TESTED")
        self.assertIn("renderer/brush-culled", row["flags"])
        self.assertIn("brush-submission-unobserved", row["flags"])

    def test_inline_rejects_bad_material_and_owner(self):
        for old, new in (("material=-1", "material=0"), ("shader=-", "shader=<default>"),
                         ("default=-1", "default=1"), ("reason=nodraw", "reason=skip"),
                         ("bspMaterial=7", "bspMaterial=-1"), ("bspMaterial=7", "bspMaterial=65536"),
                         ("bspName=textures/common/clipmonster", "bspName=-"),
                         ("flags=000040a0", "flags=00004020"), ("contents=20020000", "contents=0"),
                         ("surface=0", "surface=1"), ("soup=31", "soup=-1")):
            row = self.inline_capture([self.clip.replace(old, new)], self.empty)
            self.assertIn("brush-source-invalid", row["flags"], old)
            self.assertNotIn("brush_skips", row)
        for old, new in (("serial=5", "serial=4"), ("handle=8", "handle=9"), ("model=*3", "model=*4"),
                         ("ent=80", "ent=81"), ("maps/base.", "maps/other."), ("100,20,3", "105,20,3")):
            row = self.inline_capture([self.clip.replace(old, new)], self.empty)
            self.assertIn("brush-submission-unobserved", row["flags"], old)
            self.assertNotIn("brush_skips", row)
        row = self.inline_capture([self.wood], self.rendered, serial="4")
        self.assertIn("brush-material-mismatch", row["flags"])
        row = self.inline_capture([self.clip], self.empty, "maps/base.bsp#*4")
        self.assertIn("brush-binding", row["flags"])
        self.assertNotIn("brush_skips", row)
        first = self.clip.replace("surfaceCount=1", "surfaceCount=2")
        for old, new in (("material=17", "material=-1"), ("material=17", "material=18"), ("shader=wood", "shader=-"),
                         ("shader=wood", "shader=glass"), ("surface=1", "surface=0"), ("soup=32", "soup=33"),
                         ("flags=00000000", "flags=00000080"), ("surfaceCount=2", "surfaceCount=3"),
                         ("default=0", "default=1"), ("bspMaterial=9", "bspMaterial=7")):
            row = self.inline_capture([first, self.wood.replace(old, new)], self.rendered)
            self.assertEqual(row["status"], "NOT_TESTED", old)
            self.assertNotIn("brush_surfaces", row)

    def test_source_and_eye(self):
        s = plans.Shot("test", "I", 1, 0)
        source, = bsp.sources(self.root, [[s]], self.pages)
        log = [
            f"bsp_open map={self.path} crc={source['crc']} bytes={source['size']} models=2",
            "select shot=test zone=I page=1 slot=0 time=850",
            "plan zone=I page=1 slot=0 solo=1 rows=1",
            f"bsp_plan zone=I page=1 slot=0 serial=2 source=1 class=info_player_start eye=1,2,3 name={self.path}",
            "frame serial=2 time=850 camera=1",
            f"bsp_draw serial=2 map={self.path} surfaces=18 eye=1,2,3",
            "capture w=2 h=1 path=screenshots/test.tga",
            "saved shot=test serial=2",
            "complete captured=1 expected=1 ok=1"]
        (self.main/"render_test.plan").write_bytes(plans.encode([s], self.pages))
        (self.main/"screenshots").mkdir()
        (self.main/"screenshots/test.tga").write_bytes(
            struct.pack("<BBB9xHHBB6B", 0, 0, 2, 2, 1, 24, 0, 0, 1, 2, 3, 4, 88))

        def capture(bad=-1, old="", new=""):
            data = "".join("[render_test] stage="+(t.replace(old, new) if i == bad else t)+"\n"
                           for i, t in enumerate(log))
            (self.main/"console.log").write_text(data, encoding="ascii")
            return evidence.evidence(self.main, self.pages, bsp=source)
        good = capture()
        self.assertTrue(good["complete"], good["errors"])
        row, = good["shots"][0]["cases"]
        self.assertEqual(row["status"], "PARTIAL")
        self.assertEqual(row["bsp_view"]["surfaces"], "18")
        for change in [(0, "crc=", "bad="), (0, self.path, "maps/wrong.bsp"),
                       (3, "serial=2", "serial=1"), (5, "serial=2", "serial=1")]:
            self.assertFalse(capture(*change)["complete"])


if __name__ == "__main__":
    unittest.main()

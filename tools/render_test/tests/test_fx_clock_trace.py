"""Clock receipts with a material already seen during menu registration."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fx_clock_trace as fx


class LiveClock(unittest.TestCase):
    def setUp(self):
        self.row = SimpleNamespace(name="fixture", page=7, slot=2, zone="G")
        self.target = "gfx/effects/cloud"
        self.draw = ("CoD1 FX draw: shader=gfx/effects/cloud image=gfx/effects/cloud.tga "
                     "default=0 tex2D=1 name/cache/gl=451/451/451 vertexAlpha=98..98")
        self.play = ("[render_test] stage=client kind=fx zone=G page=7 slot=2 name=fixture "
                     "route=efx accepted=1 handle=11")
        self.lines = [
            "CoD1 image pixels: name=gfx/effects/cloud.tga level=0 alpha=0..128", self.draw,
            "[render_test] stage=probe-start", self.draw, self.play, self.draw,
            "first", "second", "resume", self.draw,
        ]
        for age in (100, 850, 100):
            self.lines.extend([
                f"[render_test] stage=efx-clock serial=27 name=fixture page=7 slot=2 age={age} z=188 live=1",
                "seek",
            ])
        self.lines.extend(["[render_test] stage=probe-end", self.draw])
        self.shots = [dict(serial=27, line=line, time=age) for line, age in
                      zip((7, 8, 9, 12, 14, 16), (400, 400, 900, 100, 850, 100))]

    def read(self, height=188):
        return fx.collect("\n".join(self.lines), self.row, self.shots, self.target, height)

    def test_bounds(self):
        entry = self.read()
        self.assertEqual(entry["errors"]+entry["warnings"], [])
        self.assertNotIn("status", entry)
        self.assertEqual(len(entry["uploads"]), 1)
        self.assertEqual(entry["uploads"][0]["alpha"], "0..128")
        self.assertEqual([d["interval"] for d in entry["draws"]],
                         ["pregame", "unattributed", "live-candidate", "resume-or-seek", "after-probe"])
        self.assertEqual([e["age"] for e in entry["seeks"]], ["100", "850", "100"])

    def test_earlier_draw_does_not_count(self):
        self.lines[5] = self.draw.replace("cloud", "cloud2")
        self.assertEqual(self.read()["warnings"], ["no-distinct-live-draw-receipt"])

    def test_ambiguous_subject(self):
        for other in (self.play, None):
            with self.subTest(other=other):
                self.lines[3] = other or self.draw
                self.lines[4] = self.play if other else self.play.replace("slot=2", "slot=1")
                entry = self.read()
                self.assertIn("missing-or-ambiguous-live-script-play", entry["errors"])
                self.assertIn("no-distinct-live-draw-receipt", entry["warnings"])

    def test_binding_and_inactive_warning(self):
        self.lines[5] = self.draw.replace("/451/451", "/451/452").replace("tex2D=1", "tex2D=0")
        self.lines[10] = self.lines[10].replace("live=1", "live=0")
        self.assertEqual(self.read()["warnings"], ["default-or-disabled-live-texture",
                                                  "inactive-at-seek",
                                                  "inconsistent-live-texture-binding"])

    def test_height_and_serial(self):
        self.assertEqual(self.read(124)["errors"], ["unexpected-emitter-height"])
        self.lines[10] = self.lines[10].replace("serial=27", "serial=28")
        self.assertEqual(self.read(None)["errors"], ["unexpected-seek-stream"])

    def test_image_logical_name(self):
        self.lines[5] = self.draw.replace("shader=gfx/effects/cloud", "shader=alias")
        self.target = "GFX\\EFFECTS\\CLOUD.DDS"
        self.assertEqual(self.read()["warnings"], [])

    def test_command_is_opt_in(self):
        cmd = ["sample", "+spmap", "render_test"]
        actual = fx.enable(cmd, "clock", self.target, 188)
        self.assertEqual(cmd, ["sample", "+spmap", "render_test"])
        self.assertEqual(actual[-2:], cmd[-2:])
        self.assertEqual(actual[1:4], ["+set", "r_cod1FxTrace", "2"])
        self.assertEqual(actual[-5:-2], ["+set", "rt_fxheight", "188"])
        self.assertNotIn(self.target, actual)
        self.assertNotIn("rt_fxheight", fx.enable(cmd, "clock", self.target, None))
        for mode, value, argv in [("pickup", self.target, cmd), ("clock", ".tga", cmd),
                                  ("clock", self.target, ["exe", "x"*1024, "+spmap", "render_test"]),
                                  ("clock", self.target, ["exe"]+["+set"]*28+cmd[-2:])]:
            with self.assertRaises(ValueError):
                fx.enable(argv, mode, value, None)


if __name__ == "__main__":
    unittest.main()

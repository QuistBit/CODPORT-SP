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

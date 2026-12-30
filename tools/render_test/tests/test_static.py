"""Static world registration and capture accounting with synthetic local inputs."""
from dataclasses import replace
from io import BytesIO
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_map
import catalog
import evidence
import plans
import reports
import run
import static_pages as sp


def entries(data):
    n, off = struct.unpack_from("<II", data, 8 + 29*8)
    return data[off:off+n].decode("ascii")


class StaticTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.folder = self.root/"2x1/0000-001"
        self.home = self.folder/"main"
        (self.home/"screenshots").mkdir(parents=True)
        self.cat = self.root/"catalog"
        self.cat.mkdir()
        tsv, idx = b"#render_test_v1\n", b""
        for z, n, rows in (
                ("A", 0, "A\t0\t0\txmodel\tstatic\tz model\nA\t0\t1\txmodel\tstatic\tcrate\n"),
                ("A", 1, "A\t1\t0\txmodel\tstatic\tbox\n"),
                ("A", 2, "A\t2\t0\tinline\tinline\tmaps/test.bsp#*7\n"),
                ("I", 0, "I\t0\t0\txmodel\tlod\tcrate\n"),
                ("I", 1, "I\t1\t0\tbsp\tworld\tmaps/test.bsp\n")):
            idx += f"{z} {n} {len(tsv)} {len(rows)}\n".encode()
            tsv += rows.encode()
        for name, data in zip(catalog.CATALOG, (tsv, idx, b"#render_test_links_v2\n")):
            (self.cat/name).write_bytes(data)
        self.pages = plans.by_page(catalog.read_catalog(self.cat))
        self.shot = plans.Shot("test", "A", 0, 1)
        self.plan = plans.encode([self.shot], self.pages)
        self.bsp = sp.page_bsp([self.shot], self.pages)
        self.sha = evidence.digest(self.bsp)
        self.archive = sp.install(self.home, sp.pack(self.bsp), self.sha)

    def options(self, *args):
        return run.parser().parse_args(["--port", "p", "--game", "g", "--out", "o", "--static", *args])

    def test_pagination(self):
        shots = sp.static_selection(self.pages, self.options("--zone", "AI", "--all", "--camera", "1", "3"))
        groups = list(sp.static_segments(shots, 32, 8))
        self.assertEqual([(g[0].key, len(g)) for g in groups], [("A/0/-1", 2), ("A/1/-1", 2), ("I/0/-1", 2)])
        individual = sp.static_selection(self.pages, self.options("--each"))
        self.assertEqual(len(list(sp.static_segments(individual, 32, 8))), 3)
        self.assertEqual(sp.static_selection(self.pages, self.options("--name", "CRATE"))[0].key, "A/0/1")
        self.assertEqual(sp.static_selection(self.pages, self.options("--slot", "1"))[0].key, "A/0/1")
        with self.assertRaises(ValueError):
            sp.page_bsp(individual, self.pages)
        for args in (["--zone", "B"], ["--page", "2"], ["--anim", "move"], ["--drop"], ["--page", "-1"]):
            with self.assertRaises(ValueError):
                sp.static_selection(self.pages, self.options(*args))
        valid = self.options()
        valid.native_view = False
        command = run.command(valid, self.folder, (960, 540))
        self.assertEqual(command[command.index("rt_static")+1], "1")
        self.assertEqual(command[command.index("fs_homepath")+1], str(self.folder))
        valid.static = False
        self.assertNotIn("rt_static", run.command(valid, self.folder, (960, 540)))

    def test_map(self):
        self.assertEqual(entries(build_map.Range().world().serialize()).count('"misc_model"'), 6)
        self.assertEqual(entries(self.bsp).count('"misc_model"'), 1)
        self.assertIn('"_rt_static" "A0000:1"', entries(self.bsp))
        self.assertIn('"origin" "-2048 2048 0"', entries(self.bsp))
        self.assertNotIn("z model", entries(self.bsp))
        self.assertEqual(self.bsp, sp.page_bsp([self.shot, replace(self.shot, angle=64)], self.pages))
        full = entries(sp.page_bsp([replace(self.shot, slot=-1)], self.pages))
        self.assertIn('"origin" "-2163 2312 0"', full)
        self.assertIn('"origin" "-2163 2136 0"', full)
        self.assertEqual(full.count('"misc_model"'), 2)
        i = entries(sp.page_bsp([plans.Shot("i", "I", 0, 0)], self.pages))
        self.assertIn('"origin" "2048 -2048 0"', i)
        for shot in (replace(self.shot, solo=0), replace(self.shot, anim="move"),
                     replace(self.shot, page=2, slot=0)):
            with self.assertRaises(ValueError):
                sp.page_bsp([shot], self.pages)
        for name in ('bad"model', "bad\ntag", "../other", "x|y", "x"*57):
            self.pages["A", 0][1].name = name
            with self.assertRaises(ValueError):
                sp.page_bsp([self.shot], self.pages)

    def test_compression(self):
        packet = sp.pack(self.bsp)
        self.assertEqual(evidence.digest(packet), self.archive)
        with ZipFile(BytesIO(packet)) as f:
            self.assertEqual(f.namelist(), [sp.BSP])
            self.assertEqual(f.getinfo(sp.BSP).compress_type, ZIP_DEFLATED)
            self.assertEqual(f.read(sp.BSP), self.bsp)
        self.assertLess(len(packet), len(self.bsp))
        with self.assertRaises(FileExistsError):
            sp.install(self.home, packet, self.sha)
        self.assertFalse(sp.current(self.home, "wrong", self.archive))
        for extra in (False, True):
            with ZipFile(self.home/sp.ARCHIVE, "w") as f:
                f.writestr(sp.BSP, self.bsp, compress_type=ZIP_DEFLATED if extra else 0)
                if extra:
                    f.writestr("other", b"")
            self.assertFalse(sp.current(self.home, self.sha, evidence.digest((self.home/sp.ARCHIVE).read_bytes())))

    def capture(self, *changes):
        rows = [
            "static_load zone=A page=0 slot=1 source=2 xyz=-2048,2048,0 yaw=145 lod=0 surfaces=1 defaults=0 name=crate",
            "select shot=test zone=A page=0 slot=1 time=850",
            "plan zone=A page=0 slot=1 solo=1 rows=1",
            "static_plan zone=A page=0 slot=1 xyz=-2048,2048,0 yaw=145 name=crate",
            "frame serial=7 time=850 camera=1",
            "static_draw serial=7 zone=A page=0 slot=1 source=2 surface=0 lod=0 route=submitted material=55 shader=skins/wood",
            "capture w=2 h=1 path=screenshots/test.tga",
            "saved shot=test serial=7",
            "complete captured=1 expected=1 ok=1"]
        for n, old, new in changes:
            rows[n] = rows[n].replace(old, new)
        log = "".join("[render_test] stage="+r+"\n" for r in rows).encode()
        (self.home/"render_test.plan").write_bytes(self.plan)
        (self.home/"console.log").write_bytes(log)
        (self.home/"screenshots/test.tga").write_bytes(
            struct.pack("<BBB9xHHBB6B", 0, 0, 2, 2, 1, 24, 0, 0, 1, 2, 3, 4, 88))
        return evidence.evidence(self.home, self.pages, static=True)

    def test_evidence_and_resume(self):
        rec = self.capture()
        self.assertTrue(rec["complete"], rec["errors"])
        row, = rec["shots"][0]["cases"]
        self.assertEqual(row["status"], "PARTIAL")
        self.assertEqual(row["flags"], ["static-lod0-only"])
        self.assertEqual(row["materials"], [("55", "skins/wood")])
        self.assertNotIn("client", row)
        key = "2x1/0000"
        rec.update(key=key, static_map=self.sha, static_archive=self.archive)
        run.store(self.folder/"evidence.json", rec)
        spec = dict(schema="render_test_run_v1", chunks=[evidence.digest(self.plan)],
                    resolutions=[[2, 1]], settings=dict(static_maps=[self.sha]),
                    port=dict(files={"main/"+n: evidence.digest((self.cat/n).read_bytes()) for n in catalog.CATALOG}))
        run.store(self.root/"run.json", spec)
        run.store(self.root/"index.json", {key: "2x1/0000-001"})
        self.assertTrue(run.is_current(self.folder, key, self.plan, self.sha))
        self.assertFalse(run.is_current(self.folder, key, self.plan))
        self.assertEqual(reports.summarize(self.root)["routes"]["misc_model"], 1)
        item, = reports.observations(self.root)
        with self.assertRaises(ValueError):
            reports.validate_review(self.root, item, dict(status="PASS", code=item["code"],
                                    sha256=item["sha256"], reason="test", by="tester"))
        (self.home/sp.ARCHIVE).write_bytes(b"truncated")
        self.assertFalse(run.is_current(self.folder, key, self.plan, self.sha))
        with self.assertRaises(ValueError):
            list(reports.observations(self.root))

    def test_wrong_profile_and_stale_draw(self):
        for change in ((0, "static_load", "other"), (0, "source=2", "source=3"),
                       (0, "name=crate", "name=other"), (3, "yaw=145", "yaw=90"),
                       (3, "static_plan", "game"), (5, "surface=0", "surface=1")):
            self.assertFalse(self.capture(change)["complete"], change)
        for change in ((5, "serial=7", "serial=6"), (5, "submitted", "culled"),
                       (5, "submitted", "not-visited")):
            row, = self.capture(change)["shots"][0]["cases"]
            self.assertEqual(row["status"], "NOT_TESTED")
            self.assertNotIn("renderer", row)
        row, = self.capture((0, "surfaces=1", "surfaces=0 reason=mesh"))["shots"][0]["cases"]
        self.assertIn("static-load/mesh", row["flags"])


if __name__ == "__main__":
    unittest.main()

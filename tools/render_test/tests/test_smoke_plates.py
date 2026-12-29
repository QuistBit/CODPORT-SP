"""Synthetic render_test plate captures. Never launch processes or read installed data."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smoke_plates as tool


def catalog(root):
    root.mkdir(parents=True)
    head = b"#render_test_v1\n"
    page = (b"G\t0\t0\tshader\tmaterial\tgfx/test/template\n"
            b"G\t0\t1\tfx\teffect\tsmoke/blacksmokelinger\n")
    (root/"render_test.tsv").write_bytes(head+page)
    (root/"render_test.idx").write_bytes(f"G 0 {len(head)} {len(page)}\n".encode())
    (root/"render_test.links").write_bytes(b"#render_test_links_v2\n")


def plate(dark, live):
    w, h = tool.SIZE
    data = bytearray(struct.pack("<BBB9xHHBB", 0, 0, 2, w, h, 24, 32))
    for y in range(h):
        for x in range(w):
            bg = (20 if dark else 220) + x%2
            alpha = .6*max(0, 1-((x-35.5)**2+(y-35.5)**2)/324) if live else 0
            data.extend([round(bg*(1-alpha)+65*alpha)]*3)
    return data


def fixture(args, folder, cmd, timeout):
    home = folder/"main"
    shots = tool.plans.decode((home/"render_test.plan").read_bytes())
    (home/"screenshots").mkdir()
    lines = ["[render_test] stage=seed value=2003",
             "CoD1 image pixels: phase=upload-input name=gfx/effects/whitesmoke.tga level=0 "
             "rgbaFNV=abcdef32 alphaZero=1685 alpha255=38 pixels=4096"]
    for i, s in enumerate(shots, 1):
        active = int(s.ms in tool.ACTIVE)
        route = "efx-clock" if active else "efx-inactive"
        address = f"page={s.page} slot={s.slot}"
        lines.extend([
            f"[render_test] stage=select shot={s.label} zone=G {address} time={s.ms}",
            f"[render_test] stage=plan zone=G {address} solo=1 rows=1",
            f"[render_test] stage=efx-clock serial={i} {address} age={s.ms} live={active} "
            f"name={tool.NAME} up=0 z=188.00",
            f"[render_test] stage=client zone=G {address} kind=fx route={route} "
            f"handle=31 accepted={active} name={tool.NAME}",
            f"[render_test] stage=frame serial={i} tick=0 time={s.ms} expected=0 seen=0 "
            "submitted=0 camera=1 fog=0 origin=1793.0,2048.0,242.3 angles=5.0,0.0,0.0 "
            f"shaderClock={s.ms} traceVersion=2",
        ])
        if i == 2:
            lines.append("CoD1 FX draw: shader=gfx/effects/whitesmoke default=0 "
                         "image=gfx/effects/whitesmoke.tga name/cache/gl=84/84/84 "
                         "tex2D=1 alphaBits=8 env=0x2100 vertexAlpha=61..61 "
                         "blend=1,0x302,0x303 alphaTest=0,0x207,0.0 depth=1,0")
        path = f"screenshots/{s.label}.tga"
        (home/path).write_bytes(plate(folder.name == "d", active))
        lines.extend([f"[render_test] stage=capture path={path} w=72 h=72",
                      f"[render_test] stage=saved shot={s.label} serial={i} tick=0"])
    lines.append("[render_test] stage=complete captured=7 expected=7 ok=1")
    (home/"console.log").write_bytes("\n".join(lines).encode())
    return dict(exit_code=0, timed_out=False)


class SmokePlateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.catalog = self.root/"port"/"main"
        catalog(self.catalog)
        self.inputs = dict(catalog=tool.hashes(self.catalog, tool.CATALOG))

    def options(self, *args):
        return tool.parser().parse_args([
            "--port", str(self.root/"port"), "--game", str(self.root/"game"),
            "--out", str(self.root/"result"), *args])

    def test_map_geometry_and_archive(self):
        stock = tool.build_map.Range().world().serialize()
        for x in (2290, 2362):
            pair = tool.maps(x)
            neutral = tool.WallRange(x).world().serialize()
            if x == 2290:
                self.assertEqual(neutral, stock)
            self.assertIn(struct.pack("<3f", x, 1460, 0), neutral)
            self.assertIn(struct.pack("<3f", x+10, 2636, 320), neutral)
            for bsp, name in pair.values():
                self.assertTrue(name.startswith("textures/"))
                self.assertEqual(len(bsp), len(neutral))
                self.assertEqual(sum(a != b for a, b in zip(neutral, bsp)), 1)
                with ZipFile(io.BytesIO(tool.static_pages.pack(bsp))) as z:
                    self.assertEqual(z.namelist(), ["maps/render_test.bsp"])
                    self.assertEqual(z.read(z.namelist()[0]), bsp)
            self.assertNotEqual(pair["d"][0], pair["l"][0])
        with self.assertRaises(ValueError):
            tool.maps(0)

    def test_dry_run_and_subject(self):
        args = self.options("--dry-run", "--wall-x", "2290", "--first", "1250")
        with patch.object(tool, "snapshot", return_value=self.inputs), \
                patch.object(tool.run, "run_child") as child, redirect_stdout(io.StringIO()):
            self.assertEqual(tool.execute(args), 0)
            spec, packets, data, pages, shots = tool.prepare(args)
            child.assert_not_called()
        self.assertFalse(args.out.exists())
        self.assertEqual(spec["case"], "G/0/1")
        self.assertEqual([s.ms for s in shots], [0, 1250, 530, 2500, 3200, 6031, 530])
        self.assertTrue(all(s.camera == 1 and s.distance == 256 and s.height == 32 for s in shots))
        for key in tool.PLATES:
            cmd = spec["plates"][key]["command"]
            self.assertEqual(cmd[-2:], ["+spmap", "render_test"])
            self.assertNotIn("rt_static", cmd)
            self.assertEqual(cmd[cmd.index("rt_fxheight")+1], "188")
            self.assertEqual(cmd[cmd.index("fs_homepath")+1], str(args.out/key))
        path = self.catalog/"render_test.tsv"
        path.write_bytes(path.read_bytes().replace(b"blacksmokelinger", b"other_smoke_test"))
        with self.assertRaises(ValueError):
            tool.selection(self.catalog, 530)

    def test_new_output_only(self):
        for bad in (self.root, self.root/"port"/"fresh", self.root/"game"/"fresh"):
            args = self.options()
            args.out = bad
            with self.assertRaises(ValueError):
                tool.prepare(args)
        self.assertEqual(self.inputs["catalog"], tool.hashes(self.catalog, tool.CATALOG))

    def test_two_full_receipts_and_rejections(self):
        args = self.options()
        observed = {}
        with patch.object(tool, "SIZE", (72, 72)), \
                patch.object(tool, "snapshot", return_value=self.inputs), \
                patch.object(tool.run, "run_child", side_effect=fixture) as child:
            spec, packets, data, pages, shots = tool.prepare(args)
            self.assertEqual(spec["wall_x"], 2362)
            for key in tool.PLATES:
                observed[key] = tool.capture(args, key, spec, packets[key], data, pages, shots)
                trace = observed[key]["trace"]
                self.assertFalse(trace["warnings"])
                self.assertEqual(trace["draws"][0]["in_shot_window"], "smoke_3200")
            self.assertEqual(child.call_count, 2)
        phases = tool.measure(args.out, observed)
        self.assertEqual(set(phases), {"530", "1250", "2500", "3200"})
        self.assertTrue(all(r["status"] == "NOT_TESTED" for r in phases.values()))
        self.assertEqual(phases["530"]["unchecked_repeats"], [])
        self.assertEqual(phases["3200"]["unchecked_repeats"], ["smoke"])
        trace = observed["l"]["trace"]
        with patch.dict(trace["draws"][0], vertexAlpha="62..62"), self.assertRaises(ValueError):
            tool.match_stages(observed)
        with patch.dict(trace["uploads"][0], rgbaFNV="12345678"), self.assertRaises(ValueError):
            tool.match_stages(observed)
        branch = args.out/"d"
        text = (branch/"main/console.log").read_text("latin1")
        rows = observed["d"]["rows"]
        for before, after in (("84/84/84", "84/84/0"), ("alphaBits=8", "alphaBits=-1"),
                              ("alphaZero=1685", "alphaZero=0"), ("blend=1", "blend=0"),
                              ("61..61", "255..255")):
            self.assertTrue(tool.traces(text.replace(before, after), rows)["warnings"])
        sample = tool.run.load(branch/"evidence.json")["shots"][1]
        bad = text.replace("efx-clock serial=2", "efx-clock serial=1")
        with self.assertRaises(ValueError):
            tool.observations(sample, list(tool.evidence.events(bad)), shots[1])
        sample["camera"]["origin"] = "0,0,0"
        with self.assertRaises(ValueError):
            tool.observations(sample, list(tool.evidence.events(text)), shots[1])
        path = branch/"main/screenshots/smoke_530.tga"
        path.write_bytes(plate(True, False))
        with self.assertRaises(ValueError):
            tool.measure(args.out, observed)


if __name__ == "__main__":
    unittest.main()

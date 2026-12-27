"""Tiny, synthetic metadata fixtures. No game installation or extracted files."""
import gzip
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inventory  # noqa: E402


def make_bsp():
    data = bytearray(b"IBSP" + struct.pack("<I", 59) + bytes(33 * 8))

    def lump(number, payload):
        struct.pack_into("<II", data, 8 + 8 * number, len(payload), len(data))
        data.extend(payload)

    lump(0, struct.pack("<64sII", b"textures/test/solid@floor", 0, 0))
    lump(6, bytes(32))
    lump(27, b"".join(struct.pack("<24xII16x", off, n) for off, n in [(0, 1), (1, 1), (2, 0)]))
    lump(29, b'{"classname" "worldspawn"}\n'
             b'{"classname" "misc_model" "model" "xmodel/car" "model" "xmodel/ignored"}\n'
             b'{"classname" "script_vehicle" "model" "xmodel/car" "vehicletype" "rover"}\n'
             b'{"classname" "script_brushmodel" "model" "*1"}\n'
             b'{"classname" "trigger_multiple" "model" "*2"}\n'
             b'{"classname" "weapon_slot" "model" "xmodel/car"}\n\0')
    return bytes(data)


def make_model():
    data = struct.pack("<H6f", 14, -3, -2, -1, 3, 2, 1)
    for distance, name in [(0, b"chassis"), (500, b"far"), (0, b"")]:
        data += struct.pack("<f", distance) + name + b"\0"
    return data + bytes(8) + (struct.pack("<H", 1) + b"steel@body.tga\0") * 2


def fixtures():
    return {
        "maps/test.bsp": make_bsp(),
        "maps/test.gsc": ('// setmodel("not-a-model");\n'
                          '/* do not evaluate this */\n'
                          'self attach("xmodel/car","tag_test"); other setmodel(variable);\n'
                          'loadfx("tiny"); #using_animtree("motion"); maps\\shared::demo();'),
        "maps/shared.gsc": 'maps\\test::demo();',
        "xmodel/Car": make_model(),
        "xmodel/character_example": make_model(),
        "xmodelsurfs/chassis": struct.pack("<HH", 14, 1),
        "xmodelsurfs/far": struct.pack("<HH", 14, 1),
        "xmodelparts/chassis": struct.pack("<HHH", 14, 0, 1) + b"tag_test\0" + bytes(24),
        "xanim/pose": struct.pack("<HHHBH", 14, 2, 1, 0, 30) + b"\0\0tag_test\0",
        "animtrees/motion.atr": "base\n{\n pose\n}\n",
        "weapons/sp/tool": r"WEAPONFILE\radiantName\weapon_slot\gunModel\car\idleAnim\pose",
        "vehicles/rover": r"VEHICLEFILE\type\wheel\turretWeapon\tool",
        "shadertypes/world/solid.stype": "{ { map $textureName } }",
        "shadertypes/model/steel.stype": "{ { map $textureName } }",
        "skins/steel@body.dds": b"DDS " + bytes(124),
        "textures/test/solid@floor.tga": bytes(18),
        "fx/tiny.efx": "particle {\nshaders\n[\ngfx/smoke\n]\n}\n",
        "fxshaders/particle.shader": "gfx/smoke { {\n map /gfx/smoke\n blendFunc blend\n} }",
        "gfx/smoke.tga": bytes(18),
        "ui/root.menu": 'menuDef { background "gfx/hud/sample" }',
        "gfx/hud/sample.tga": bytes(18),
        "sound/audio.wav": b"",
    }


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.main = self.work / "Main"
        self.main.mkdir()
        self.out = self.work / "output"

    def pack(self, name, entries):
        path = self.main / name
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for k, v in entries.items():
                z.writestr(k, v)
        return path

    def scan(self, size=8, runtime=()):
        paths = inventory.pack_paths(self.work, [])
        inventory.build(paths, runtime, self.out, size)
        return json.loads(gzip.decompress((self.out / "inventory.json.gz").read_bytes()))

    def test_graph(self):
        base = self.pack("pak0.pk3", fixtures())
        before = base.read_bytes()
        patch = self.pack("PAK1.PK3", {"XMODEL/CAR": make_model()})
        before_patch = patch.read_bytes()
        report = self.scan()
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["summary"]["status"], {"NOT_TESTED": len(report["assets"])})
        a = report["assets"]
        car = a["xmodel/car"]
        self.assertEqual(car["archive"], patch.name)
        self.assertEqual(car["shadowed"][0]["archive"], base.name)
        self.assertEqual(len(car["lods"]), 2)
        self.assertNotIn("xmodelparts/far", a)
        self.assertNotIn("xmodel/not-a-model", a)
        self.assertNotIn("xmodel/ignored", a)
        self.assertEqual(a["maps/test.bsp"]["entity_count"], 6)
        self.assertIn("maps/test.bsp", a["gfx/smoke.tga"]["maps"])
        self.assertIn("maps/test.bsp", a["skins/steel@body.dds"]["maps"])
        self.assertIn("maps/test.bsp", a["weapons/sp/tool"]["maps"])
        self.assertEqual(a["maps/test.bsp"]["entities"][5]["weapon"], "weapons/sp/tool")
        self.assertIn("script_brushmodel", a["maps/test.bsp#*1"]["modes"])
        self.assertNotIn("scenes", a["maps/test.bsp#*2"])
        self.assertEqual(a["maps/test.gsc"]["computed"], {"setmodel": 1})
        self.assertEqual(a["maps/test.gsc"]["attachments"][0]["tag"], "tag_test")
        self.assertEqual(a["xanim/pose"]["bone_name_candidates"], ["xmodel/car", "xmodel/character_example"])
        self.assertEqual(a["shader:gfx/smoke"]["blend"], ["blend"])
        self.assertEqual(a["shader:skins/steel@body"]["source"], "shadertypes/model/steel.stype")
        self.assertEqual(base.read_bytes(), before)
        self.assertEqual(patch.read_bytes(), before_patch)
        self.assertEqual({p.name for p in self.out.iterdir()},
                         {"inventory.json.gz", "render_test.tsv", "render_test.idx"})

    def test_byte_index_and_reproducibility(self):
        data = fixtures()
        data.update({f"xmodel/object_{i:02}": make_model() for i in range(10)})
        self.pack("test.pk3", data)
        report = self.scan(size=3)
        contents = {p.name: p.read_bytes() for p in self.out.iterdir()}
        manifest = contents["render_test.tsv"]
        self.assertTrue(manifest.startswith(b"#render_test_v1\n"))
        self.assertNotIn(b"\r", manifest)
        self.assertEqual(set(report["summary"]["pages"]), set("ABCDEFGHI"))
        end = len(b"#render_test_v1\n")
        next_page = {}
        for row in contents["render_test.idx"].decode("ascii").splitlines():
            zone, p, start, n = row.split()
            self.assertEqual(int(start), end)
            self.assertEqual(int(p), next_page.get(zone, 0))
            next_page[zone] = int(p) + 1
            rows = manifest[end:end + int(n)].decode("ascii").splitlines()
            self.assertTrue(1 <= len(rows) <= 3)
            for slot, sample in enumerate(rows):
                fields = sample.split("\t")
                self.assertEqual(len(fields), 6)
                self.assertEqual(fields[:3], [zone, p, str(slot)])
                self.assertEqual(fields[3:5], rows[0].split("\t")[3:5])
                self.assertTrue(fields[-1])
            end += int(n)
        self.assertEqual(end, len(manifest))
        self.assertEqual(next_page, report["summary"]["pages"])
        self.assertEqual(report["summary"]["scenes"], len(manifest.splitlines()) - 1)
        self.scan(size=3)
        self.assertEqual(contents, {p.name: p.read_bytes() for p in self.out.iterdir()})

    def test_safe_degradation(self):
        data = fixtures()
        data.pop("xmodelsurfs/far")
        data.update({"../external.file": b"junk", "xmodel/a;exec": make_model(),
                     "xmodel/invalid": b"\x0e", "maps/bad.bsp": b"IBSP",
                     "maps/other.gsc": 'precacheModel("xmodel/lost"); setModel("../bad");'})
        self.pack("test.pk3", data)
        report = self.scan()
        a = report["assets"]
        self.assertEqual(a["xmodelsurfs/far"]["status"], "MISSING")
        self.assertEqual(a["xmodel/lost"]["status"], "MISSING")
        self.assertNotIn("scenes", a["xmodel/lost"])
        self.assertIn("read_error", a["xmodel/invalid"])
        self.assertIn("read_error", a["maps/bad.bsp"])
        self.assertNotIn("xmodel/a;exec", a)
        self.assertFalse((self.work / "external.file").exists())
        self.assertNotIn(b"../", (self.out / "render_test.tsv").read_bytes())
        with self.assertRaises(ValueError):
            self.scan(size=9)

    def test_runtime_observations(self):
        self.pack("test.pk3", fixtures())
        events = self.work / "runtime.jsonl"
        events.write_text(
            '{"kind":"xmodel","name":"CAR","stage":"CGAME","mode":"vehicle","map":"test"}\n' * 2
            + '{"kind":"image","name":"gfx/hud/sample","stage":"Renderer"}\n'
            + '{"kind":"xmodel","name":"new_model","map":"test","mode":"script_model","status":"PASS"}\n'
            + '{"kind":"fx","name":"some","mode":"weapon"}\n'
            + '{"kind":"image","name":"../../escape"}\n'
            + 'this is not a command\n', encoding="utf-8")
        report = self.scan(runtime=[events])
        self.assertEqual(report["summary"]["observations"], 4)
        self.assertEqual(report["summary"]["issues"]["invalid_observation"], 3)
        self.assertEqual(report["assets"]["xmodel/car"]["runtime_modes"], ["vehicle"])
        self.assertEqual(report["assets"]["xmodel/new_model"]["status"], "NOT_TESTED")
        self.assertTrue(report["assets"]["xmodel/new_model"]["runtime_only"])
        self.assertEqual(report["assets"]["gfx/hud/sample.tga"]["archive"], "test.pk3")
        self.assertNotIn("gfx/hud/sample", report["assets"])


if __name__ == "__main__":
    unittest.main()

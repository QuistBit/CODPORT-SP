"""Synthetic diagnostics only. No PK3, game, image, console dump or external path."""
from collections import Counter
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inventory  # noqa: E402
import runtime_log as rt  # noqa: E402


START = "------ Server Initialization ------"
SERVER = "Server: range"
LOAD = "LOADING... maps/range.bsp"
END = "----- Server Shutdown -----"
GAME = "[GSC binding] engine=E0000 server=100 restart=100 startupABI=2 wireABI=1"
CGAME = "CoD1 actor: checking cgame ABI; use matching cgamex86.dll"
ROW = "CoD1 WeaponDef 1 tool fields=80 unknown=1 alt= hash=01ab23cd"
BANK = "CoD1 original ordered weapon bank: 1 definitions, 1 families, registry 443-01234567"
IMAGE = "CoD1 stage image: gfx/spark -> gfx/spark.blend.dds (shader fx/fire)"
SHADER = ("CoD1 R48 shader type: material=skins/metal@case source=shadertypes/model/metal.stype "
          "hash=01234567 status=subset-compiled selected=00000001 excluded=00000002 stages=1 line=0 "
          "reason=supported fixed-function subset; native pixel parity unverified "
          "bakedVertexBridge=1 nativeSurface=00000000 ignoredSurface=0 runtimeHints=0")
STATIC = "CoD1 static model: xmodel/crate: 3 instances, 6 surfaces (rigid, LOD0, visual only)"
NATIVE = ("CoD1 Native-1 tool: idle=xanim/tool_idle (4 frames @ 30 fps), 2 surfaces, "
          "10 verts, 21 indexes, 0 tags, 200 bytes")
FX = "CoD1 NATIVE_EFX_R1: ready fx/flash.efx (2 components; mode 1)"
DROP = ("[ABDrop] stage=client tick=400 frame=420 ent=11 item=3 model=27 marked=1 start=390 "
        "move=6 still=0 route=weapon-drop handle=6 submitted=1 world=xmodel/weapon_Tool "
        "base=1.000,2.000,-4.000 xyz=0.000,1.000,2.000 fade=0.000,0.750")
CLIP = "[R211] RESOURCE_BYTES path=xanim/example bytes=128 fnv=abcd0123"
CLIPS = (CLIP, CLIP.replace("example", "gear").replace("128", "64"),
         CLIP.replace("example", "wire").replace("128", "32"))
NAMESPACE = "[R211] ANIMATION_NAMESPACE_RESOURCES catalogs=3 ATR=40,30,20 XAnim=128,64,32 map-receipt=1"
PLACED = "[Training] Example placed owner=123/4 model=xmodel/character_demo origin=0.0 -3.0 28.0"


def text(*lines):
    return "".join(line + "\r\n" for line in lines)


def parse(*lines):
    return list(rt.parse(io.StringIO(text(*lines))))


class RuntimeLogTest(unittest.TestCase):
    def test_map_requires_consensus(self):
        for inputs in ((SERVER, LOAD), (START, LOAD), (START, SERVER),
                       (START, SERVER, LOAD.replace("range", "other")),
                       (START, "Server: ../range", LOAD),
                       (START, "Server: mp_range", "LOADING... maps/mp_range.bsp"),
                       (START, "extra", SERVER, LOAD),
                       (START, SERVER, "[GSC_TICK] map=elsewhere active=1", LOAD)):
            with self.subTest(inputs=inputs):
                self.assertEqual(parse(*inputs, STATIC), [])
        events = parse(IMAGE, START, SERVER, SHADER, LOAD, IMAGE, END, STATIC)
        self.assertEqual(events, [{"kind": "image", "name": "gfx/spark.blend.dds", "map": "range",
                                   "stage": "RENDERER.stage_image", "mode": ""}])

    def test_boundaries_and_same_map_restart(self):
        for stop in (START, END, "Server: elsewhere", "----- CL_Shutdown -----", "map_restart 0",
                     "ERROR: failed", "^1ERROR: failed", "  Server: other", "----- Client Initialization -----", "RE_Shutdown( 0 )",
                     "[GSC_TICK] map=elsewhere active=1", "LOADING... maps/other.bsp", "LOADING... OTHER.BSP", GAME, CGAME):
            with self.subTest(stop=stop):
                rows = parse(START, SERVER, LOAD, STATIC, stop, DROP, START, SERVER, LOAD, NATIVE)
                self.assertEqual([r["kind"] for r in rows], ["xmodel", "xanim"])
        rows = parse(START, SERVER, GAME, ROW, BANK, START, "Server: other",
                     "LOADING... maps/other.bsp", IMAGE)
        self.assertEqual([(r["map"], r["kind"]) for r in rows], [("other", "image")])

    def test_weapon_publication(self):
        rows = parse(START, SERVER, GAME, ROW, BANK, CGAME, ROW, BANK, LOAD)
        self.assertEqual([x["stage"] for x in rows], ["GAME.weapon_bank", "CGAME.weapon_bank"])
        self.assertTrue(all(x["kind"] == "weapon" and x["name"] == "tool" and not x["mode"] for x in rows))
        for bad in ((ROW,), (BANK,), (ROW, ROW, BANK), (ROW.replace("1 tool", "2 tool"), BANK),
                    (ROW, BANK.replace("1 definitions", "2 definitions")),
                    (ROW, BANK.replace("1 families", "2 families")), (ROW + " invalid", BANK)):
            with self.subTest(bad=bad):
                self.assertEqual(parse(START, SERVER, GAME, *bad, LOAD), [])
        self.assertFalse(parse(START, SERVER, GAME, ROW, BANK, END, LOAD))
        self.assertFalse(parse(START, SERVER, ROW, BANK, CGAME, ROW, BANK, LOAD))
        for mismatch in ((ROW.replace("tool", "other"), BANK), (ROW, BANK.replace("01234", "abcd0"))):
            rows = parse(START, SERVER, GAME, ROW, BANK, CGAME, *mismatch, LOAD)
            self.assertEqual([r["stage"] for r in rows], ["GAME.weapon_bank"])

    def test_proven_stages(self):
        rows = parse(START, SERVER, LOAD, STATIC, SHADER, IMAGE, NATIVE, FX, DROP,
                     STATIC.replace("rigid", "bind pose"))
        self.assertEqual([(r["stage"], r["kind"], r["mode"]) for r in rows], [
            ("RENDERER.static_bake", "xmodel", "static"),
            ("RENDERER.shader_subset", "shader", ""),
            ("RENDERER.stage_image", "image", ""),
            ("RENDERER.native_idle", "xanim", ""),
            ("CGAME.fx_ready", "fx", ""),
            ("CGAME.weapon_drop_submit", "xmodel", "weapon"),
            ("RENDERER.static_bake", "xmodel", "static")])
        self.assertEqual(rows[1]["name"], "skins/metal@case")
        self.assertEqual(rows[3]["name"], "xanim/tool_idle")
        self.assertTrue(all(set(r) == {"kind", "name", "map", "stage", "mode"} for r in rows))
        self.assertEqual(rows[5]["name"], "xmodel/weapon_tool")

    def test_read_and_assignment_are_distinct(self):
        prefix = (START, "Server: training", GAME)
        load = "LOADING... maps/training.bsp"
        rows = parse(*prefix, *CLIPS, NAMESPACE, load, PLACED)
        self.assertEqual([(r["stage"], r["mode"]) for r in rows],
                         [("GAME.xanim_namespace", "")] * 3 + [("GAME.assigned_model", "")])
        self.assertFalse(parse(START, SERVER, GAME, *CLIPS, NAMESPACE, LOAD, PLACED))
        for bad in (CLIPS, CLIPS[:1] + (NAMESPACE,), CLIPS[::-1] + (NAMESPACE,),
                    CLIPS + (CLIP, NAMESPACE), CLIPS + (NAMESPACE.replace("receipt=1", "receipt=0"),),
                    CLIPS + (NAMESPACE.replace("128", "129"),)):
            self.assertFalse(parse(*prefix, *bad, load))
        self.assertFalse(parse(START, "Server: training", GAME, CLIP.replace("128", "0"),
                               "LOADING... maps/training.bsp", PLACED.replace("123/4", "123/0")))

    def test_refusals(self):
        bad = [
            IMAGE.replace("-> gfx/", "-> other/"), IMAGE.replace("spark.blend.dds", "spark"),
            SHADER.replace("subset-compiled", "unsupported"), SHADER.replace("metal.stype", "mud.stype"),
            SHADER.replace("stages=1", "stages=0"), SHADER.replace("00000001", "00000002"),
            STATIC.replace("3 instances", "0 instances"), STATIC.replace("6 surfaces", "5 surfaces"),
            "CoD1 static model: xmodel/demo unresolved/unsupported skin skins/object",
            "CoD1 static model: xmodel/demo unavailable/unsupported at mesh; skipped 1 instances",
            NATIVE.replace("4 frames", "0 frames"), NATIVE.partition("fps")[0],
            "CoD1 Native-2 demo: 8 composite bones, 2 surfaces, 5 XAnim leaves",
            "CoD1 R61 required source: material=skins/thing status=subset-compiled",
            "CoD1 PATCH35 view weapon tool: viewmodel_tool, 4 fire frames at 30 fps",
            FX.replace("ready", "incomplete"), FX.replace("2 components", "0 components"),
            "chat: " + STATIC, STATIC + " trailing text",
        ]
        for row in bad:
            with self.subTest(row=row):
                self.assertFalse(parse(START, SERVER, LOAD, row))
        for bad_name in ("C:/asset", "/root", "..", "a/../b", "a//b", "x;y", "a\\b", "z" * 64):
            self.assertFalse(parse(START, SERVER, LOAD, STATIC.replace("crate", bad_name)))

    def test_drop_requires_explicit_model_and_positive_submit(self):
        for src, dst in (("handle=6", "handle=0"), ("handle=6", "handle=-1"), ("model=27", "model=0"),
                         ("model=27", "model=256"), ("ent=11", "ent=1022"), ("item=3", "item=0"),
                         ("start=390", "start=450"), ("marked=1", "marked=0"), ("submitted=1", "submitted=0"),
                         ("world=xmodel/weapon_Tool", "world=-"), ("weapon-drop", "weapon-world"),
                         ("weapon-drop", "weapon-slot-missing"), ("stage=client", "stage=server"),
                         ("world=xmodel/", "world=models/"), ("move=6", "move=6 handle=5")):
            with self.subTest(src=src, dst=dst):
                self.assertFalse(parse(START, SERVER, LOAD, DROP.replace(src, dst)))
        self.assertFalse(parse(START, SERVER, LOAD, DROP.rsplit(" ", 1)[0]))

    def test_stream_integrity(self):
        raw = text(START, SERVER, LOAD, STATIC).encode("utf-8-sig")
        bad = b"A" * 65537 + text(IMAGE, DROP).encode()
        rejected = Counter()
        events = list(rt.parse(rt.log_lines(io.BytesIO(raw + bad)), rejected))
        self.assertEqual(len(events), 1)
        self.assertEqual(rejected["damaged_line"], 1)
        for ending in (b"\0\n", b"", b"\rword\n"):
            stream = io.BytesIO(text(START, SERVER, LOAD).encode() + IMAGE.encode() + ending)
            self.assertFalse(list(rt.parse(rt.log_lines(stream))))

    def test_isolated_sources_inventory_and_stable_pages(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            first, second = folder / "first.log", folder / "second.log"
            first.write_bytes(text(START, SERVER, GAME, ROW, BANK, LOAD, DROP, DROP, IMAGE,
                                   NATIVE, FX, SHADER, STATIC, STATIC.replace("crate", "character_demo")).encode())
            second.write_bytes(text(DROP, IMAGE, LOAD, SHADER).encode())
            original = first.read_bytes()
            out = folder / "events.jsonl"
            stats = rt.convert([first, second], out)
            self.assertEqual(stats["observations"], 9)
            self.assertNotIn(str(folder), out.read_text("utf8"))
            self.assertNotIn("frame", out.read_text("utf8"))
            catalog = inventory.Catalog()
            catalog.import_runtime(out)
            self.assertEqual(sum(catalog.runtime.values()), 9)
            self.assertTrue(all(k[1] != "invalid_observation" for k in catalog.problems))
            self.assertEqual(catalog.runtime["xmodel/weapon_tool", "maps/range.bsp",
                                             "CGAME.weapon_drop_submit", "weapon"], 2)
            self.assertEqual(catalog.assets["xanim/tool_idle"]["status"], "NOT_TESTED")
            self.assertIn("shader:skins/metal@case", catalog.assets)
            self.assertIn("weapons/sp/tool", catalog.assets)

            def catalog_with_known_assets():
                known = inventory.Catalog()
                for key in ("xmodel/weapon_tool", "xmodel/crate", "xmodel/character_demo"):
                    known.assets[key] = {"kind": "xmodel", "status": "NOT_TESTED"}
                known.assets["gfx/spark.blend.dds"] = {"kind": "image", "status": "NOT_TESTED"}
                known.assets["xanim/tool_idle"] = {"kind": "xanim", "status": "MISSING"}
                return known

            before = catalog_with_known_assets()
            plan = before.resolve()
            counts = inventory.scenes.export(before.assets, plan, 2, folder)
            index = [(folder / ("render_test." + ext)).read_bytes() for ext in ("tsv", "idx")]
            saved = folder / "inventory.json.gz"
            saved.write_bytes(gzip.compress(json.dumps(before.report(plan, 2, counts)).encode()))
            filtered = folder / "known.jsonl"
            stats = rt.convert([first, second], filtered, saved)
            self.assertEqual(stats["observations"], 4)
            self.assertEqual(stats["excluded"]["outside_static_plan"], 5)
            after = catalog_with_known_assets()
            after.import_runtime(filtered)
            self.assertEqual(sum(after.runtime.values()), 4)
            self.assertEqual(after.problems, {})
            updated = after.resolve()
            self.assertEqual(updated, plan)
            inventory.scenes.export(after.assets, updated, 2, folder)
            self.assertEqual(index, [(folder / ("render_test." + ext)).read_bytes() for ext in ("tsv", "idx")])
            self.assertEqual(first.read_bytes(), original)

    def test_no_overwrite_on_failure(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            src, dst = root / "input.jsonl", root / "output.jsonl"
            src.write_bytes(text(START, SERVER, LOAD, IMAGE).encode())
            dst.write_bytes(b"previous")
            with self.assertRaises(ValueError):
                rt.convert([src], src)
            with self.assertRaises(ValueError):
                rt.convert([src], root / "output.log")
            with self.assertRaises(OSError):
                rt.convert([src, root / "missing"], dst)
            self.assertEqual(dst.read_bytes(), b"previous")
            self.assertEqual(sorted(root.iterdir()), [src, dst])


if __name__ == "__main__":
    unittest.main()

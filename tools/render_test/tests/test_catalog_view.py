"""Synthetic tests for the offline scene index. No installed game data used."""
import gzip
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catalog_view as view  # noqa: E402
import inventory_links  # noqa: E402
from catalog import Entry  # noqa: E402
import inventory  # noqa: E402


class OfflineCatalog(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = root = Path(temp.name)
        pack = root / "pak0.pk3"
        with zipfile.ZipFile(pack, "w") as archive:
            archive.writestr("maps/example.gsc", 'loadfx("small");')
            archive.writestr("fx/small.efx", "iwfx 1\n")
            archive.writestr("xmodel/test", b"")
        event = root / "events.jsonl"
        evt = dict(kind="xmodel", stage="GAME", name="xmodel/test", map="demo")
        event.write_text((json.dumps(evt) + "\n") * 2, encoding="utf-8")
        self.base = root / "registry"
        inventory.build([pack], [event], self.base)
        self.write_links()
        self.cases = view.read_catalog(self.base)
        self.run = root / "capture"
        shutil.copytree(self.base, self.run / "catalog")

    def write_links(self):
        data = json.loads(gzip.decompress((self.base / "inventory.json.gz").read_bytes()))
        links, _ = inventory_links.resolve(data)
        (self.base / "render_test.links").write_bytes(links.encode("ascii"))

    def test_self_contained(self):
        data = view.assemble(self.base)
        self.assertEqual(len(self.cases), data["counts"]["cases"])
        rows = {r["path"]: r for r in data["rows"]}
        self.assertEqual(data["observations"], {})
        self.assertEqual(rows["xmodel/test"]["events"], [["maps/demo.bsp", "GAME", "", 2]])
        self.assertIn("maps/demo.bsp", data["maps"])
        self.assertTrue(rows["maps/example.gsc"]["refs"])
        rows["xmodel/test"]["path"] = "</script><img src=x>&"
        out = view.page(data)
        self.assertNotIn("<img src=x>", out)
        self.assertNotIn("innerHTML", out)
        self.assertNotIn("<!--LOCAL_ASSETS-->", out)
        raw = out.split('id="assets">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(raw), data)

    def test_bsp_safety(self):
        item = Entry("A", 0, 0, "inline", "inline", "maps/demo.bsp#*509")
        self.assertIn("--inline-range 509 509", view.commands(item))
        for bad in ("maps/mp/f.bsp#*1", "maps/demo.bsp#*510", "maps/demo.bsp#*0",
                    "maps/../f.bsp#*1", "maps/f.bsp", "maps/f.bsp#*1\n", "maps/f&b.bsp#*1"):
            item.name = bad
            self.assertEqual(view.commands(item), "")
        item = Entry("I", 1, 0, "bsp", "world", "maps/demo.bsp")
        self.assertIn("--world --map demo", view.commands(item))
        item = Entry("B", 2, 1, "xmodel", "script_model", "xmodel/test")
        self.assertTrue(view.commands(item).startswith("rt zone B\nrt page 2\nrt slot 1\n"))

    def test_mismatch_and_duplicates(self):
        with self.assertRaises(ValueError):
            view.assemble(self.base, [self.run, self.run])
        (self.run / "catalog/render_test.links").write_bytes(b"")
        with self.assertRaises(ValueError):
            view.assemble(self.base, [self.run])
        manifest = self.base / "inventory.json.gz"
        data = json.loads(gzip.decompress(manifest.read_bytes()))
        row = next(r for r in data["assets"].values() if r.get("scenes"))
        row["scenes"][0][3] = "changed"
        manifest.write_bytes(gzip.compress(json.dumps(data).encode()))
        with self.assertRaises(ValueError):
            view.assemble(self.base)

    def test_observations(self):
        first = next(iter(self.cases.values()))
        shot = dict(case=first.key, name=first.name, code="probe", status="PARTIAL", flags=[])
        with patch.object(view, "reviewed", return_value=[shot]):
            samples = view.assemble(self.base, [self.run])["observations"]
            self.assertEqual(samples[first.key], [["capture", "probe", "PARTIAL", []]])
            for status in ("PASS", "VERIFIED"):
                shot["status"] = status
                with self.assertRaises(ValueError):
                    view.assemble(self.base, [self.run])


if __name__ == "__main__":
    unittest.main()

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inventory_links as links


class BindingTest(unittest.TestCase):
    def setUp(self):
        self.items = {}

    def add(self, key, kind, slot=None, **extra):
        obj = self.items[key] = dict(kind=kind, archive="test.pk3", name=key.split("/")[-1], **extra)
        if slot is not None:
            obj["scenes"] = [["F", 3, slot, kind]]
        return obj

    def model(self, name, *names):
        self.add("xmodelparts/" + name, "xmodelparts", bones=list(names), roots=1)
        self.add("xmodelsurfs/" + name, "xmodelsurfs")
        return self.add("xmodel/" + name, "xmodel", lods=[dict(slot=0, name=name)])

    def rows(self):
        return links.resolve({"schema": "render_inventory_v1", "assets": self.items})

    def test_primary_viewmodel_and_strict_clip_tracks(self):
        self.model("hands", "origin", "tag_weapon")
        self.model("gun", "tag_weapon", "bolt")
        self.model("world", "")
        self.add("weapons/sp/w", "weapon", 0, refs=[
            ["handmodel", "xmodel/hands", 1], ["gunmodel", "xmodel/gun", 1],
            ["worldmodel", "xmodel/world", 1], ["fireanim", "xanim/fire", 1]])
        clip = self.add("xanim/fire", "xanim", 1, bone_count=2, bones=["origin", "bolt"])
        self.assertEqual(self.rows()[0], links.HEADER + "F\t3\t0\tw\tweapon\tworld\t-\n"
                         "F\t3\t1\tfire\trig\thands|gun@tag_weapon\tfire\n")
        self.items["xmodelparts/gun"]["bones"][0] = "tag_origin"
        self.assertEqual(self.rows()[1]["bindings"]["xanim/fire"]["basis"], "weapon_anim")
        clip["bones"][1] = "unknown"
        entry = self.rows()[1]["bindings"]["xanim/fire"]
        self.assertEqual(entry["basis"], "weapon_anim_partial")
        self.assertEqual(entry["unmapped"], ["unknown"])
        clip["bones"][0] = "other"
        self.assertIn("unsupported\t-\tfire\n", self.rows()[0])

    def test_vehicle_cooccurrence_and_fallback(self):
        self.model("tank", "")
        self.add("vehicles/car", "vehicle", 0)
        self.add("maps/f.bsp", "bsp", entities=[
            dict(model="xmodel/tank", vehicle="vehicles/car", indices=[1, 2])])
        self.assertIn("vehicle\ttank\t-", self.rows()[0])
        del self.items["xmodelsurfs/tank"]
        self.assertIn("unsupported\t-\t-", self.rows()[0])

    def test_combined_rig_and_ambiguous_names(self):
        self.model("body", "origin", "neck")
        self.model("head_fixture", "neck", "lip")
        self.add("character/actor.gsc", "gsc", refs=[
            ["setmodel", "xmodel/body", 1], ["attach", "xmodel/head_fixture", 1]])
        self.add("xanim/pose", "xanim", 0, bones=["origin", "lip"], bone_count=2)
        self.assertIn("suggested_rig\tbody|head_fixture\tpose", self.rows()[0])
        self.items["xmodelparts/head_fixture"]["bones"][0] = "other"
        self.assertIn("unsupported\t-\tpose", self.rows()[0])
        self.add("vehicles/car", "vehicle", 0)
        with self.assertRaises(ValueError):
            self.rows()

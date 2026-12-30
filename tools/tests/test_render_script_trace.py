"""Independent observations from campaign logs must not certify a frame."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "render_test"))
from script_trace import report


START = "------ Server Initialization ------"
MAP = "Server: pathfinder"
FRAME = "[script_render] stage=packet serial=7 tick=500 seq=12 entities=268 peak=268 bytes=370"
HEAD = "[script_render] stage={stage} serial=7 tick=500 {sequence}ent=77 {position}model=8 "
BODY = "path=xmodel/test_air density=679 hidden=0 route=pose epoch=4.58 gen=19 parts=1 nodes=2 lease=0.155 clip=test_spin "
TAIL = "xyz=0.000,-33.125,7.000 angles=0.000,0.000,90.000"
SERVER = HEAD.format(stage="snapshot", sequence="seq=12 ", position="index=257 clusters=0 ") + BODY + TAIL
CLIENT = HEAD.format(stage="client", sequence="", position="") + BODY + "handle=22 submitted=1 " + TAIL
DRAW = ("[render_test] stage=renderer ent=77 tick=525 handle=22 lod=0 material=142 route=skeleton "
        "shader=test_air serial=7 levels=0 default=0 " + TAIL)
LOG = [START, MAP, FRAME, SERVER, CLIENT, DRAW]


class ScriptReport(unittest.TestCase):
    def test_partial(self):
        r = report(LOG)
        self.assertEqual((r["rejected_lines"], len(r["objects"]), len(r["packets"])), (0, 1, 1))
        self.assertEqual(r["packets"][0]["peak"], 268)
        t, = r["objects"]
        self.assertEqual(t["map"], "pathfinder")
        self.assertEqual(t["status"], "NOT_TESTED")
        self.assertEqual(t["snapshot"][0]["xyz"][1], -33.125)
        self.assertEqual(t["observations"], ["outside-clusters", "outside-first-256"])
        self.assertEqual(t["renderer_candidates"][0]["material"], 142)

    def test_reuse(self):
        for boundary in (START, "Server: truckride", SERVER.replace("gen=19", "gen=20"),
                         SERVER.replace("lease=0.155", "lease=0.156"), "\0",
                         CLIENT.replace("submitted=1", "submitted=0").replace("route=pose", "route=pose-submit")):
            r = report(LOG[:-1] + [boundary, DRAW])
            self.assertEqual(r["unassociated_renderer_lines"], 1)
            self.assertFalse(any(t["renderer_candidates"] for t in r["objects"]))
        for old, new in (("handle=22", "handle=24"), ("serial=7", "serial=8"),
                         ("tick=525", "tick=701"), ("ent=77", "ent=78")):
            self.assertEqual(report(LOG[:-1] + [DRAW.replace(old, new)])["unassociated_renderer_lines"], 1)

    def test_reject(self):
        bad = [SERVER.replace("test_air", "../secret"), SERVER.replace("gen=19", "gen=0"),
               CLIENT.replace("submitted=1", "submitted=0"), CLIENT.replace("stage=client", "stage=unknown"),
               CLIENT.replace("route=pose", "route=faked"), CLIENT + " gen=32", CLIENT[:-3], FRAME + " peak=273"]
        q = report(bad)
        self.assertEqual(q["rejected_lines"], len(bad))
        self.assertFalse(q["objects"] or q["packets"])

    def test_plain(self):
        plain = SERVER.replace("route=pose", "route=plain").replace("parts=1 nodes=2", "parts=0 nodes=0")
        r = report([plain])
        self.assertEqual(r["objects"][0]["status"], "NOT_TESTED")
        self.assertIn("client-unobserved", r["objects"][0]["observations"])
        self.assertEqual(report([DRAW])["objects"], [])


if __name__ == "__main__":
    unittest.main()

"""Compare ordered pose samples without inventing motion for unobserved slots."""
import unittest

from pose_check import compare, read_pose
from test_campaign_log import tick


HEADER = b"[GSC R203] ACTOR_PREFIX_COMPLETE placed=2 returned=2 resources=9 hooks=10; text omitted\n"


def pose(owner, t, x="0.0"):
    return (f"[map pose] owner={owner} tick={t} clip=1 phase=0.12345 leaves=3 models=2 wire=29 "
            f"at={x} -13.1 0.1\n").encode()


def scene():
    return HEADER + pose(5, 50) + pose(6, 50) + tick(50) + pose(5, 100, "-25.1") + tick(100)


def pair(a, b):
    return compare(a, b, "pathfinder", "windows-x86", 50, 150)


class PoseChecks(unittest.TestCase):
    def test_rounding_and_extra_text(self):
        a = scene()
        comp = pair(a, a.replace(tick(100), tick(100, 55000)) + b"hidden name here\n")
        self.assertEqual(comp["status"], "OBSERVED_MATCH")
        self.assertNotIn("hidden", str(comp))
        self.assertEqual(comp["before"]["slots"]["5"]["displacement_over_25_ms"], 100)
        self.assertIsNone(comp["before"]["slots"]["6"]["displacement_over_25_ms"])
        self.assertNotEqual(comp["before"]["log_sha256"], comp["after"]["log_sha256"])

    def test_reorder(self):
        a = scene()
        comp = pair(a, a.replace(pose(5,50) + pose(6,50), pose(6,50) + pose(5,50)))
        self.assertEqual(comp["status"], "DIFFERENT")
        self.assertEqual(comp["first_difference"]["row"], 1)
        self.assertEqual(comp["changed_slots"], [])

    def test_shorter_and_changed(self):
        a = scene()
        missing = pair(a, a.replace(pose(5, 100, "-25.1"), b""))
        self.assertEqual(missing["first_difference"]["after"], None)
        self.assertEqual(missing["changed_slots"], [5])
        change = pair(a, a.replace(b"-25.1", b"-25.0"))
        self.assertIsNone(change["after"]["slots"]["5"]["displacement_over_25_ms"])
        self.assertEqual(change["status"], "DIFFERENT")
        self.assertEqual(pair(a, a.replace(b"hooks=10", b"hooks=11"))["status"], "DIFFERENT")

    def test_reject(self):
        a = scene()
        for bad in (a[:-1], a+a, a.replace(tick(100), b""), a.replace(b"leaves=3", b"leaves=0"),
                    a.replace(b"tick=100", b"tick=90"), a.replace(b"returned=2", b"returned=1"),
                    a.replace(HEADER, b""), HEADER+tick(50)+tick(100), a+b"ERROR: broken\n",
                    a+tick(150, name="dawnville"), a+b"[map pose] refused slot=7\n"):
            with self.assertRaises(ValueError):
                pair(a, bad)
        with self.assertRaises(ValueError):
            pair(b"MODE: 3, 640 x 480\n"+a, b"MODE: 4, 800 x 600\n"+a)
        part, _ = read_pose(a, "pathfinder", "windows-x86", 100, 150)
        self.assertEqual(part["observations"], 1)


if __name__ == "__main__":
    unittest.main()

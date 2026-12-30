"""Frame accounting when a step is split, deferred or never committed."""
from types import SimpleNamespace
import unittest

from stalls import longest, stalls
from test_benchmark import parse, trace


class Stalls(unittest.TestCase):
    def setUp(self):
        self.p = parse(trace())

    def test_split(self):
        data = stalls(self.p)
        a, b = data["worst_frames"]
        self.assertEqual((a["frame"], b["frame"]), (21, 20))
        self.assertEqual(b["slices"], [dict(target_ms=200, completed=False, wall_ms=.006)])
        self.assertEqual(a["slices"], [dict(target_ms=200, completed=True, wall_ms=.011)])
        tick, = data["worst_ticks"]
        self.assertEqual(tick["wall_ms"], .017)
        self.assertEqual(tick["parts"], 2)
        self.assertEqual(a["charged_server_ms"], .011)
        self.assertEqual(a["outside_slices_ms"], .016)
        self.assertEqual(data["by_completed_ticks"]["0"]["charged_server_ms"]["sum"], .006)
        for row in (tick, a, b):
            self.assertAlmostEqual(sum(row["groups_ms"].values()), row["wall_ms"])

    def test_half_open(self):
        self.assertEqual(stalls(self.p, 150, 200)["worst_ticks"], [])
        d = stalls(self.p, 200)
        self.assertEqual(d["frames"], 1)
        self.assertEqual(d["worst_ticks"][0]["parts"], 2)
        self.assertEqual(d["worst_frames"][0]["charged_server_ms"], .011)

    def test_uncommitted(self):
        self.p.tail[200] = self.p.steps.pop()
        self.p.frames.pop()
        d = stalls(self.p)
        self.assertEqual(d["slices_with_uncommitted_target"], 1)
        self.assertEqual(d["completed_ticks"], 0)

    def test_reject_invalid(self):
        for args in ((1,1), (6,5), (-1,0), (0,0,0), (201,0)):
            with self.assertRaises(ValueError):
                stalls(self.p, *args)
        self.p.frames[0].foreign = 1
        with self.assertRaisesRegex(ValueError, "another thread"):
            stalls(self.p)
        self.p.frames[0].foreign = 0
        self.p.slices[21].clear()
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            stalls(self.p)

    def test_exact_budget_and_gaps(self):
        vec = [SimpleNamespace(frame=i, ticks=t)
               for i,t in [(1,6), (2,7), (3,5), (4,8), (6,6), (7,9)]]
        self.assertEqual(longest(vec, 300, 60), dict(n=2, wall_ms=50, first_frame=6, last_frame=7))
        self.assertEqual(longest(vec, 300, 20), dict(n=0, wall_ms=0, first_frame=None, last_frame=None))


if __name__ == "__main__":
    unittest.main()

"""Synthetic coverage for frame-window selection. No game installation required."""
import unittest

from outer_frames import summary, window


def frame(i):
    return f"frame:{i} all:{i:3} sv: -1 ev: 14 cl: -2 gm:  1 rf:  2 bk:  3\r\n".encode()


class OuterFrames(unittest.TestCase):
    def setUp(self):
        self.rows = [frame(0), frame(1), b"ordinary console line\n", frame(2), frame(3)]

    def test_signed_residuals_and_boundaries(self):
        result = window(self.rows, 2, 4)
        self.assertEqual(result["frames"], [1, 2])
        self.assertEqual(result["n"], 2)
        self.assertEqual(result["fields"]["all"],
                         dict(mean=1.5, p50=1, p95=2, p99=2, p999=2, min=1, max=2, negative=0))
        for key in ("sv", "cl"):
            self.assertEqual(result["fields"][key]["negative"], 2)
        self.assertEqual(result["records_sha256"],
                         window(list(map(frame, range(4))), 2, 3)["records_sha256"])

    def test_quantiles(self):
        values = summary(reversed(range(1, 1001)))
        self.assertEqual([values[k] for k in ("p50", "p95", "p99", "p999", "max")],
                         [500, 950, 990, 999, 1000])

    def test_reject_incomplete_or_discontinuous_window(self):
        rows = self.rows
        for start, end in [(0, 4), (1, 4), (2, 5), (3, 4), (2, 3), (4, 2)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                window(rows, start, end)
        cases = [
            [frame(1), frame(2)], [frame(3), frame(4)], [frame(2)[:-7], frame(3)],
            [frame(2).replace(b"all:  2", b"all: -2"), frame(3)],
            [frame(2), frame(3).rstrip()], [frame(2), frame(4)],
            [frame(2), b"frame:3 broken\n", frame(3)], [],
        ]
        for tail in cases:
            with self.subTest(tail=tail), self.assertRaises(ValueError):
                window(rows[:3] + tail, 2, 4)


if __name__ == "__main__":
    unittest.main()

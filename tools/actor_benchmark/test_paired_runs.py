"""Recheck the comparison contract with synthetic times and recorded matrices."""
import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import paired_runs as series
from report import stats


def fixture(source):
    t = dict(case="move", count=2, repeat=0, status="MEASURED", maps={"bsp": "a"},
             runtime={"audio": "device"}, samples=[{"state": "0023beef"}],
             engine_tick_ms=stats([1, 2, 3]), frame_ms=stats([16, 17, 18]))
    return dict(schema="actor-matrix-v1", source=source, unchanged=True, settings=dict(profile=0),
                files={"WolfSP.exe": "0"*64}, cpu="host", platform="x86", archives={},
                trials={"move-02-00": t})


class PairedRuns(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.order = "ABBAABBA"
        self.paths = []
        for i, label in enumerate(self.order):
            path = self.root / str(i)
            path.write_text(json.dumps(fixture(label)), encoding="utf-8")
            self.paths.append(path)
        self.opts = argparse.Namespace(a=(str(self.root / "base"), "A"), b=(str(self.root / "new"), "B"),
                                       game=self.root / "game", order=self.order, out=self.root / "out")

    def test_summarize(self):
        result = series.summarize(self.order, self.paths)
        self.assertEqual(result["comparison"]["verdict"], "WITHIN_GATE")
        self.assertEqual(result["comparison"]["evidence"][0]["repeats"], 4)
        self.assertEqual([x["side"] for x in result["matrices"]], list(self.order))
        self.assertEqual([x["repeat"] for x in result["matrices"]], [0, 0, 1, 1, 2, 2, 3, 3])
        self.assertEqual(series.summarize("AB", self.paths[:2])["comparison"]["verdict"], "INSUFFICIENT")

    def test_regression(self):
        for label, path in zip(self.order, self.paths):
            if label == "A":
                continue
            doc = fixture("B")
            doc["trials"]["move-02-00"]["engine_tick_ms"] = stats([3, 3, 4])
            path.write_text(json.dumps(doc), encoding="utf-8")
        self.assertEqual(series.summarize(self.order, self.paths)["comparison"]["verdict"], "REGRESSION")

    def test_invalid_series(self):
        for order, paths in (("", []), ("AAB", self.paths[:3]), ("AXBA", self.paths[:4]),
                             ("AB", self.paths), ("ABBA", self.paths[:2]*2),
                             ("ABABABAB", self.paths)):
            with self.subTest(order=order), self.assertRaises(ValueError):
                series.summarize(order, paths)
        for key in ("audio", "repeat", "file", "status", "case", "retry", "unchanged"):
            data = fixture("A")
            trial = data["trials"]["move-02-00"]
            if key == "audio":
                trial["runtime"]["audio"] = "unavailable"
            elif key == "repeat":
                trial["repeat"] = 1
            elif key == "file":
                data["files"]["WolfSP.exe"] = "1"*64
            elif key == "status":
                trial["status"] = "INVALID"
            elif key == "case":
                data["trials"].clear()
            elif key == "retry":
                data["retry"] = {"attempt": 2}
            else:
                data["unchanged"] = False
            self.paths[-1].write_text(json.dumps(data), encoding="utf-8")
            with self.subTest(field=key), self.assertRaises(ValueError):
                series.summarize(self.order, self.paths)

    def test_planning(self):
        seq = series.plan(self.opts, ["--case", "damage", "--count", "4", "16", "32", "--vm", "results"])
        self.assertEqual([item.source for item in seq], list(self.order))
        self.assertEqual(len({item.out for item in seq}), 8)
        self.assertTrue(all(item.count == [4, 16, 32] and item.vm == "results" for item in seq))
        self.assertFalse(self.opts.out.exists())
        for option in ("--out", "--port", "--source", "--game", "--repeat"):
            with self.subTest(option=option), self.assertRaises(ValueError):
                series.plan(self.opts, [option, "2"])

    def test_stop_on_failed_process(self):
        with patch.object(series.bench, "run", side_effect=[0, 1]) as run:
            with self.assertRaisesRegex(ValueError, "stopped at 01-B"):
                series.run(self.opts, ["--case", "damage", "--count", "4"])
        self.assertEqual(run.call_count, 2)
        self.assertFalse((self.opts.out / "series.json").exists())
        self.assertEqual(json.loads((self.opts.out / "order.json").read_text())["order"], self.order)


if __name__ == "__main__":
    unittest.main()

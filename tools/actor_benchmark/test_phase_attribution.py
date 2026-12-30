#!/usr/bin/env python3
"""Exercise cycle selection, attribution and provenance of Actor timing data."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import phase_attribution as phase
from report import KEYS, Profile, Sample


def row(site, **fields):
    return [site] + [fields.get(k, 0) for k in KEYS[1:]]


def trace():
    profile = Profile.__new__(Profile)
    profile.hz, profile.mode, profile.tail = 1000, 1, {}
    profile.info = dict(hot=True, memory=True)
    profile.sites = [("GAME", "step", "scope"), ("VM", "body", "scope"),
                     ("VM", "input", "query"), ("VM", "rare", "scope")]
    profile.steps = []
    for frame, stamp in enumerate(range(150, 550, 50)):
        chosen = stamp in (200, 400)
        ticks = 11 if chosen else 4
        rows = {0: row(0, calls=1, total=ticks-1, self=3), 4: row(4, calls=2, self=3)}
        if chosen:
            rows[1] = row(1, calls=2, total=7, self=7, copied=512)
            rows[2] = row(2, calls=6, units=18, repeated=4)
        if stamp == 150:
            rows[3] = row(3, calls=3, total=1, self=1)
        profile.steps.append(Sample(frame, stamp, ticks, 1111, 200, rows))
    profile.frames = [Sample(s.frame, s.time, s.ticks+1, 1200, 210, {}) for s in profile.steps]
    return profile


def log():
    return b"".join((f"[GSC_TICK] map=test active=1 time={t} step=50 n=1 due=1 split=0 "
                     f"total_us={8000 if t == 200 else 5000} publish_us=90 idle_us=0 "
                     "idle_n=0 segments=1 max_segment_us=10 partial_calls=0 "
                     "thread_100ns=10 thread_cycles=300\n").encode() for t in range(150, 350, 50))


class Phases(unittest.TestCase):
    def test_scopes_and_event_counter(self):
        r = phase.trace_report(trace(), 150, 550, 200, 0)
        self.assertEqual((r["cycles"], r["selected"]["n"], r["others"]["n"]), (2, 2, 6))
        self.assertEqual(r["gap_ms"], 7.)
        self.assertAlmostEqual(sum(g["delta_ms"] for g in r["groups"]), 7.)
        self.assertEqual(len(r["scopes_per_step"]), 3)
        primary, base, rare = r["scopes_per_step"]
        self.assertEqual(primary["name"], "body")
        self.assertEqual(primary["delta"]["self_ms"], 7.)
        self.assertEqual(primary["selected"]["copied"], 512)
        self.assertEqual(base["delta"]["self_ms"], 0.)
        self.assertEqual(rare["delta"]["calls"], -.5)
        self.assertEqual(r["counters_per_step"][0]["delta"], dict(calls=6, units=18, repeated=4))

    def test_reject_bad_intervals(self):
        for args in ((150, 500, 200, 0), (150, 550, 25, 0), (150, 550, 200, 120),
                     (150, 550, 200, 200), (150, 550, 200, -50), (100, 500, 200, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                phase.trace_report(trace(), *args)

    def test_reject_partial_or_overlapping_steps(self):
        for cause in ("pieces", "foreign", "frame", "tail", "gap", "duplicate", "double_charge"):
            p = trace()
            if cause == "foreign":
                p.frames[1].foreign = 1
            elif cause == "frame":
                p.frames.pop(1)
            elif cause == "tail":
                p.tail[350] = p.steps[4]
            elif cause == "gap":
                p.steps.pop(2)
            elif cause == "duplicate":
                p.steps.insert(1, p.steps[1])
            elif cause == "double_charge":
                p.steps[0].rows[0][KEYS.index("self")] = 100
            else:
                setattr(p.steps[0], cause, 2)
            with self.subTest(cause=cause), self.assertRaises(ValueError):
                phase.trace_report(p, 150, 550, 200, 0)

    def test_unambiguous_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "console.log"
            src.write_bytes(log())
            args = (src, 150, 350, 200, 0)
            r = phase.analyze(*args, "test")
            self.assertEqual(r["source_sha256"], phase.digest(src))
            self.assertEqual((r["gap_ms"], r["cycles"], r["trimmed"]), (3., 1, 0))
            self.assertEqual(r["others"]["thread"]["cycles"]["observed"]["sum"], 900)
            with self.assertRaises(ValueError):
                phase.analyze(*args)
            with patch.object(phase, "digest", side_effect=["old", "new"]), self.assertRaises(ValueError):
                phase.analyze(*args, "test")
            src.write_bytes(log() * 2)
            with self.assertRaises(ValueError):
                phase.analyze(*args, "test")
            self.assertEqual(phase.analyze(*args, "test", 2)["run"], 2)
            src.write_bytes(log().replace(b" thread_100ns=10 thread_cycles=300", b"", 1))
            with self.assertRaises(ValueError):
                phase.analyze(*args, "test")
            src.write_bytes(log().replace(b"step=50", b"step=40"))
            with self.assertRaises(ValueError):
                phase.analyze(*args, "test")


if __name__ == "__main__":
    unittest.main()

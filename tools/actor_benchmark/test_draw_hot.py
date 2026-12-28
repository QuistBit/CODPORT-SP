#!/usr/bin/env python3
"""Check that each measured draw is charged once and only to known inputs."""
import copy
from pathlib import Path
from types import SimpleNamespace
import unittest

import draw_report
import instrument


def pair():
    site = ("Renderer", "R_DrawElements", "scope")
    frame = SimpleNamespace(frame=46, time=124600, foreign=0, rows={3: (3, 329, 1787871, 1787871, 1844723)})
    profile = SimpleNamespace(info={"hot": True}, hz=10000000, sites=[(), (), (), site], frames=[frame])
    actor = dict(entity=203, handle=3, part=1, lod=0, prior_handle=3, prior_lod=0,
                 indexes=6, model="first")
    other = dict(actor, entity=204, handle=4, prior_handle=4, indexes=24, model="second")
    draw = dict(kind="draw", frame=46, time_ms=124600, ordinal=8, peak=1, change=0, stage=1,
                ticks=1787871, material="shared", batch_indexes=30, indexes=30,
                subset=0, omitted=0, batch_actors=[actor, other], **{"pass": "generic"})
    change = dict(copy.deepcopy(draw), ticks=10, ordinal=7, change=1, peak=0)
    change["batch_actors"][0]["prior_lod"] = 1
    return profile, [dict(kind="begin", version=1, hz=profile.hz, threshold=20000), change, draw,
                     dict(kind="end", dropped=0, unmapped=0, omitted=0)]


class DrawReport(unittest.TestCase):
    def test_merge_and_lod(self):
        p, data = pair()
        result = draw_report.summary(p, data)
        self.assertEqual((result["peaks"], result["changes"]), (1, 1))
        self.assertEqual(result["peak_materials"][0]["peak_ms"], 178.7871)
        self.assertEqual(len(result["same_frame_changes"]), 1)
        self.assertEqual(result["heaviest"][0]["coverage"], "actor")
        self.assertEqual(len(result["heaviest"][0]["batch_actors"]), 2)
        self.assertFalse(draw_report.summary(p, data, until=124600)["peaks"])

    def test_partial_sources(self):
        for inputs, count, subset, expected in ((2, 6, 1, "batch_only"), (1, 30, 0, "actor_and_other"),
                                                (0, 30, 0, "no_actor_source")):
            p, data = pair()
            data[2]["batch_actors"] = data[2]["batch_actors"][:inputs]
            data[2].update(subset=subset, indexes=count)
            self.assertEqual(draw_report.verified(p, data)[1]["coverage"], expected)

    def test_reject_incomplete_or_wrong_profile(self):
        for i, patch in ((0, {"threshold": 100}), (1, {"change": 0}), (2, {"frame": 45}),
                         (2, {"time_ms": 124550}), (2, {"ticks": 1787870}), (2, {"ordinal": 7}),
                         (2, {"omitted": 1}), (2, {"indexes": 29}), (3, {"dropped": 1}),
                         (3, {"unmapped": 1})):
            p, data = pair()
            data[i].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                draw_report.verified(p, data)
        p, data = pair()
        for bad in (data[:-1], data[:2] + data[-1:], data[:3] + data[2:]):
            with self.assertRaises(ValueError):
                draw_report.verified(p, bad)

    def test_renderer_staging(self):
        paths = {"renderer/tr_shade.c", "renderer/tr_surface.c", "renderer/tr_cod1_turret_actor_submission.inc"}
        points = [s for s in instrument.load(instrument.HERE / "points") if s["path"] in paths]
        for hot in (False, True):
            for memory in (False, True):
                files, sites, _ = instrument.staging(instrument.ROOT, points, hot=hot, trace_memory=memory)
                self.assertEqual("R_DrawElements" in sites.labels, hot)
                if not hot:
                    self.assertFalse(any(b"C1Draw_" in body for body in files.values()))
                    continue
                self.assertIn("qcommon/c1draw_hot.inc", files)
                self.assertIn(b"C1Draw_Source(surface", files["renderer/tr_cod1_turret_actor_submission.inc"])
                self.assertIn(b"C1Draw_Record(numIndexes", files["renderer/tr_shade.c"])
                for key in ("surface", "srf"):
                    pos = files["renderer/tr_surface.c"].index(f"C1Draw_Append({key},".encode())
                    self.assertIn(b"RB_CHECKOVERFLOW(", files["renderer/tr_surface.c"][pos-90:pos])


if __name__ == "__main__":
    unittest.main()

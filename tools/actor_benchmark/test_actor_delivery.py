#!/usr/bin/env python3
"""Exercise the frame and clock boundaries of the Actor delivery audit."""
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile

import actor_delivery as delivery


def events():
    return dict(map="actor_benchmark", frame=12, frame_ms=30., tick_ms=2.,
                damage=dict(window=[2000, 6200], seed=2003), host_tick=4100, logical_tick=3050)


def fixture():
    # The first frame supplies the tick boundary for offset -1.
    ready = dict(frames=[], tick_ends=[], ticks=[], slices=[], thread_frames=[], thread_ticks=[])
    for index, clocks in enumerate(([3950], [4000], [4050, 4100], [], [4150])):
        for t in clocks:
            ready["ticks"].append([t, 2000, 50, 1, 1, 0])
            ready["thread_ticks"].append((1000, 12345))
        ready["tick_ends"].append(len(ready["ticks"]))
        ready["thread_frames"].append((5000, 123456))
        ready["frames"].append((ready["ticks"][-1][0], 30000, 10+index))
        ready["slices"].append(dict(simulation_ms=2*len(clocks), closed=len(clocks), yields=0,
                                    service_ms=1, other_ms=29-2*len(clocks)))
    return ready


def lines(number, cl=4):
    return (f"frame:{number} all: 30 sv: -2 ev:  1 cl:{cl:3} gm:  4 rf:  1 bk:  2\r\n"
            f"[GSC_FRAME] map=actor_benchmark time=4100 frame={number} wall_us=30000\r\n").encode()


def speeds():
    return delivery.speed_rows(b"".join(lines(n, v) for n, v in enumerate([8, 1, 10, 29, 22], 10)))


class Delivery(unittest.TestCase):
    def test_complete(self):
        rows = delivery.frame_window(fixture(), speeds(), events())
        self.assertEqual([x["frame"] for x in rows], [11, 12, 13, 14])
        self.assertEqual([x["steps_ms"] for x in rows], [[4000], [4050, 4100], [], [4150]])
        self.assertEqual(rows[1]["outside_tick_cpu_100ns"], 3000)
        self.assertEqual(rows[2]["outside_tick_cycles"], 123456)
        pair = delivery.totals(rows[1:3])
        self.assertEqual(pair["other_ms"], 54)
        self.assertEqual(pair["outside_tick_cycles"], 2*(123456-12345))
        self.assertEqual(pair["client_ms"], 39)
        self.assertEqual(pair["peak_client_ms"], 29)
        self.assertEqual(delivery.totals(rows[1:])["client_ms"], 61)

    def test_speeds(self):
        self.assertEqual(speeds()[12]["sv"], -2)
        for data in (lines(3)+lines(3), lines(3).replace(b"frame:3", b"frame:2"),
                     lines(3).replace(b"gm:", b"xx:"), lines(3).replace(b"\r\n[", b"\r\nx\r\n[")):
            with self.subTest(data=data), self.assertRaises(ValueError):
                delivery.speed_rows(data)

    def test_missing_and_split(self):
        for key, index, value in [("thread_ticks", 3, None), ("thread_frames", 3, (-1, 100000)),
                                  ("thread_frames", 2, (500, 30000)), ("thread_frames", 2, (2000, 5)),
                                  ("ticks", 3, [4100, 2000, 50, 1, 1, 1]), ("slices", 2, None),
                                  ("frames", 3, (4100, 30000, 12)), ("frames", 3, (4100, 30000, 18)),
                                  ("frames", 4, (6200, 30000, 14)), ("frames", 2, (4100, 29999, 12)),
                                  ("ticks", 3, [4050, 2000, 50, 1, 1, 0]), ("tick_ends", 2, 3)]:
            rec = fixture()
            rec[key][index] = value
            with self.subTest(key=key, bad=value), self.assertRaises(ValueError):
                delivery.frame_window(rec, speeds(), events())
        for key in ("simulation_ms", "closed", "yields"):
            rec = fixture()
            rec["slices"][3][key] += 1
            with self.subTest(key=key), self.assertRaises(ValueError):
                delivery.frame_window(rec, speeds(), events())
        rec = fixture()
        rec["frames"].pop()
        with self.assertRaises(ValueError):
            delivery.frame_window(rec, speeds(), events())

    def test_replaced_log(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root)/"console.log").write_bytes(lines(2))
            with patch.object(delivery, "console_event", return_value={"console_sha256": "0"*64}):
                with self.assertRaisesRegex(ValueError, "changed console"):
                    delivery.inspect(root, 4)


if __name__ == "__main__":
    unittest.main()

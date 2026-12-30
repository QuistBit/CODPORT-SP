#!/usr/bin/env python3
"""Reject ambiguous, partial or malformed timing windows, without a game install."""
import unittest

from campaign_log import extract


def tick(t, total=1000, name="pathfinder", due=1, n=1):
    return (f"[GSC_TICK] map={name} active=1 time={t} step=50 n={n} due={due} split=0 "
            f"total_us={total}.000 publish_us=11.000 idle_us=100.500 idle_n=2 "
            "segments=1 max_segment_us=1000.000 partial_calls=0\r\n").encode()


def frame(t, number):
    return f"[GSC_FRAME] map=pathfinder time={t} frame={number} wall_us=17500.125\n".encode()


def parse(data, **options):
    return extract(data, "pathfinder", "windows-x86", **options)


class ConsoleTimingTests(unittest.TestCase):
    def test_coarse_counters_join_only_their_own_frame(self):
        def speeds(n, bk):
            return f"frame:{n} all: 17 sv: -1 ev:  1 cl: -2 gm:  4 rf:  2 bk:{bk:3}\r\n".encode()

        data = (tick(1000) + frame(1000, 2) + tick(1050) + speeds(3, 2) + frame(1050, 3) +
                speeds(4, 12) + frame(1050, 4) + tick(1100) + speeds(5, 0) + frame(1100, 5))
        ordinary = parse(data, start=1050)["observed"]
        self.assertNotIn("com_speeds_ms", ordinary)
        out = parse(data, start=1050, speeds=True)["observed"]
        z = out["com_speeds_ms"]
        self.assertEqual(z["frames"], 3)
        self.assertEqual(z["counters"]["bk"]["p50"], 2)
        self.assertEqual(z["counters"]["cl"]["negative"], 3)
        self.assertEqual(z["largest_backend"][0]["frame"], 4)
        self.assertEqual([x["com_speeds_ms"]["bk"] for x in out["frame_work"]["worst"]], [2, 12, 0])
        self.assertEqual(out["frame_ms"], ordinary["frame_ms"])
        self.assertEqual(out["engine_tick_ms"], ordinary["engine_tick_ms"])
        with self.assertRaises(ValueError):
            parse(data, speeds=True)  # Frame 2 has no counters.
        for bad in (b"", speeds(5, 12), speeds(4, -1), speeds(4, 1 << 31),
                    speeds(4, 1) + speeds(4, 2), speeds(4, 12) + b"unrelated\n", b"frame:4 all: 17\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse(data.replace(speeds(4, 12), bad), start=1050, speeds=True)
        with self.assertRaises(ValueError):
            parse(tick(1000), speeds=True)

    def test_thread_counters_are_independent_and_optional(self):
        def sample(row, cpu, cycles):
            return row.rstrip() + f" thread_100ns={cpu} thread_cycles={cycles}\n".encode()

        data = (sample(tick(1000), 0, 100000) + sample(frame(1000, 1), 156250, -1) +
                sample(tick(1050), 156250, 70000) + sample(frame(1050, 2), 0, -1) +
                sample(tick(1100), -1, 99999))
        q = parse(data, stop=1100)["observed"]
        self.assertEqual(q["thread_ticks"]["samples"], 2)
        self.assertEqual(q["thread_ticks"]["cpu_ms"]["zero"], 1)
        self.assertEqual(q["thread_ticks"]["cpu_ms"]["observed"]["sum"], 15.625)
        self.assertEqual(q["thread_ticks"]["cycles"]["observed"]["sum"], 170000)
        self.assertEqual(q["thread_frames"]["cycles"]["unavailable"], 2)
        self.assertIsNone(q["thread_frames"]["cycles"]["observed"])
        self.assertEqual(parse(data)["observed"]["thread_ticks"]["cpu_ms"]["unavailable"], 1)
        self.assertNotIn("thread_ticks", parse(tick(1000))["observed"])
        for bad in (sample(tick(1000), -2, 1), sample(tick(1000), 0, 1 << 64),
                    sample(tick(1000), 0, 10) + tick(1050), tick(1000).rstrip() + b" thread_100ns=50\n"):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_tick_phases_use_complete_cycles_and_absolute_time(self):
        def sample(i, cost, cpu, cycles):
            return tick(1050 + 50*i, cost).rstrip() + (
                f" thread_100ns={cpu} thread_cycles={cycles}\n").encode()
        data = b"".join(sample(i, 60000 if i in (3, 7, 8) else 12000,
                               -1 if i == 3 else 0 if i == 7 else 156250,
                               -1 if i == 7 else 10+i) for i in range(9))
        r = parse(data, period=200)["observed"]
        self.assertEqual(r["engine_tick_ms"]["over_50ms"], 3)
        f = r["tick_phases"]
        self.assertEqual(f["window_ms"], [1050, 1450])
        self.assertEqual((f["trimmed"], f["cycles"]), (1, 2))
        self.assertEqual([x["offset_ms"] for x in f["phases"]], [0, 50, 100, 150])
        self.assertEqual([x["engine_tick_ms"]["over_50ms"] for x in f["phases"]], [2, 0, 0, 0])
        hot = f["phases"][0]["thread_ticks"]
        self.assertEqual(hot["cpu_ms"]["unavailable"], 1)
        self.assertEqual(hot["cpu_ms"]["zero"], 1)
        self.assertEqual(hot["cycles"]["unavailable"], 1)
        self.assertEqual(hot["cycles"]["observed"]["sum"], 13)
        self.assertNotIn("tick_phases", parse(data)["observed"])

    def test_period_from_plain_ticks(self):
        data = b"".join(tick(t) for t in range(1000, 1300, 50))
        f = parse(data, start=1050, stop=1250, period=100)["observed"]["tick_phases"]
        self.assertEqual((f["trimmed"], f["cycles"]), (0, 2))
        for phase in f["phases"]:
            self.assertNotIn("thread_ticks", phase)
            self.assertEqual(phase["engine_tick_ms"]["n"], 2)
        for period in (0, -50, 50, 51, 350, 100.0, True):
            with self.assertRaises(ValueError):
                parse(data, period=period)

    def test_complete_loops_are_separate(self):
        observe = parse(tick(1000, 11500) + frame(1000, 1) + frame(1000, 2) +
                        tick(1050) + frame(1050, 3) + tick(1100, 70000), stop=1100)
        q = observe["observed"]
        self.assertEqual(q["engine_tick_ms"]["n"], 2)
        self.assertEqual(q["engine_tick_ms"]["over_2ms"], 1)
        self.assertEqual(q["engine_tick_ms"]["mean"], 6.25)
        self.assertEqual(q["frame_ms"]["n"], 3)
        self.assertAlmostEqual(q["frame_ms"]["max"], 17.500125)
        self.assertEqual(q["frame_ms"]["over_60hz"], 3)
        self.assertEqual(q["engine_tick_ms"]["peak_at_ms"], 1000)

    def test_completed_ticks_by_log_order(self):
        rows = (tick(500) + frame(500, 48) + frame(500, 49) +
                tick(550, 2100, due=2) + tick(600, 4500, due=2, n=2) +
                frame(600, 50).replace(b"17500.125", b"23900.500") + frame(600, 51))
        q = parse(rows)["observed"]["frame_work"]
        self.assertEqual(q["frames"], 4)
        self.assertEqual(q["by_completed_ticks"], {"0": 2, "2": 1})
        self.assertEqual(q["unmatched"], {"no_preceding_frame": 1})
        peak = q["worst"][0]
        self.assertEqual([x["time_ms"] for x in peak["ticks"]], [550, 600])
        self.assertEqual(peak["frame"], 50)
        self.assertAlmostEqual(peak["wall_ms"], 23.9005)
        self.assertAlmostEqual(peak["completed_ms"], 6.6)
        cropped = parse(rows, start=600)["observed"]["frame_work"]
        self.assertEqual(cropped["frames"], 2)
        self.assertEqual(cropped["worst"][0], peak)
        self.assertIsNone(parse(tick(500))["observed"]["frame_work"])

    def test_frame_without_match_keeps_the_wall_sample(self):
        prev = tick(500) + frame(500, 42)
        for reason, extra in (
                ("split_tick", tick(550).replace(b"split=0", b"split=1").replace(
                    b"segments=1", b"segments=2") + frame(550, 43)),
                ("clock_mismatch", tick(550) + frame(500, 43)),
                ("tick_sum_exceeds_wall", tick(550, 20000) + frame(550, 43))):
            with self.subTest(reason=reason):
                q = parse(prev + extra)["observed"]["frame_work"]
                self.assertEqual(q["frames"], 2)
                self.assertEqual(q["unmatched"][reason], 1)
                self.assertNotIn("completed_ms", q["worst"][1])
                self.assertEqual(q["worst"][1]["unmatched"], reason)

    def test_exact_server_segments_cross_draws(self):
        def sliced(t, n, active, closed, yields=0, idle=0):
            return frame(t, n)[:-1] + (
                f" slice_us={active}.000 service_us={idle}.000 yields={yields}"
                f" closed={closed} idle_n={int(bool(idle))}\n").encode()

        start = tick(500) + sliced(500, 48, 1000, 1)
        first = sliced(500, 49, 800, 0, 2, 50)
        finish = (tick(550, 2000, due=2).replace(b"split=0", b"split=1").replace(
            b"segments=1", b"segments=3") + tick(600, 800, due=2, n=2) +
            sliced(600, 50, 2000, 2).replace(b"17500.125", b"23900.500"))
        result = parse(start + first + finish)["observed"]["frame_work"]
        self.assertEqual(result["unmatched"]["split_tick"], 1)
        self.assertEqual(result["segments"]["closed_ticks"], 3)
        self.assertEqual(result["segments"]["by_closed"], {"0": 1, "1": 1, "2": 1})
        self.assertEqual(result["segments"]["with_yields"], 1)
        self.assertAlmostEqual(result["segments"]["simulation_ms"]["sum"], 3.8)
        self.assertAlmostEqual(result["segments"]["service_ms"]["sum"], .05)
        top = result["worst"][0]
        self.assertEqual(top["segments"]["simulation_ms"], 2.)
        self.assertAlmostEqual(top["segments"]["other_ms"], 21.9005)
        self.assertNotIn("completed_ms", top)
        for extra in (sliced(500, 49, 18000, 0, 1), sliced(500, 49, 800, 0),
                      sliced(500, 49, 800, 2), sliced(500, 49, 17000, 0, 1, 600),
                      tick(550, 1200) + sliced(550, 49, 800, 1),
                      first + finish.replace(b"slice_us=2000", b"slice_us=805"),
                      frame(500, 49), first.replace(b"idle_n=1", b"idle_n=0"),
                      first.replace(b" service_us=50.000", b"")):
            with self.subTest(payload=extra), self.assertRaises(ValueError):
                parse(start + extra)

    def test_matched_deployment(self):
        rows = [b"[CODPORT] WolfSP engine E0737 (campaign)\r\n", b"MODE: -1, 960 x 540 windowed hz:60\n",
                b"GL_RENDERER: llvmpipe\n"]
        for t in range(1000, 36000, 50):
            if t in (16000, 17000):
                rows.append(b"^5 SWAP PARACHUTES\r\n")
            rows.append(tick(t, total=13000 if t >= 22250 else 1200))
        data = b"".join(rows)
        result = parse(data, deployment=True)
        self.assertEqual(result["deploy_ticks"], [16000, 17000])
        self.assertEqual(result["before"]["window_ms"], [2000, 15600])
        self.assertEqual(result["after"]["window_ms"], [22250, 35850])
        self.assertEqual(result["before"]["engine_tick_ms"]["n"], 272)
        self.assertEqual(result["after"]["engine_tick_ms"]["n"], 272)
        self.assertEqual(result["after"]["engine_tick_ms"]["mean"], 13)
        self.assertIsNone(result["after"]["frame_ms"])
        self.assertTrue(result["settings"]["software"])
        self.assertEqual(result["settings"]["resolution"], [960, 540])
        self.assertEqual(result["settings"]["build"], "E0737")
        with self.assertRaises(ValueError):
            parse(data.replace(tick(24000, 13000), b""), deployment=True)
        with self.assertRaises(ValueError):
            parse(data.replace(b"SWAP PARACHUTES", b"no marker"), deployment=True)

    def test_clock_outliers_preserve_alignment_and_signed_differences(self):
        def sample(row, cpu, cycles):
            return row.rstrip() + f" thread_100ns={cpu} thread_cycles={cycles}\n".encode()

        data = (sample(tick(1000, 400000), 3900000, 99999) +
                sample(frame(1000, 1), 0, 0) +
                sample(frame(1000, 2), 312500, 101) +
                sample(tick(1050, 250000), 0, -1) +
                sample(tick(1100, 500000), -1, 9090) +
                sample(tick(1150, 900000), 0, 11))
        q = parse(data, stop=1150)["observed"]
        t = q["clock_outliers"]["ticks"]
        self.assertEqual((t["observed"], t["missing_cpu"]), (2, 1))
        self.assertEqual([v["time_ms"] for v in t["longest"]], [1100, 1000, 1050])
        self.assertIsNone(t["longest"][0]["wall_minus_cpu_ms"])
        self.assertEqual(t["longest"][0]["thread_cycles"], 9090)
        self.assertEqual(t["longest"][1]["thread_cpu_ms"], 390)
        self.assertEqual(t["longest"][1]["wall_minus_cpu_ms"], 10)
        self.assertEqual(t["largest_difference"][0]["time_ms"], 1050)
        self.assertIsNone(t["largest_difference"][0]["thread_cycles"])
        self.assertEqual(t["wall_minus_cpu_ms"]["sum"], 260)
        f = q["clock_outliers"]["frames"]
        self.assertEqual([v["frame"] for v in f["longest"]], [1, 2])
        self.assertEqual(f["longest"][0]["thread_cycles"], 0)
        self.assertAlmostEqual(f["longest"][1]["wall_minus_cpu_ms"], -13.749875)
        self.assertEqual(f["wall_minus_cpu_ms"]["n"], 2)
        q = parse(sample(tick(1000), -1, 4))["observed"]["clock_outliers"]["ticks"]
        self.assertIsNone(q["wall_minus_cpu_ms"])
        self.assertEqual(q["largest_difference"], [])
        self.assertNotIn("clock_outliers", parse(tick(1000))["observed"])

    def test_load_selection(self):
        second = tick(1000, total=7000)
        data = tick(1000) + tick(1050) + tick(1100, name="training") + second
        for args in ({}, {"run": 0}, {"run": 3}):
            with self.assertRaises(ValueError):
                parse(data, **args)
        self.assertEqual(parse(data, run=2)["observed"]["engine_tick_ms"]["mean"], 7)
        self.assertEqual(parse(tick(1000) + second, run=2)["runs"], 2)

    def test_refusals(self):
        for data in (b"^5 SWAP PARACHUTES\n", tick(50, name="training"),
                     tick(50) + tick(150), tick(1000, n=2, due=1),
                     tick(50).replace(b"split=0", b"split=2"),
                     tick(50).replace(b"segments=1", b"segments=2"),
                     tick(50) + frame(50, 18) + frame(50, 20),
                     tick(50) + b"[GSC_TICK_INVALID] broken\n",
                     tick(50).replace(b"total_us=1000", b"total_us=nan"),
                     tick(50).replace(b"active=1", b"active=0"),
                     tick(50) + tick(100).replace(b"step=50", b"step=51")):
            with self.assertRaises(ValueError):
                parse(data)
        raw = parse(tick(50) + tick(100)[:-3])
        self.assertTrue(raw["incomplete_last_line"])
        self.assertEqual(raw["observed"]["engine_tick_ms"]["n"], 1)


if __name__ == "__main__":
    unittest.main()

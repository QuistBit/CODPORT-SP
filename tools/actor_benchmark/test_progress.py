"""Synthetic Actor benchmark process and frame telemetry. No engine launch."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import bench
from bench_progress import Progress, batches
import compare


def tick(ms, n=1, due=1, total=1000):
    return (f"[GSC_TICK] map=actor_benchmark active=1 time={ms} step=50 n={n} due={due} "
            f"split=0 total_us={total}.000 publish_us=500.000\n")


def frame(ms, number, wall):
    return f"[GSC_FRAME] map=actor_benchmark time={ms} frame={number} wall_us={wall}.000\n"


def sample(ms):
    return (f"[ActorBench] sample ms={ms} steps={1+ms//50} actors=0 live=0 wire=0 moving=0 "
            "enemies=0 peak=0 born=0 moved=0 hurt=0 died=0 acquired=0 poses=0 state=00000000\n")


class BatchTests(unittest.TestCase):
    def test_boundaries(self):
        # The first and last 4-tick groups are clipped by the observation window.
        text = "".join(tick(1000+i*50, i%4+1, 4, 60000 if i == 6 else 1000)
                       for i in range(12))
        text += tick(1250).replace("active=1", "active=0") + tick(1250).replace("actor_benchmark", "other")
        row = batches(text, 1100, 1550)
        self.assertEqual((row["ticks"], row["classified_ticks"], row["over_step_ticks"]), (9, 9, 1))
        self.assertEqual((row["due4_ticks"], row["due4_starts"], row["due4_batches"]), (9, 2, 1))
        self.assertEqual((row["complete_ticks"], row["complete_batches"]), (4, 1))
        self.assertEqual(row["peak"], dict(first=1200, last=1350, due=4, total_us=63000))
        self.assertNotIn("display", row)
        self.assertEqual(row["over_budget_batches"], 0)
        self.assertEqual(batches(tick(1000, total=51000), 1000, 1050)["over_budget_batches"], 1)

    def test_partial_and_old_inputs(self):
        text = tick(1000, 1, 2) + tick(1100, 2, 2) + tick(1150, 3, 2)
        text += tick(1200).replace(" n=1 due=1", "") + tick(1250, 1, 3) + tick(1300, 2, 2)
        row = batches(text, 1000, 1500)
        self.assertEqual((row["ticks"], row["classified_ticks"], row["complete_ticks"]), (6, 4, 0))
        self.assertNotIn("peak", row)

    def test_display_endpoints(self):
        text = frame(950, 1, 1) + frame(1000, 2, 600000) + frame(1000, 3, 10000)
        text += frame(1200, 4, 390000) + frame(1250, 5, 800000)
        row = batches(text, 1000, 1250)["display"]
        self.assertEqual((row["frames"], row["distinct_times"], row["peak_frame"]), (3, 2, 2))
        self.assertEqual((row["game_ms"], row["wall_us"], row["game_per_wall"]), (200, 400000, .5))
        for bad in (text.replace("frame=4", "frame=8"), text.replace("time=1200", "time=990")):
            row = batches(bad, 900, 1250)["display"]
            self.assertFalse(row["contiguous"])
            self.assertNotIn("game_per_wall", row)
        self.assertNotIn("game_per_wall", batches(frame(1000, 3, 1), 900, 1250)["display"])

    def test_trial_and_old_matrix(self):
        log = "[ActorBench] begin time=1050 seed=2003\n[ActorBench] pregame start=1 pause=0 catcher=0\n"
        log += sample(0) + "".join(tick(t) + frame(t, i, 50000)
                                   for i, t in enumerate(range(1100, 1550, 50)))
        log += sample(500) + "[ActorBench] actions " + " ".join(k+"=0" for k in bench.ACTIONS)
        log += "\n[ActorBench] witnesses " + " ".join(k+"=0" for k in bench.WITNESSES)
        log += "\n[ActorBench] end time=1550\n"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            args = SimpleNamespace(port=path/"port", seed=2003, duration=500, warmup=0, profile=0)
            with patch.object(bench, "command", return_value=[]), \
                    patch.object(bench, "install", side_effect=lambda p: (p/"maps").mkdir(parents=True)), \
                    patch.object(bench, "execute", return_value=log):
                rec = bench.trial(args, path/"test", "empty", 0, 0)
        self.assertEqual((rec["batches"]["ticks"], rec["engine_tick_ms"]["n"]), (9, 9))
        rec["status"] = "MEASURED"
        new = dict(schema="actor-matrix-v1", source="new", unchanged=True, settings=dict(profile=0),
                   platform="local", cpu="x86", archives={}, trials={"case": rec})
        old = copy.deepcopy(new)
        del old["trials"]["case"]["batches"]
        self.assertEqual(compare.compare(old, new, minimum=1)["verdict"], "WITHIN_GATE")
        rec["samples"][0]["state"] = "abcdef00"
        with self.assertRaises(ValueError):
            compare.compare(old, new)


class ProgressTests(unittest.TestCase):
    def test_split_overlap_and_restart(self):
        with tempfile.TemporaryDirectory() as temp:
            log = Path(temp)/"log"
            p = Progress()
            self.assertFalse(p.read(log, 0))
            self.assertEqual(p.snapshot(0), {})
            log.write_bytes((sample(0) + tick(1100).rstrip() + "\r").encode())
            p.read(log, 1)
            self.assertNotIn("tick", p.snapshot(1))
            with log.open("ab") as stream:
                stream.write(b"\n" + tick(1200).replace("active=1", "active=0").encode())
                stream.write((frame(1100, 2, 300) + tick(1150).rstrip()).encode())
            p.read(log, 2)
            p.read(log, 3)
            row = p.snapshot(4)
            self.assertEqual((row["tick"]["time"], row["tick"]["age_s"]), (1100, 2))
            self.assertEqual((row["sample"]["state"], row["sample"]["age_s"]), ("00000000", 3))
            self.assertEqual(row["frame"]["frame"], 2)
            log.write_bytes(b"[ActorBench] init seed=8 duration=1000\n")
            p.read(log, 5)
            self.assertEqual(set(p.snapshot(5)), {"init"})
            with log.open("ab") as stream:
                stream.write((tick(1150) + "[ActorBench] init seed=9 duration=1000\n").encode())
            p.read(log, 6)
            self.assertEqual(set(p.snapshot(6)), {"init"})
            self.assertEqual(p.snapshot(6)["init"]["seed"], 9)

    def test_bounded_input(self):
        with tempfile.TemporaryDirectory() as temp:
            log = Path(temp)/"log"
            p = Progress()
            log.write_bytes(b"a"*4096)
            p.read(log, 1)
            self.assertLess(len(p.pending), 1024)
            with log.open("ab") as stream:
                stream.write(tick(1100).encode())  # suffix of unrelated text
                stream.write(tick(1200).replace("step=50", "step=bad").encode())
                stream.write(tick(1250).replace("time=1250", "time=1250 time=9999").encode())
            p.read(log, 2)
            self.assertEqual(p.snapshot(2), {})

    def execute_fake(self, chunks, reason):
        # Each wait simulates one poll interval. No real process or sleep.
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder/"main").mkdir()
            console = folder/"main/console.log"
            clock = [0]

            class Child:
                returncode = None
                pid = 123

                def poll(self):
                    return self.returncode

                def terminate(self):
                    self.returncode = 1

                def wait(self, seconds):
                    if self.returncode is not None:
                        return self.returncode
                    clock[0] += 1
                    with console.open("ab") as log:
                        log.write(chunks[clock[0]-1].encode())
                    if reason is None:
                        self.returncode = 0
                        return 0
                    raise subprocess.TimeoutExpired([], seconds)

            args = SimpleNamespace(port=folder, visible=True, software=False, timeout=2.5)
            with patch.object(bench.subprocess, "Popen", return_value=Child()), \
                    patch.object(bench, "time", SimpleNamespace(monotonic=lambda: clock[0])):
                if reason:
                    with self.assertRaisesRegex(ValueError, reason):
                        bench.execute(args, folder, [])
                else:
                    bench.execute(args, folder, [])
            return json.loads((folder/"process.json").read_text("utf8"))

    def test_timeout_frame_only_and_final_drain(self):
        result = self.execute_fake([sample(0) + tick(1100), frame(1100, 2, 100), frame(1100, 3, 200)], "timeout")
        self.assertEqual(result["aborted"], "timeout")
        progress = result["progress"]
        self.assertEqual(progress["tick"]["age_s"], 2)
        self.assertEqual(progress["frame"]["age_s"], 0)
        self.assertEqual(progress["frame"]["frame"], 3)
        result = self.execute_fake([tick(1150) + "ERR", "OR: test stopped\n"], "ERROR: test stopped")
        self.assertEqual(result["progress"]["tick"]["time"], 1150)
        result = self.execute_fake(["[ActorBench] end time=1550\n"], None)
        self.assertEqual(result["progress"]["end"]["time"], 1550)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Synthetic ABP1 and console evidence, independent of game files and local builds."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import bench
from death_audit import audit, console_event
import report as rpt


def recording(*, offset=0, legacy=False, change=None, tie=False, unsealed=False,
              executor="run_task_results"):
    roots = ["Com_Frame", "SV_Tick", "SV_EarlyWork", executor]
    chain = [] if legacy else ["actor_drop_invoke", "session_map_drop_invoke",
                               "GscMapDropInvoke", "DropActorInvoke", "G_Cod1DroppedItemSpawn",
                               "DropActorFinalize", "G_Cod1ReadWeaponRegistration",
                               "WeaponRegistrationModel", "CAR_Current"]
    counters = {} if legacy else {"drop_vm_ack": (2, 2), "drop_session_ack": (2, 2),
                                  "drop_game_item": (2, 2), "drop_game_none": (0, 0),
                                  "registry_matched_definitions": (6, 48)}
    if change:
        change(chain, counters)
    scope = roots + chain
    sites = [["VM", k, "scope"] for k in scope] + [["GAME", k, "work"] for k in counters]
    info = json.dumps(dict(sites=sites, version=1, sealed_edges=True, memory=True, hot=True,
                           inputs={"private/path": "not for export"})).encode()
    stream = rpt.PREAMBLE.pack(0x31504241, 1, len(info), 3584, 1_000_000) + info
    samples, edges = [], []

    def row(index, own, total=None, record=True):
        total = own if total is None else total
        if record and index < len(sites):
            samples.extend((index, x, 1) for x in total)
        return rpt.ROW.pack(index, len(own), max(total), max(own), sum(total), sum(own), *([0] * 10))

    def event(kind, frame, when, rows, wall):
        return (rpt.HEADER.pack(kind, frame, when + offset, len(rows), 0, 0, 2, 0, wall, 90, 2) +
                b"".join(rows))

    # An early slice in the preceding frame and a different completed
    # tick in the selected frame must not change the selected slot costs.
    early = row(2, [6])
    stream += event(3, 10, 4100, [early], 6)
    stream += event(1, 10, 4050, [row(0, [24], [30]), early], 31)
    child = 2 * len(chain)
    run = [41 + child, 39 + child]
    sv = 39 if tie else 8
    wall = sv + sum(run)
    rows = [row(3, [41, 39], run)]
    edges += [(0, 2, 1, 6), (0, 1, 2, wall + 5), (1, 3, 2, sum(run))]
    for j in range(len(chain)):
        left = child - 2 * j
        edges.append((3 + j, 4 + j, 2, 2 * left))
        rows.append(row(4 + j, [2, 2], [left, left]))
    for i, (calls, units) in enumerate(counters.values(), len(scope)):
        if calls:
            rows.append(rpt.ROW.pack(i, calls, *([0] * 12), units, 0))
    n = len(sites)
    rows += [row(n + 203, [41] + [2] * len(chain)), row(n + 204, [39] + [2] * len(chain))]
    stream += event(2, 11, 4100, [row(1, [sv], [wall], False)] + rows, wall)
    stream += event(2, 11, 4150, [row(1, [5], record=False)], 5)
    frame_rows = [row(0, [10], [wall + 15]), row(1, [sv, 5], [wall, 5])]
    stream += event(1, 11, 4150, frame_rows + rows, wall + 16)
    if unsealed:
        edges.pop()
    stream += rpt.HEADER.pack(4, 0, 0, len(samples), 0, 0, 0, len(edges), 0, 0, 0)
    return (stream + b"".join(rpt.SAMPLE.pack(*x) for x in samples) +
            b"".join(rpt.EDGE.pack(*x) for x in edges) + b"ABP1END\n")


def console(offset=0):
    def tick(t):
        split = int(t == 4100)
        return (f"[GSC_TICK] map=actor_benchmark active=1 time={t + offset} step=50 "
                f"n={1 + (t == 4150)} due={1 + (t >= 4100)} split={split} total_us=200.000 "
                f"publish_us=2.000 idle_us=0.000 idle_n=0 segments={1 + split} "
                f"max_segment_us={200 - 7 * split}.000 partial_calls={split}")

    def sample(t, hurt, died):
        return (f"[ActorBench] sample ms={t} steps={1 + t // 50} actors=2 live={2 - died} wire=2 moving=0 "
                f"enemies=0 peak=2 born=2 moved=0 hurt={hurt} died={died} acquired=0 poses={t} state=abc01234")

    lines = ["GL_RENDERER: private/path", "[ActorBench] init seed=2003 duration=3150",
             f"[ActorBench] begin time={1050 + offset} seed=2003",
             "[ActorBench] pregame start=1 pause=0 catcher=0"]
    if offset:
        lines.append(f"[ActorBench] clock offset={offset}")
    lines += [sample(0, 0, 0), sample(3000, 2, 0), tick(4050),
              "[464 owned MAIN] tick=3050 owner=203 source=animscripts/death task=269 selection=4 receipt=13 status=3",
              "[464 owned MAIN] tick=3050 owner=204 source=animscripts/death task=276 selection=4 receipt=14 status=3",
              tick(4100), tick(4150), sample(3150, 4, 2),
              "[ActorBench] actions " + " ".join(f"{k}=0" for k in bench.ACTIONS),
              "[ActorBench] leader steps=63 inputs=0 moved=0 turns=0 state=abcd1234",
              "[ActorBench] witnesses contact=0 animation=0 playing=0 done=0 hit=1 lastspawn=0 waited=0",
              f"[ActorBench] end time={4200 + offset}"]
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


class DeathAudit(unittest.TestCase):
    def examine(self, trace=None, log=None, *, strict=True, **kwargs):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "actor_profile.bin").write_bytes(recording() if trace is None else trace)
            (folder / "console.log").write_bytes(console() if log is None else log)
            result = audit(folder, count=2, strict=strict, warmup=3000, **kwargs)
            self.assertNotIn(work, json.dumps(result))
            return result

    def test_stack_or_results(self):
        data = self.examine(recording(executor="run_task_stack"))
        self.assertEqual(data["executor_scope"], "run_task_stack")
        self.assertTrue(all(o["proven_site"] == "run_task_stack" for o in data["owners"]))
        with self.assertRaises(ValueError):
            self.examine(recording(executor="other_scope"))

    def test_console_event(self):
        def frame(t, n):
            return f"[GSC_FRAME] map=actor_benchmark time={t} frame={n} wall_us=600.000".encode()
        log = console().replace(b"partial_calls=0\r\n[464", b"partial_calls=0\r\n" +
                                frame(4050, 9) + b"\r\n[464")
        log = log.replace(b"\r\n[ActorBench] sample ms=3150",
                          b"\r\n" + frame(4150, 10) + b"\r\n[ActorBench] sample ms=3150")
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            p = folder / "console.log"
            p.write_bytes(log)
            data = console_event(folder, count=2, warmup=3000)
            self.assertEqual((data["frame"], data["frame_work"]["unmatched"]), (10, "split_tick"))
            self.assertEqual(data["ack_status"], "not_instrumented")
            self.assertIsNone(data["tick_thread"])
            flat = log.replace(b"split=1", b"split=0").replace(b"segments=2", b"segments=1")
            flat = flat.replace(b"partial_calls=1", b"partial_calls=0 thread_100ns=-1 thread_cycles=729")
            flat = flat.replace(b"193.000", b"200.000")
            p.write_bytes(flat)
            data = console_event(folder, count=2, warmup=3000)
            self.assertEqual(data["tick_thread"], dict(cpu_100ns=None, cycles=729))
            self.assertEqual([x["time_ms"] for x in data["frame_work"]["ticks"]], [4100, 4150])
            self.assertAlmostEqual(data["tick_ms"], .2)
            self.assertAlmostEqual(data["frame_work"]["completed_ms"], .4)
            self.assertAlmostEqual(data["frame_ms"], .6)
            for bad in (flat.replace(frame(4150, 10), b""), flat.replace(b"owner=203", b"owner=204"),
                        flat.replace(b"time=4150 step=", b"time=4149 step=")):
                p.write_bytes(bad)
                with self.assertRaises(ValueError):
                    console_event(folder, count=2, warmup=3000)
            p.write_bytes(flat)
            (folder/"actor_profile.bin").write_bytes(b"truncated")
            with self.assertRaises(ValueError):
                console_event(folder, count=2, warmup=3000)

    def test_selected_tick_and_distinct_clocks(self):
        data = self.examine(logical_tick=3050)
        self.assertEqual(data["trace_sha256"], hashlib.sha256(recording()).hexdigest())
        self.assertEqual(data["console_sha256"], hashlib.sha256(console()).hexdigest())
        self.assertNotIn("private/path", json.dumps(data))
        self.assertEqual([x["owner"] for x in data["owners"]], [203, 204])
        self.assertEqual((data["frame"], data["logical_tick"], data["host_tick"]), (11, 3050, 4100))
        self.assertEqual(data["tick_slices"], [[3, 10, 6], [2, 11, 124]])
        self.assertEqual([x["time"] for x in data["frame_parts"]], [4100, 4150])
        self.assertEqual((data["tick_ms"], data["frame_ms"]), (.130, .140))
        self.assertEqual((data["run_death_lower_ms"], data["run_death_lower_pct"]), (.080, 100))
        self.assertEqual(data["ack_status"], "balanced")
        self.assertEqual(data["metrics"]["registry_matched_definitions"]["units"], 48)
        self.assertEqual(data["metrics"]["drop_game_none"]["units"], 0)
        self.assertEqual(data["functions"]["G_Cod1ReadWeaponRegistration"]["calls"], 2)
        self.assertEqual(data["functions"]["WeaponRegistrationModel"]["self_ms"], .004)
        self.assertEqual(data["entire_recording_parents"]["CAR_Current"]["WeaponRegistrationModel"]["calls"], 2)
        self.assertEqual(data["entire_recording_parents"]["SV_Tick"]["Com_Frame"]["calls"], 2)
        self.assertEqual(data["functions"]["SV_Tick"]["calls"], 1)

    def test_offset_and_tie(self):
        data = self.examine(recording(offset=300, tie=True), console(300), when=4400, clock_offset=300)
        self.assertEqual(data["logical_tick"], 3050)
        self.assertEqual(data["run_death_lower_ms"], .041)
        self.assertEqual([x["proven_site"] for x in data["owners"]], ["run_task_results", None])
        with self.assertRaisesRegex(ValueError, "damage clock"):
            self.examine(recording(offset=300), console(300), when=4400)

    def test_legacy_and_ack_refusals(self):
        self.assertEqual(self.examine(recording(legacy=True), strict=False)["ack_status"], "not_instrumented")
        no_ack = recording(change=lambda _, d: d.update(drop_vm_ack=(0, 0), drop_session_ack=(0, 0),
                                                       drop_game_item=(0, 0)))
        with self.assertRaisesRegex(ValueError, "unacknowledged"):
            self.examine(no_ack, strict=False)
        with self.assertRaisesRegex(ValueError, "missing drop ack"):
            self.examine(recording(legacy=True))
        for change, why in (
                (lambda _, d: d.pop("drop_game_none"), "incomplete"),
                (lambda _, d: d.update(drop_session_ack=(1, 1)), "balance"),
                (lambda _, d: d.update(drop_vm_ack=(1, 2)), "work count"),
                (lambda _, d: d.update(drop_game_item=(1, 1), drop_game_none=(1, 1)), "retained"),
                (lambda chain, _: chain.remove("G_Cod1DroppedItemSpawn"), "dispatch count"),
                (lambda chain, _: chain.append("CAR_Current"), "ambiguous")):
            with self.subTest(why=why), self.assertRaisesRegex(ValueError, why):
                self.examine(recording(change=change))

    def test_profile_refusals(self):
        for trace, why in ((recording()[:-3], "truncated"), (recording() + b"x", "seal"),
                           (recording(unsealed=True), "edges"),
                           (recording(offset=150), "mature tick")):
            with self.subTest(why=why), self.assertRaisesRegex(ValueError, why):
                self.examine(trace)

    def test_console_refusals(self):
        log = console()
        for before, after, why in (
                (b"owner=203", b"owner=204", "duplicate owner"),
                (b"owner=203", b"owner=207", "missing owner"),
                (b"task=269", b"task=276", "duplicate task"),
                (b"receipt=13", b"receipt=14", "duplicate receipt"),
                (b"status=3", b"status=1", "unconfirmed"),
                (b"tick=3050", b"tick=3100", "different logical"),
                (b"animscripts/death", b"animscripts/run", "death dispatch"),
                (b"active=1 time=4100", b"active=0 time=4100", "tick source"),
                (b"time=4150", b"time=4100", "duplicate host"),
                (b"n=1 due=2", b"n=3 due=2", "tick source"),
                (b"n=1 due=2 split=1 total_us=200", b"n=1 due=2 split=1 total_us=100", "exceeds"),
                (b"inputs=0 moved=0", b"inputs=0 moved=1", "leader moved"),
                (b"hurt=4 died=2", b"hurt=4 died=1", "damage/death"),
                (b"GL_RENDERER:", b"[GSC R77] start failed", "failure")):
            self.assertIn(before, log)
            with self.subTest(why=why), self.assertRaisesRegex(ValueError, why):
                self.examine(log=log.replace(before, after, 1))
        with self.assertRaisesRegex(ValueError, "logical tick"):
            self.examine(logical_tick=3000)
        with self.assertRaisesRegex(ValueError, "tick source"):
            self.examine(where="pathfinder")


if __name__ == "__main__":
    unittest.main()

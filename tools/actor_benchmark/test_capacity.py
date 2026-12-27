"""Guard the full GAME actor pool and eventual spawn publication with synthetic samples."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import re
import unittest

import bench
import build


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def game(name):
    for base in (ROOT/"tools/source-revisions/campaign", ROOT):
        path = base/"src/game"/name
        if path.is_file():
            return path.read_text("utf8")
    raise FileNotFoundError(name)


def limit(name):
    match = re.search(r"\b" + name + r"\s*=\s*(\d+)\b", game("g_cod1_actor.h"))
    if not match:
        raise ValueError(f"unknown GAME limit {name}")
    return int(match[1])


def sample(ms, actors, live, wire, born, poses, **fields):
    row = dict.fromkeys(bench.FIELDS, 0)
    row.update(ms=ms, steps=1 + ms//50, actors=actors, live=live, wire=wire, peak=born,
               born=born, poses=poses, state="1234abcd")
    row.update(fields)
    return row


def inspect(case, count, rows, witnesses, actions):
    length = rows[-1]["ms"]
    first = bench.BEGIN

    def record(label, data):
        return "[ActorBench] " + label + " " + " ".join(f"{k}={v}" for k, v in data.items()) + "\n"

    log = record("begin", dict(time=first, seed=2003))
    log += "".join(record("sample", row) for row in rows)
    log += "".join(f"[GSC_TICK] map=actor_benchmark active=1 time={ms} step=50 total_us=2500\n"
                   for ms in range(first+50, first+length, 50))
    log += record("actions", {**dict.fromkeys(bench.ACTIONS, 0), **actions})
    log += record("witnesses", {**dict.fromkeys(bench.WITNESSES, 0), **witnesses})
    log += record("end", dict(time=first+length))
    return bench.inspect(log, case, count, 2003, length, 0)


class CapacityTests(unittest.TestCase):
    def test_pool_and_gate_limits(self):
        capacity = limit("COD1_ACTOR_CAPACITY")
        self.assertGreaterEqual(limit("COD1_SENTIENT_CAPACITY"), capacity+1)
        self.assertEqual((build.MAX_ACTORS, bench.MAX_ACTORS), (capacity, capacity))
        self.assertIn(capacity, build.COUNTS)
        self.assertRegex(game("g_main.c"), rf"atoi\(amount\)\s*>\s*(?:{capacity}|COD1_ACTOR_CAPACITY)\b")
        script = (HERE/"actor_benchmark.gsc").read_text("utf8")
        self.assertRegex(script, rf"\bn\s*>\s*{capacity}\s*\)\s*return;")
        self.assertRegex(script, r"for\s*\(\s*i\s*=\s*0;\s*i\s*<\s*n;\s*i\+\+\s*\)")

    def test_forward_all_counts(self):
        capacity = limit("COD1_ACTOR_CAPACITY")
        options = ["--port", "port", "--game", "data", "--out", "profile", "--source", "test", "--count"]
        counts = list(range(capacity+1))
        args = bench.options(options + [str(n) for n in counts])
        self.assertEqual(args.count, counts)
        args.game = Path("data")
        for n in args.count:
            for case in ("spawn", "combat", "cover"):
                command = bench.command(args, Path("trial"), case, n)
                self.assertEqual(command.count("ab_count"), 1)
                self.assertEqual(command[command.index("ab_count")+1], str(n))
                self.assertEqual(command[command.index("ab_case")+1], case)
        for bad in (-1, capacity+1):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                bench.options(options + [str(bad)])

    def test_delayed_publication(self):
        # A new row need not publish on its birth tick. The last observation
        # must include every living, linked actor with a current GAME packet.
        for n in (0, 1, 16, 20, limit("COD1_ACTOR_CAPACITY")):
            for lag in (1, 2):
                with self.subTest(count=n, lag=lag):
                    rows = []
                    end = max(10, n+1+lag)
                    poses = 0
                    for k in range(end+1):
                        born = max(0, min(n, k-1))
                        wire = max(0, min(n, k-1-lag))
                        poses += wire
                        if k % 20 == 0 or k == end:
                            rows.append(sample(k*50, born, born, wire, born, poses))
                    result = inspect("spawn", n, rows, dict(lastspawn=int(n>0)), {})
                    self.assertEqual(result["samples"][-1]["wire"], n)

    def test_registered_without_live_poses(self):
        n = limit("COD1_ACTOR_CAPACITY")
        prefix = [sample(0, 0, 0, 0, 0, 0), sample(1000, 16, 16, 16, 16, 16)]
        last = sample(3000, n, n, n, n, 2*n)
        inspect("spawn", n, prefix + [last], dict(lastspawn=1), {})
        for stale in (dict(peak=n-1), dict(born=n-1), dict(actors=n-1), dict(live=n-1),
                      dict(wire=n-1), dict(live=1, wire=1), dict(wire=n+1), dict(poses=n-1)):
            with self.subTest(stale=stale), self.assertRaises(ValueError):
                inspect("spawn", n, prefix + [{**last, **stale}], dict(lastspawn=1), {})
        with self.assertRaises(ValueError):
            inspect("spawn", n, prefix + [last], {}, {})

    def test_losses_keep_their_own_witnesses(self):
        n = 16
        rows = [sample(0, n, n, 0, n, 0), sample(1000, n, n, n, n, n, hurt=n),
                sample(3000, 0, 0, 0, n, n, moved=1, hurt=2*n, died=n, acquired=n)]
        for case, witness, actions, missing in (
                ("combat", dict(contact=1), dict(shots=1, fireevents=1), "fireevents"),
                ("cover", dict(contact=1), dict(cover_claim=2, cover_arrive=2,
                                              cover_hold=2, cover_switch=1), "cover_switch"),
                ("damage", dict(hit=1), {}, "hit")):
            with self.subTest(case=case):
                inspect(case, n, rows, witness, actions)
                if missing in actions:
                    actions[missing] = 0
                else:
                    witness[missing] = 0
                with self.assertRaises(ValueError):
                    inspect(case, n, rows, witness, actions)


if __name__ == "__main__":
    unittest.main()

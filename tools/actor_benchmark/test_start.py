"""Start rejection and one isolated retry. No game process or game data."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import bench


def first(epoch=900, seed=2003):
    return f"[ActorBench] begin time={epoch} seed={seed}\r\n"


class StartTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.port = self.root/"port"
        self.key = "follow-02-02"
        self.matrix = self.root/"first/matrix.json"
        self.folder = self.matrix.parent/self.key
        (self.folder/"main").mkdir(parents=True)
        self.log = self.folder/"main/console.log"
        self.process = self.folder/"process.json"
        self.launch = self.folder/"launch.json"
        self.flags = ["--port", str(self.port), "--game", str(self.root/"game"), "--source", "test",
                      "--out", str(self.root/"new")]
        self.command = self.flags + ["--retry-start", str(self.matrix), self.key]

    def poll(self, chunks, reason, fast=False):
        log = self.log
        periods = []
        class Child:
            pid = 123
            returncode = None

            def poll(self):
                return self.returncode

            def terminate(self):
                self.returncode = 1

            def wait(self, seconds):
                if self.returncode is not None:
                    return self.returncode
                with log.open("ab") as stream:
                    stream.write(chunks[len(periods)].encode())
                periods.append(seconds)
                if fast:
                    self.returncode = 0
                    return 0
                raise subprocess.TimeoutExpired([], seconds)

        args = SimpleNamespace(visible=True, software=False, port=self.port, timeout=100, seed=2003)
        with patch.object(bench.subprocess, "Popen", return_value=Child()), \
                self.assertRaisesRegex(ValueError, reason):
            bench.execute(args, self.folder, [])
        data = json.loads(self.process.read_bytes())
        self.assertRegex(data["aborted"], reason)
        self.assertEqual(len(periods), len(chunks))
        return data

    def test_split_begin(self):
        line = first()
        got = self.poll([line[:-1], line[-1:]], "begin time=900 seed=2003, expected time=1050 seed=2003")
        self.assertEqual(got["progress"]["begin"]["time"], 900)
        self.assertEqual(got["exit_code"], 1)

    def test_seed_on_fast_exit(self):
        got = self.poll([first(1050, 9)], "begin time=1050 seed=9, expected time=1050 seed=2003", True)
        self.assertEqual(got["exit_code"], 0)

    def test_duplicate(self):
        self.poll([first() + first(1050)], "restarted")

    def test_engine_error_wins(self):
        self.poll([first() + "ERROR: stopped\n"], "ERROR: stopped")

    def test_inspect(self):
        for start, failure in [(first(), "time=900"), (first(1050, 8), "seed=8"),
                               (first(1050), "unexpected end"), (first(1050)*2, "restarted")]:
            with self.assertRaisesRegex(ValueError, failure):
                bench.inspect(start+"[ActorBench] end time=1400\n", "follow", 2, 2003, 12000, 1000)

    def save(self, legacy=False, epoch=900, extra=()):
        args = bench.options(self.flags+["--duration", "11000", "--cap", "51", *extra])
        launch = dict(command=bench.command(args, self.folder, "follow", 2), maps={"map": "demo"})
        bench.store(self.launch, launch)
        reason = bench.start_error(epoch, 2003, 2003, args.clock_offset)
        detail = dict(begin=dict(time=epoch, seed=2003))
        if legacy:
            detail["end"] = dict(time=epoch+12000)
        bench.store(self.process, dict(progress=detail, exit_code=0 if legacy else 1,
                                       aborted=None if legacy else reason))
        self.log.write_bytes(first(epoch).encode())
        config = {k:getattr(args,k) for k in ("duration","cap","warmup","software","resolution","profile","seed")}
        row = dict(status="INVALID", reason="unexpected clock or seed" if legacy else reason,
                   case="follow", count=2, repeat=2)
        old = dict(schema="actor-matrix-v1", source="test", unchanged=True, files={}, archives={},
                   platform=bench.platform.platform(), cpu=bench.platform.processor(),
                   settings=config, trials={self.key:row})
        bench.store(self.matrix, old)
        return old

    def test_retry_legacy(self):
        self.save(legacy=True)
        before = self.matrix.read_bytes()
        args = bench.options(self.command)
        self.assertEqual(args.commands, "legacy")
        self.assertEqual((args.case,args.count,args.repeat,args.duration,args.cap),
                         (["follow"],[2],1,11000,51))
        with patch.object(bench, "identify", return_value={}), patch.object(bench, "assets", return_value={}), \
                patch.object(bench, "trial", return_value={}) as trial, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bench.run(args), 0)
            trial.assert_called_once_with(args, args.out/(self.key+"-retry-01"), "follow", 2, 2)
            with self.assertRaises(FileExistsError):
                bench.run(args)
            self.assertEqual(trial.call_count, 1)
        new = json.loads((args.out/"matrix.json").read_bytes())
        self.assertEqual(list(new["trials"]), [self.key+"-retry-01"])
        self.assertEqual(new["retry"]["attempt"], next(iter(new["trials"])))
        self.assertEqual((args.out/new["retry"]["matrix"]).resolve(), self.matrix)
        self.assertEqual(new["retry"]["matrix_sha256"], bench.digest(self.matrix))
        self.assertEqual(self.matrix.read_bytes(), before)

    def test_retry_commands(self):
        old = self.save()
        old["settings"]["commands"] = "fixed"
        bench.store(self.matrix, old)
        args = bench.options(self.command)
        self.assertEqual(args.commands, "fixed")
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                bench.options(self.command + ["--commands", "legacy"])
            old["settings"]["commands"] = "unrecognised"
            bench.store(self.matrix, old)
            with self.assertRaises(SystemExit):
                bench.options(self.command)

    def test_retry_pcm(self):
        original = self.save(extra=["--pcm"])
        original["settings"]["pcm"] = True
        cfg = self.folder/"main/ab_vm.cfg"
        cfg.write_bytes(bench.vm_config(None, True))
        launch = json.loads(self.launch.read_bytes())
        launch["vm_config"] = bench.digest(cfg)
        bench.store(self.launch, launch)
        bench.store(self.matrix, original)
        args = bench.options(self.command)
        self.assertIs(args.pcm, True)
        self.assertIsNone(args.vm)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                bench.options(self.command+["--pcm"])
            for bad in (False, None, "1", 1):
                original["settings"]["pcm"] = bad
                bench.store(self.matrix, original)
                with self.subTest(bad=bad), self.assertRaises(SystemExit):
                    bench.options(self.command)
            original["settings"]["pcm"] = True
            bench.store(self.matrix, original)
            cfg.write_bytes(b"set ab_exit 0\n")
            with self.assertRaises(SystemExit):
                bench.options(self.command)

    def test_saved_clock(self):
        self.assertTrue(bench.clock_valid(0) and bench.clock_valid(3600000))
        settings = ["--commands", "stationary", "--clock-offset", "117300"]
        old = self.save(epoch=118300, extra=settings)
        old["settings"].update(commands="stationary", clock_offset=117300)
        bench.store(self.matrix, old)
        args = bench.options(self.command)
        self.assertEqual((args.commands, args.clock_offset), ("stationary", 117300))
        progress = SimpleNamespace(begin_count=1, first_begin=dict(time=118350, seed=2003))
        self.assertIsNone(bench.poll_error(progress, args))
        progress.first_begin["time"] -= 50
        self.assertIn("expected time=118350", bench.poll_error(progress, args))
        with contextlib.redirect_stderr(io.StringIO()):
            for bad in (-50, 25, 3600050, "50", True, None, 50.0):
                old["settings"]["clock_offset"] = bad
                bench.store(self.matrix, old)
                with self.subTest(bad=bad), self.assertRaises(SystemExit):
                    bench.options(self.command)
            for bad in ("25", "-50", "3600050", "50.0"):
                with self.assertRaises(SystemExit):
                    bench.options(self.flags + ["--clock-offset", bad])

    def test_closed_failures(self):
        with contextlib.redirect_stderr(io.StringIO()):
            for case in ("measured", "timeout", "duplicate", "changed", "error", "incomplete", "retry", "end"):
                old = self.save(legacy=case=="end", epoch=1050 if case=="end" else 900)
                row = old["trials"][self.key]
                if case=="measured":
                    row.update(status="MEASURED",frame_ms={"p99":1e6})
                if case=="timeout": row["reason"]="timeout"
                if case=="duplicate": self.log.write_bytes(first().encode()*2)
                if case=="changed": old["source"]="different"
                if case=="error": self.log.write_bytes(first().encode()+b"ERROR: world stopped\n")
                if case=="incomplete": old["unchanged"]=False
                if case=="retry": old["retry"]={}
                bench.store(self.matrix, old)
                with self.subTest(case=case), self.assertRaises(SystemExit):
                    bench.options(self.command)
            self.save()
            for flags in (["--count","1"],["--repeat","2"],["--seed","4"],["--case","move"]):
                with self.assertRaises(SystemExit):
                    bench.options(self.command+flags)

    def test_input_mismatch(self):
        self.save()
        args = bench.options(self.command)
        with patch.object(bench, "identify", return_value={"a":"different"}), \
                patch.object(bench, "assets", return_value={}), patch.object(bench, "execute") as run:
            with self.assertRaisesRegex(ValueError, "original build"):
                bench.run(args)
            with patch.object(bench,"install",side_effect=lambda p:(p/"maps").mkdir(parents=True)), \
                    self.assertRaisesRegex(ValueError,"content changed"):
                bench.trial(args,self.root/"changed","follow",2,2)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()

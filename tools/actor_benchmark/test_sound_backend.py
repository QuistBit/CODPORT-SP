"""Backend evidence and opt-in Actor runs. No audio device or game process."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bench
from sound_backend import evidence, relation


INIT = ["------- sound initialization -------"]
INFO = ["------------------------------------", "----- Sound Info -----", "sound system is muted",
        "    1 stereo", "32768 samples", "   16 samplebits", "    1 submission_chunk",
        "22050 speed", "0x0 dma buffer", "No background file.", "----------------------"]
DS = INIT + ["Initializing DirectSound"]
DEVICE = DS + INFO
FAIL = DS + ["DirectSound init: Initialize=0x88780078", "DirectSound init: SetCooperativeLevel=0x887800aa"]
PCM = INIT + ["[E0331 PCM] software output active rate=22050 channels=2 bits=16 frames=16384"] + INFO
ONE = "[E0331 PCM] played=110600 committed=111111 nonzero=78411 digest=a4"
TWO = "[E0331 PCM] played=220890 committed=221234 nonzero=88123 digest=f45"


class Audio(unittest.TestCase):
    def test_device_and_sink_are_different(self):
        ds, failed, pcm, quiet = map(evidence, [DEVICE, FAIL, PCM + [ONE, TWO], PCM])
        self.assertEqual(ds["state"], "DIRECTSOUND_READY")
        self.assertEqual(failed, dict(state="DIRECTSOUND_FAILED", errors={
            "Initialize": "0x88780078", "SetCooperativeLevel": "0x887800aa"}))
        self.assertEqual(evidence(FAIL[:-1]+INFO)["state"], "DIRECTSOUND_READY")
        self.assertEqual((pcm["state"], pcm["pulses"]), ("PCM_MIXING", 2))
        self.assertNotIn("digest", str(pcm))
        self.assertEqual(quiet["state"], "PCM_READY")
        self.assertEqual(relation(ds, pcm), "DIFFERENT_BACKENDS")
        self.assertEqual(relation(ds, ds), "SAME_SETUP")
        self.assertEqual(relation(failed, pcm), "DIFFERENT_STARTUP")
        self.assertEqual(relation(failed, failed), "UNAVAILABLE")
        self.assertEqual(relation(pcm, dict(pcm, pulses=50)), "SAME_SETUP")
        self.assertEqual(relation(quiet, pcm), "UNCONFIRMED_MIX")
        self.assertEqual(relation(ds, evidence([s.replace("22050", "44100") for s in DEVICE])),
                         "DIFFERENT_FORMAT")
        self.assertEqual(relation(evidence([]), ds), "UNCONFIRMED")
        for pulses in ([ONE], [ONE, TWO.replace("88123", "78411")],
                       [ONE.replace("78411", "0"), TWO.replace("88123", "0")]):
            self.assertEqual(evidence(PCM+pulses)["state"], "PCM_READY")

    def test_unproven_start_and_invalid_pulses(self):
        for rows in ([], INFO, FAIL[:-1], FAIL+INFO, DEVICE+DEVICE, DEVICE+PCM, PCM[:-1],
                     PCM+[ONE, ONE], PCM+[ONE, TWO.replace("88123", "100")], PCM+[ONE+" truncated"],
                     PCM+[ONE.replace("111111", "10")], PCM+[ONE.replace("111111", "130000")],
                     PCM+[ONE.replace("78411", "111111")], PCM+[ONE.replace("110600", "110249")],
                     PCM+["[E0331 PCM] private data"], DS+["DirectSound init: Private=0xffffffff"],
                     [s.replace("rate=22050", "rate=44100") for s in PCM]):
            with self.subTest(rows=rows):
                self.assertEqual(evidence(rows), dict(state="UNKNOWN"))

    def test_stable_environment(self):
        def label(rows):
            return bench.environment("\r\n".join(rows))["audio"]
        self.assertEqual(label(DEVICE), "device")
        self.assertIn("DIRECTSOUND_FAILED", label(FAIL))
        self.assertNotIn("private", label(DS+["private file path"]))
        self.assertEqual(label(PCM), label(PCM+[ONE, TWO]))
        self.assertNotEqual(label(PCM), label(DEVICE))
        self.assertNotEqual(label(PCM), label([s.replace("22050", "44100") for s in PCM]))

    def test_no_extra_startup_line_and_config_pin(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder/"main").mkdir()
            cfg = folder/"main/ab_vm.cfg"
            args = bench.options(["--port", "bin", "--game", "data", "--source", "test", "--out", name,
                                  "--software", "--profile", "3", "--commands", "stationary",
                                  "--clock-offset", "117300"])
            args.port, args.game = Path("bin"), Path("data")
            self.assertFalse(args.pcm)
            for mode in (None, "results", "stack"):
                args.vm = mode
                args.pcm = False
                before = bench.command(args, folder, "follow", 16)
                self.assertNotIn("s_e0331Pcm", before)
                args.pcm = True
                after = bench.command(args, folder, "follow", 16)
                self.assertEqual(before.count("+set")+before.count("+exec"),
                                 after.count("+set")+after.count("+exec"))
                self.assertEqual(after.count("+exec"), 1)
                self.assertNotIn("ab_exit", after)
                i = after.index("s_e0331Pcm")
                self.assertEqual(after[i-1:i+2], ["+set", "s_e0331Pcm", "1"])
                self.assertLess(i, after.index("+exec"))
                cfg.write_bytes(bench.vm_config(mode, True))
                code = bench.vm_config(mode) if mode else b"set g_skill 1\n"
                self.assertEqual(cfg.read_bytes(), code+b"set ab_exit 1\n")
                launch = {"vm_config": bench.digest(cfg)}
                bench.verify_vm_config(folder, mode, launch, True)
                cfg.write_bytes(b"set ab_exit 0\n")
                with self.assertRaises(ValueError):
                    bench.verify_vm_config(folder, mode, launch, True)

    def test_matrix_requires_the_requested_backend(self):
        def row(label, keys, **fields):
            values = dict.fromkeys(keys, 0)
            values.update(fields)
            return "[ActorBench] " + label + " " + " ".join(f"{k}={v}" for k, v in values.items())

        log = ["[ActorBench] pregame start=1 pause=0 catcher=0", "[ActorBench] begin time=1050 seed=2003",
               row("sample", bench.FIELDS, steps=1, state="00000000")]
        for t in range(1100, 1550, 50):
            log.append(f"[GSC_TICK] map=actor_benchmark active=1 time={t} step=50 total_us=2500")
            log.append(f"[GSC_FRAME] map=actor_benchmark time={t} frame={t//50} wall_us=9000")
        log += [row("sample", bench.FIELDS, ms=500, steps=11, state="00000000"),
                row("actions", bench.ACTIONS), row("witnesses", bench.WITNESSES), "[ActorBench] end time=1550"]
        with tempfile.TemporaryDirectory() as name, patch.object(bench, "identify", return_value={}), \
                patch.object(bench, "assets", return_value={}), contextlib.redirect_stdout(io.StringIO()), \
                patch.object(bench, "install", side_effect=lambda p: (p/"maps").mkdir(parents=True)):
            for idx, audio in enumerate((PCM, PCM+[ONE, TWO], DEVICE, FAIL, [])):
                args = bench.options(["--port", "bin", "--game", "data", "--source", "test",
                                      "--out", str(Path(name)/str(idx)), "--case", "empty",
                                      "--pcm", "--duration", "500", "--warmup", "0", "--commands", "legacy"])
                with patch.object(bench, "execute", return_value="\n".join(audio+log)+"\n"):
                    code = bench.run(args)
                data = json.loads((args.out/"matrix.json").read_bytes())
                trial = data["trials"]["empty-00-00"]
                self.assertIs(data["settings"]["pcm"], True)
                if idx < 2:
                    self.assertEqual((code, trial["status"]), (0, "MEASURED"))
                    self.assertEqual(trial["audio_evidence"], evidence(audio))
                else:
                    self.assertEqual((code, trial["status"]), (1, "INVALID"))
                    self.assertIn("PCM startup", trial["reason"])

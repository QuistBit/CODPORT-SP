"""The order check is stronger than matching one hash per channel."""
from pathlib import Path
import tempfile
import unittest

from campaign_events import compare
from campaign_input import ROW


def tick(ms, cost="1.000"):
    return (f"[GSC_TICK] map=pathfinder active=1 time={ms} step=50 n=1 due=1 split=0 "
            f"total_us={cost} publish_us=0.000 idle_us=0.000 idle_n=1 segments=1 "
            f"max_segment_us={cost} partial_calls=0")


def log(mode):
    rows = [
        "[ActorReplay] seed=2003",
        f"[AB route] game mode={mode} map=pathfinder seed=2003 step=25",
        f"[AB route] client mode={mode} map=pathfinder seed=2003 step=25",
        "[GSC R77] started at game time 50ms",
        tick(50), "[map face] 18", "[vehicle path] 3", "SWAP PARACHUTES",
        tick(100, "6.400" if mode == 2 else "1.200"),
        "----- Server Shutdown -----",
    ]
    if mode == 1:
        rows.insert(4, "[E0330 ROUTE] command")
    return ("\n".join(rows) + "\n").encode("ascii")


class CampaignEvents(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = (Path(tmp.name) / n for n in ("a", "b"))
        for mode, directory in enumerate((self.a, self.b), start=1):
            directory.mkdir()
            for side, clocks in (("client", (50, 100)), ("server", (50, 100, 100))):
                data = b"".join(ROW.pack(0x31524241, seq, ms, 2003, ms,
                                        bytes(36), bytes(12), b"pathfinder")
                                for seq, ms in enumerate(clocks, start=1))
                (directory / f"ab-{side}.bin").write_bytes(data)
                if side == "client" and mode == 2:
                    (directory / "ab-input.bin").write_bytes(data)
            (directory / "console.log").write_bytes(log(mode))

    def result(self):
        return compare(self.a, self.b, self.a / "console.log", self.b / "console.log", 100)

    def test_match(self):
        result = self.result()
        self.assertEqual(result["status"], "MATCHED_EVENTS")
        self.assertEqual(result["counts"]["GSC_TICK"], 2)
        self.assertEqual(result["counts"]["SWAP PARACHUTES"], 1)
        self.assertEqual(result["before"]["mode"], 1)
        self.assertEqual(result["after"]["mode"], 2)
        self.assertEqual(len(result["timeline_sha256"]), 64)

    def channels(self, require_god=False):
        return compare(self.a, self.b, self.a / "console.log", self.b / "console.log",
                       100, channels=True, require_god=require_god)

    def test_channels_preserve_timeline_and_exclude_timings(self):
        (self.b / "console.log").write_bytes(b"private account\n" + log(2).replace(
            b"partial_calls=0", b"partial_calls=0 thread_100ns=50 thread_cycles=1000"))
        details = self.channels()
        self.assertEqual(details["differences"], [])
        self.assertEqual(details["status"], "MATCHED_EVENTS")
        self.assertEqual(details["after"]["swap_next_tick_ms"], [100])
        group = details["channels"]
        self.assertEqual(group["ordered"]["before"]["sha256"], self.result()["timeline_sha256"])
        self.assertEqual(group["GSC_TICK"]["before"]["count"], 2)
        self.assertEqual(group["sound completion"]["status"], "NO_OBSERVATIONS")
        self.assertNotIn("private account", str(details))
        self.assertNotIn(str(self.a), str(details))

    def test_sound_setup_is_independent_of_event_order(self):
        from test_sound_backend import DEVICE, PCM, ONE, TWO, FAIL

        (self.a / "console.log").write_bytes(("\n".join(DEVICE)+"\n").encode() + log(1))
        (self.b / "console.log").write_bytes(("\n".join(PCM+[ONE, TWO])+"\n").encode() + log(2))
        d = self.channels()
        self.assertEqual(d["audio_relation"], "DIFFERENT_BACKENDS")
        self.assertEqual(d["after"]["audio"]["state"], "PCM_MIXING")
        self.assertEqual(d["status"], "MATCHED_EVENTS")
        self.assertNotIn("audio", self.result()["after"])
        (self.b / "console.log").write_bytes(("\n".join(FAIL)+"\n").encode() +
                                             log(2).replace(b"face] 18", b"face] 19"))
        d = self.channels()
        self.assertEqual(d["audio_relation"], "DIFFERENT_STARTUP")
        self.assertEqual(d["status"], "DIVERGED")
        self.assertEqual(d["channels"]["ordered"]["first_row"], 3)

    def test_channels_detect_only_changed_order(self):
        (self.b / "console.log").write_bytes(log(2).replace(b"[map face] 18\n[vehicle path] 3",
                                                           b"[vehicle path] 3\n[map face] 18"))
        details = self.channels()
        self.assertEqual(details["differences"], ["ordered"])
        order = details["channels"]["ordered"]
        self.assertEqual((order["before_channel"], order["after_channel"]), ("map face", "vehicle path"))
        self.assertEqual(order["first_row"], 3)
        self.assertEqual((order["before_line"], order["after_line"]), (7, 6))

    def test_channels_distinguish_omission_change_and_unmatched_tail(self):
        other = log(2).replace(b"face] 18", b"face] private-event").replace(b"[vehicle path] 3\n", b"")
        (self.b / "console.log").write_bytes(other.replace(b"----- Server", b"[voice start] 1\n----- Server"))
        details = self.channels()
        self.assertEqual(details["status"], "DIVERGED")
        self.assertEqual(set(details["differences"]), {"map face", "vehicle path", "voice start", "ordered"})
        self.assertIsNone(details["channels"]["vehicle path"]["after_line"])
        self.assertIsNone(details["channels"]["voice start"]["before_line"])
        self.assertNotIn("private-event", str(details))

    def test_channel_preconditions(self):
        with self.assertRaisesRegex(ValueError, "one run"):
            compare(self.a, self.a, self.a / "console.log", self.a / "console.log", 100, channels=True)
        for old, new in ((b"n=1 due=1", b"n=2 due=1"), (b"split=0", b"split=1"),
                         (b"publish_us=0.000", b"publish_us=134.000"), (b"segments=1", b"segments=0"),
                         (b"----- Server", b"SWAP PARACHUTES\n----- Server")):
            with self.subTest(changed=old), self.assertRaises(ValueError):
                (self.b / "console.log").write_bytes(log(2).replace(old, new))
                self.channels()

    def test_god_is_optional_and_confirmed_on_both_sides_when_requested(self):
        self.assertEqual(self.channels()["before"]["god_on"], 0)
        for i, d in enumerate((self.a, self.b), 1):
            (d / "console.log").write_bytes(b"godmode ON\n" + log(i))
        self.assertEqual(self.channels(True)["before"]["god_on"], 1)
        (self.b / "console.log").write_bytes(log(2))
        with self.assertRaisesRegex(ValueError, "toggle counts"):
            self.channels()
        for marker in (b"", b"godmode OFF\n", b"godmode ON\ngodmode OFF\n", b"godmode ON\ngodmode ON\n"):
            with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "god activation"):
                (self.b / "console.log").write_bytes(marker + log(2))
                self.channels(True)

    def test_interleaving_and_state(self):
        for old, new in ((b"[map face] 18\n[vehicle path] 3", b"[vehicle path] 3\n[map face] 18"),
                         (b"face] 18", b"face] 19"), (b"idle_n=1", b"idle_n=2"),
                         (b"SWAP PARACHUTES\n", b""), (b"partial_calls=0", b"partial_calls=1")):
            with self.subTest(changed=old), self.assertRaisesRegex(ValueError, "event .* mismatch"):
                (self.b / "console.log").write_bytes(log(2).replace(old, new))
                self.result()

    def test_identical_truncation_or_error(self):
        for old, new in ((b"seed=2003", b"seed=29"), (b"pathfinder", b"dawnville"),
                         (b"client mode", b"game mode"), (b"step=25", b"step=50"),
                         (b"time=50 step", b"time=0 step"), (b"time=100", b"time=150"),
                         (b"active=1", b"active=0"), (b"step=50", b"step=40"),
                         (b"----- Server Shutdown -----\n", b""),
                         (b"----- Server Shutdown -----\n", b"----- Server Shutdown -----"),
                         (b"started at game time", b"failed at"),
                         (b"SWAP PARACHUTES", b"[R227] sound completion failed: refused"),
                         (b"SWAP PARACHUTES", b"[GSC_TICK_ABORT] map=pathfinder")):
            with self.subTest(changed=old), self.assertRaises(ValueError):
                for i, d in enumerate((self.a, self.b), 1):
                    (d / "console.log").write_bytes(log(i).replace(old, new))
                self.result()

    def test_different_replay_input(self):
        (self.b / "ab-input.bin").write_bytes(bytes(264))
        with self.assertRaisesRegex(ValueError, "replay input mismatch"):
            self.result()

    def test_missing_accepted_command(self):
        server = self.b / "ab-server.bin"
        server.write_bytes(server.read_bytes()[:-ROW.size])
        with self.assertRaisesRegex(ValueError, "server mismatch"):
            self.result()


if __name__ == "__main__":
    unittest.main()

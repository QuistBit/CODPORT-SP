"""Diagnostic traces must not equate admission, wakeup and actual playback."""
import unittest
from voice_audit import audit, expect
from test_sound_backend import DEVICE, PCM, ONE, TWO, INFO, FAIL


BURST = [
    "[ActorBench] begin time=1050 seed=2003",
    "[voice start] owner=203 tick=2600 seq=5 alias=a channel=0",
    "[voice start] owner=204 tick=2600 seq=6 alias=b channel=3",
]
BASE = DEVICE + BURST
OK = [
    "[R227 ENGINE] owner=203 gen=2 seq=5 ch=0 reason=play slot=1 duration=225",
    "[R227 ENGINE] owner=204 gen=1 seq=6 ch=3 reason=play slot=2 duration=318",
]
DONE = [
    "[sound completion] owner=203 tick=2900 seq=5 event=animscript facesound woken=1",
    "[sound completion] owner=204 tick=3000 seq=6 event=animscript facesound woken=1",
]
DENIED = [
    OK[0],
    "[R227 ENGINE] owner=204 gen=1 seq=6 ch=3 reason=capacity slot=0 duration=-1 slots=1 voices=1 ambient=0 loops=0 legacy=0 free=0",
    "[R227 CGAME] owner=204 gen=1 seq=6 ch=3 reason=stream-play value=-1 time=2560",
    "[R227 GAME] cancelled owner=204 gen=1 seq=6 waiting=1 notify=1 tick=2850",
    "[R227] sound completion failed: voice client failed/cancelled",
]
END = ["[ActorBench] end time=6550"]


def check(lines, mode="notified", engine=False):
    data = ("\r\n".join(lines) + "\r\n").encode("ascii")
    result = audit(data, 2600, 2)
    expect(result, mode, engine)
    return result


class VoiceTests(unittest.TestCase):
    def test_mixer_and_device_are_distinct(self):
        self.assertTrue(check(BASE + DONE + END)["device"])
        quiet = check(PCM + BURST + DONE + END)
        self.assertFalse(quiet["device"])
        self.assertEqual(quiet["audio_evidence"]["state"], "PCM_READY")
        live = check(PCM + BURST + OK + [ONE, TWO] + DONE + END, engine=True)
        self.assertFalse(live["device"])
        self.assertEqual(live["audio_evidence"]["state"], "PCM_MIXING")
        for rows in (FAIL, INFO, DEVICE + PCM, PCM + [TWO, ONE]):
            with self.assertRaises(ValueError):
                check(rows + BURST + OK + DONE + END)

    def test_deadlines(self):
        self.assertEqual(check(BASE + OK + DONE + END, engine=True)["woken"], 2)
        self.assertEqual(check(BASE + DONE + END)["play_receipts"], 0)
        for group in (BASE + END, BASE + OK + END, BASE + DONE, BASE[1:] + DONE + END,
                      BASE + OK + DONE * 2 + END, BASE + DENIED + DONE + END):
            with self.assertRaises(ValueError):
                check(group)
        with self.assertRaises(ValueError):
            check(BASE + DONE + END, engine=True)

    def test_capacity(self):
        self.assertEqual(check(BASE + DENIED + END, "capacity")["capacity_refusals"], 1)
        for i in range(len(DENIED)):
            with self.assertRaises(ValueError):
                check(BASE + DENIED[:i] + DENIED[i+1:] + END, "capacity")
        for i, old, new in ((1, "free=0", "free=1"), (1, "voices=1", "voices=0"),
                            (1, "gen=1", "gen=3"), (2, "ch=3", "ch=0"),
                            (2, "value=-1", "value=0"), (3, "seq=6", "seq=7"),
                            (3, "waiting=1", "waiting=0"), (3, "owner=204", "owner=209")):
            damaged = DENIED.copy()
            damaged[i] = damaged[i].replace(old, new)
            with self.assertRaises(ValueError):
                check(BASE + damaged + END, "capacity")
        auto = [s.replace("ch=3", "ch=0").replace("channel=3", "channel=0")
                for s in BASE + DENIED + END]
        auto[-3] = "[stream auto] cancelled owner=204 generation=1 seq=6 waiting=1"
        self.assertEqual(check(auto, "capacity")["play_receipts"], 1)
        with self.assertRaises(ValueError):
            check(BASE + DENIED[::-1] + END, "capacity")

    def test_unrelated(self):
        later = ["[voice start] owner=203 tick=4100 seq=17 alias=c channel=3",
                 "[sound completion] owner=203 tick=4500 seq=17 event=animscript facesound woken=0"]
        self.assertEqual(check(BASE + DONE + later + END)["notifications"], 2)
        with self.assertRaises(ValueError):
            check(BASE + [DONE[0]] + later + END)


if __name__ == "__main__":
    unittest.main()

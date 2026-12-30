"""Sanity checks for ACTOR_FRAME logs, including interrupted device runs."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import actor_frames as monitor


HEADER = (b"[CODPORT] WolfSP engine E0741 Experimental\n"
          b"GL_RENDERER: zink (Adreno 840)\nMODE: 1590 x 720\n")
A = (b"[ACTOR_FRAME] v=1 map=pathfinder epoch=2 frame=2048 t=1000,1200 delta=250,200 "
     b"residual=7,7 config=60,0,1,2,0 us=248500,231500,15750,250,230000,1500,0,0 "
     b"input=1000,0,0 log=0,0,0,0,0 swap=2,750,500,1,15500,15500,0,0 bad=0 "
     b"due=4,57500,57500,57500,57500\n")
B = (b"[ACTOR_FRAME] v=1 map=pathfinder epoch=2 frame=2049 t=1200,1200 delta=25,25 "
     b"residual=7,32 config=60,0,1,2,1 us=1617,0,0,50,0,0,350,17 "
     b"input=0,0,0 log=1,1200,1100,0,0 swap=0,0,0,0,0,0,0,0 bad=0 due=0\n")


class ActorFrames(unittest.TestCase):
    def runlog(self, data, **kw):
        return monitor.report(HEADER + data, "droiddeck-fex", **kw)

    def test_multiple_steps(self):
        result = self.runlog(A+B)
        self.assertEqual(result["status"], "RECORDED")
        row, = result["runs"]
        self.assertEqual((row["renderer"], row["build"], row["resolution"]), ("zink","E0741",[1590,720]))
        self.assertEqual((row["frames"], row["due_steps"], row["longest_four_or_more"]), (2,4,1))
        self.assertEqual(row["steps_per_frame"], {0:1,4:1})
        self.assertEqual(row["over_50ms_steps"], 4)
        self.assertEqual(row["swaps"]["return_hz"], 64.516)
        self.assertEqual(row["swaps"]["max_call_ms"], .5)
        self.assertEqual(row["nested_ms_per_frame"]["flush"]["maximum"], 1.1)
        self.assertEqual(row["main_phases_ms"]["server"]["maximum"], 231.5)
        self.assertEqual(row["wall_ms"]["maximum"], 248.5)
        self.assertAlmostEqual(sum(s["mean"] for s in row["main_phases_ms"].values()),
                               row["wall_ms"]["mean"])

    def test_catchup_uses_consecutive_frames(self):
        c = A.replace(b"2048", b"2050").replace(b"1000,1200", b"1200,1400")
        d = A.replace(b"2048", b"2051").replace(b"1000,1200", b"1400,1600")
        data = A+B+c+d
        row, = self.runlog(data)["runs"]
        self.assertEqual(row["longest_four_or_more"], 2)
        profile = row["catchup_profile"]
        self.assertEqual([profile[k]["frames"] for k in ("before","entering","continuing")], [1,1,1])
        self.assertEqual(profile["slow_200ms"]["frames"], 3)
        self.assertEqual(profile["by_steps"]["4"]["steps"], 12)
        self.assertIsNone(profile["before"]["step_mean_ms"])
        self.assertEqual(profile["before"]["nested_log_ms"]["flush"], 1.1)
        self.assertEqual(profile["before"]["nested_log_ms"]["write"], 1.2)
        self.assertEqual(profile["entering"]["step_mean_ms"], 57.5)
        self.assertAlmostEqual(sum(profile["before"]["exclusive_ms"].values()), 1.617)
        self.assertAlmostEqual(sum(profile["entering"]["exclusive_ms"].values()), 248.5)
        self.assertAlmostEqual(sum(profile["continuing"]["wall_percent"].values()), 100, places=3)
        # Filtering must not pair an entry with an absent preceding frame.
        filtered, = self.runlog(data, start=1400)["runs"]
        self.assertIsNone(filtered["catchup_profile"]["entering"])
        self.assertEqual(filtered["catchup_profile"]["continuing"]["frames"], 1)

    def test_discontinuous_time_breaks_streaks(self):
        c = A.replace(b"2048", b"2049").replace(b"1000,1200", b"1250,1450")
        for d in (c, c.replace(b"2049", b"2051").replace(b"1250,1450", b"1200,1400")):
            r = self.runlog(A+d)
            self.assertEqual(r["status"], "PARTIAL")
            row, = r["runs"]
            self.assertEqual((row["longest_four_or_more"], row["longest_catchup"]), (1,1))
            self.assertIsNone(row["catchup_profile"]["continuing"])

    def test_no_work_zero_wall(self):
        r = self.runlog(B.replace(b"1617,0,0,50,0,0,350,17", b"0,0,0,0,0,0,0,0")
                         .replace(b"1,1200,1100,0,0", b"0,0,0,0,0"))
        row, = r["runs"]
        self.assertIsNone(row["catchup_profile"]["by_steps"]["0"]["wall_percent"])
        self.assertIsNone(row["catchup_profile"]["slow_200ms"])

    def test_loss(self):
        for fault in (B.replace(b"0,0 bad=", b"1,0 bad="),
                      B.replace(b"0,0 bad=", b"0,2 bad="), B.replace(b"2049",b"2050")):
            r = self.runlog(A+fault)
            self.assertEqual(r["status"], "PARTIAL")
            self.assertIsNone(r["runs"][0]["swaps"]["return_hz"])

    def test_incomplete(self):
        for fault in [A[:-15], A.replace(b"v=1",b"v=3"), A.replace(b"bad=0",b"bad=1"),
                      A.replace(b"231500",b"231499"), A.replace(b"248500",b"248499"),
                      A.replace(b"57500",b"57400"), A.replace(b"2,750",b"0,750"),
                      A.replace(b"due=4",b"due=3"), A.replace(b"1,15500",b"5,15500"),
                      A.replace(b"57500",b"4294967295"), A.replace(b"map=p",b"map=\xff")]:
            r = self.runlog(B+fault)
            self.assertEqual((r["status"],r["invalid_records"]), ("PARTIAL",1), fault)
            self.assertEqual(r["runs"][0]["frames"],1)

    def test_filter(self):
        self.assertEqual(self.runlog(A+B, start=1200, stop=1201)["runs"][0]["frames"], 2)
        for kw in (dict(start=1201), dict(stop=1200), dict(name="training")):
            self.assertEqual(self.runlog(A+B, **kw)["status"], "EMPTY")
        self.assertEqual(self.runlog(b"unrelated log line\n")["status"], "EMPTY")

    def test_separate_epochs(self):
        for change in (B.replace(b"60,0,", b"90,0,"), B.replace(b"epoch=2",b"epoch=3"),
                       B.replace(b"pathfinder",b"training"), HEADER+B):
            self.assertEqual(len(self.runlog(A + change)["runs"]),2)
        self.assertEqual(len(self.runlog(A+A)["runs"]),2)

    def test_capped_details(self):
        r = self.runlog(A.replace(b"due=4,57500,57500,57500,57500",
                                   b"due=9,20000,20000,20000,20000,20000,20000,20000,20000"))
        self.assertEqual(r["status"], "PARTIAL")
        self.assertIsNone(r["runs"][0]["step_ms"])
        self.assertEqual(r["runs"][0]["omitted_step_details"],1)
        self.assertEqual(r["runs"][0]["catchup_profile"]["by_steps"]["9+"]["steps"],9)


if __name__ == "__main__":
    unittest.main()

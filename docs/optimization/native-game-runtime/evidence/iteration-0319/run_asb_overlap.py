"""Run one E0321 ASB overlap through the owned Training supervisor."""
from pathlib import Path
import runpy
import subprocess
import sys

ROOT=Path.cwd()
PREVIOUS=ROOT/"docs/optimization/native-game-runtime/evidence/iteration-0315/run_partial_child.py"
module=runpy.run_path(str(PREVIOUS))
native=module["native"]
supervise=native.run


def observer(plan):
    assert plan["settings"]["g_cod1DiagPartialEye"]=="2" and plan["settings"]["sv_fps"]=="20"
    key="g_cod1DiagPartialEye"
    mode="7" if early else "6"
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if sparse:
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
        assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0321"
    command_scope=("Clear idle ordinal 889 on the stationary actor" if stationary
                   else "Clear jump ordinal 892 and set facial ordinal 1647 on the jumper")
    plan["diagnostic_scope"].update(
        question="Can a receiver prepared by actual GSC in frame 61 take the cold ASB path inside the genuine Foley Step/Drain and publish a head vector?",
        expected=f"{command_scope} through ordinary GSC at frame 60. The real Step commits the pose at frame 61. The cold foreign GetEye samples ASB, publishes its vector, hits the same-tick cache on repetition, and the original controller resumes.",
        outside_scope="The recipient's animation input is controlled for this diagnostic. Stock post-objective Training, natural timing for the recipient, and full Training/us_intro are outside the experiment.")
    if early:
        plan["diagnostic_scope"].update(
            question="Can a stock ordinary MAIN deliver a diagnostic authored notetrack while a separate receiver has a cold ASB row?",
            expected="The selected runner's certified script registers its diagnostic notetrack on the existing Elder facial clip. Actual Step and Drain wake the waiter during frame 2. A separate ready receiver publishes cold ASB and reuses the same-tick cache.",
            outside_scope="The issuer's animation command and rate are controlled. Original recipient inputs, original clock ordering, and the actual Step/Drain/resume services remain in use.")
    return supervise(plan)


if __name__=="__main__":
    sparse="--sparse" in sys.argv
    stationary="--stationary" in sys.argv
    early="--early" in sys.argv
    for flag in ("--sparse","--stationary","--early"):
        if flag in sys.argv:
            sys.argv.remove(flag)
    native.run=observer
    module["main"]()

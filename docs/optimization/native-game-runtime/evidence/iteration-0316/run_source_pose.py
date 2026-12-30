"""Run one E0318 source-pose observer under the existing owned supervisor."""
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
    assert plan["settings"]["g_cod1DiagPartialEye"]=="2"
    assert plan["settings"]["sv_fps"]=="20"
    if sparse:
        names=("g_cod1NativeAnimTree","g_cod1NativeDObj")
        for name in names:
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
        assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0318"
    plan["diagnostic_scope"].update(
        question="Can a cold GetEye to a current committed SourcePose receiver publish a native head matrix during the real issued Step/Drain window?",
        expected="The controlled child receives its owner's cached GetEye, then samples a naturally cold foreign recipient through physical VM/Session/GAME and reads the recipient's same-tick cache on repetition. The original owner resumes.",
        outside_scope="The diagnostic replaces no input and gives no actor clock authority. Natural Elder-to-Foley and full Training/us_intro are outside this run.")
    return supervise(plan)


if __name__=="__main__":
    sparse="--sparse" in sys.argv
    if sparse:
        sys.argv.remove("--sparse")
    native.run=observer
    module["main"]()

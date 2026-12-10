"""Run one E0319 controlled retirement under the existing owned supervisor."""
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
    mode="3" if retirement=="tree" else "4"
    key="g_cod1DiagPartialEye"
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if retirement=="tree":
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0319"
    plan["diagnostic_scope"].update(
        question=f"Will the VM/GAME reject a staged cold SourcePose GetEye during the real issued window if final native validation retires the recipient's {retirement}?",
        expected="The physical wrapper stages a cold matrix. Final EntityValidate performs one controlled retirement. Production completion or VM discard rejects the matrix, with no new coordinates in VM output or the current-tick cache.",
        outside_scope="The diagnostic intentionally produces a VM error and does not qualify subsequent gameplay, a natural retirement, closed ASB, or Training/us_intro.",
        retirement=retirement)
    return supervise(plan)


if __name__=="__main__":
    index=sys.argv.index("--retirement")
    retirement=sys.argv[index+1]
    assert retirement in ("tree","allocation")
    del sys.argv[index:index+2]
    native.run=observer
    module["main"]()

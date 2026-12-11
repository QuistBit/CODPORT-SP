"""Run one controlled E0322 ASB retirement under the owned Training supervisor."""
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
    mode="8" if retirement=="row" else "9"
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if retirement=="bank":
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0322"
    plan["diagnostic_scope"].update(
        question=f"Will GAME reject a staged cold ASB GetEye if final native validation retires the {retirement} with the issued partial Step still live?",
        expected="At frame 2 the ordinary controller pauses for a genuine notetrack and VM GetEye stages the cold ASB matrix. Final EntityValidate performs one controlled retirement; GAME refuses completion and VM preserves the output and the same-tick cache.",
        outside_scope="The diagnostic invokes stock retirement at a controlled final callback. Rejection may stop the current controller under the existing VM error contract. No natural retirement, recovery after a failed GetEye, stock Look, or full Training/us_intro is implied.",
        retirement=retirement)
    return supervise(plan)


if __name__=="__main__":
    index=sys.argv.index("--retirement")
    retirement=sys.argv[index+1]
    assert retirement in ("row","bank")
    del sys.argv[index:index+2]
    native.run=observer
    module["main"]()

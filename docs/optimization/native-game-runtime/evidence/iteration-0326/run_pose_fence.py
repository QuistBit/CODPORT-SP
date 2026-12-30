"""Run one E0328 scoped FaceTag/Look control or cold completion refusal."""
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
    mode={"normal":"7","retire":"12"}[kind]
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if sparse:
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0328"
    plan["diagnostic_scope"].update(
        question={
            "normal":"Can FaceTag share the exact active Look pose receipt while keeping both real pose fences around GAME current?",
            "retire":"Does native final EntityValidate still veto a staged GetEye after sharing the exact FaceTag/Look pose fence?"
        }[kind],
        expected={
            "normal":"Each exact FaceTag/Look handshake removes two duplicate pose checks. Open ASB, partial SourcePose and ASB, Player/World and the same-tick cache preserve their observed behavior.",
            "retire":"The cold ASB matrix stages. The stock row retirement keeps the allocation live and rejects publication. VM output and eye cache stay unchanged."
        }[kind],
        outside_scope="The diagnostic notetrack reaches the actual controller, and mutations are controlled. Counters do not measure CPU time or natural complete Training.",
        witness=kind,profile="sparse_dobj" if sparse else "dense")
    return supervise(plan)


if __name__=="__main__":
    index=sys.argv.index("--witness")
    kind=sys.argv[index+1]
    assert kind in ("normal","retire")
    del sys.argv[index:index+2]
    sparse="--sparse" in sys.argv
    if sparse:
        sys.argv.remove("--sparse")
    native.run=observer
    module["main"]()

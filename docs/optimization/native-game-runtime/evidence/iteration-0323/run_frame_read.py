"""Run one E0325 FrameRead control or callback witness."""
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
    mode={"normal":"7","queue":"11","retire":"12"}[kind]
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if sparse:
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0325"
    plan["diagnostic_scope"].update(
        question={
            "normal":"Does the typed ASB metadata snapshot preserve read, completion, GetEye cache and partial resume?",
            "queue":"Does a queue change between the FrameRead callback and its exact fence reject GetEye before sampling?",
            "retire":"Does final EntityValidate row retirement reject a staged GetEye after the compact read?"
        }[kind],
        expected={
            "normal":"Open ASB and cold foreign partial ASB use the compact metadata span, complete normally, and preserve same-tick repeat and resume.",
            "queue":"A controlled insertion across the callback edge fails the read fence with the provisional count restored. VM output stays untouched.",
            "retire":"The cold ASB matrix stages. The stock row retirement keeps the allocation live and rejects publication. VM output and eye cache stay unchanged."
        }[kind],
        outside_scope="The diagnostic notetrack reaches the actual controller, and mutations are controlled. Counters do not measure CPU time or natural complete Training.",
        witness=kind,profile="sparse_dobj" if sparse else "dense")
    return supervise(plan)


if __name__=="__main__":
    index=sys.argv.index("--witness")
    kind=sys.argv[index+1]
    assert kind in ("normal","queue","retire")
    del sys.argv[index:index+2]
    sparse="--sparse" in sys.argv
    if sparse:
        sys.argv.remove("--sparse")
    native.run=observer
    module["main"]()

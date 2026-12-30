"""Run the FLAGGED_ALL witness through the existing owned Training supervisor."""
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
    old="g_cod1DiagPartialEye"
    index=plan["command"].index(old)
    assert plan["settings"][old]=="2" and plan["settings"]["sv_fps"]=="20"
    mode="3" if passive else "1" if without_direction else "2"
    plan["command"][index:index+2]=["g_cod1DiagRunanim",mode]
    del plan["settings"][old]
    plan["settings"]["g_cod1DiagRunanim"]=mode
    if sparse:
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0329"
    plan["diagnostic_scope"].update(
        question="Can actual native phase 1 at logical 7000 admit FLAGGED_ALL164 on a live closed previous row, then deliver its real runanim notify?",
        expected="Park an authored GSC task on a real current actor at logical 6950. The regular next trigger-wave current pass runs method12 before the actor clock. Observe the actual Generic/Locomotion closure, registration, natural Step and Drain.",
        outside_scope="The diagnostic task uses an explicit playback rate. Original campaign goals and normal route through animscripts/run::main require their own acceptance.",
        witness="original_runanim" if passive else "authored_runanim",
        directional_setup=not passive and not without_direction,profile="sparse_dobj" if sparse else "dense")
    if passive:
        plan["diagnostic_scope"].update(
            expected="The original VM reaches animscripts/run::main line 317 at logical 7000. Observe the actual directional task, closure, publication and native Step/Drain without adding diagnostic tasks.",
            outside_scope="The opt-in UI acknowledges startup. This launch supplies no gameplay input or authored VM task. Training goals and campaign transition remain separate.")
    return supervise(plan)


if __name__=="__main__":
    passive="--passive" in sys.argv
    if passive:
        sys.argv.remove("--passive")
    without_direction="--without-direction" in sys.argv
    assert not (passive and without_direction)
    if without_direction:
        sys.argv.remove("--without-direction")
    sparse="--sparse" in sys.argv
    if sparse:
        sys.argv.remove("--sparse")
    native.run=observer
    module["main"]()

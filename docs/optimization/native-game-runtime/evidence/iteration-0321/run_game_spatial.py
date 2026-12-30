"""Run one E0323 World or Actor route under the owned Training supervisor."""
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
    assert plan["command"][-2:]==["+spmap","training"]
    mode="10" if world else "7"
    key="g_cod1DiagPartialEye"
    plan["command"][plan["command"].index(key)+1]=mode
    plan["settings"][key]=mode
    if world:
        plan["map"]=plan["command"][-1]="us_intro"
        for name,value in {
            "g_cod1GscTest":"1","g_cod1GscEntityTest":"41",
            "g_cod1GscTestScript":"scripts/gsc_tests/codport_spatial_probe.gsc",
        }.items():
            plan["command"][-2:-2]=["+set",name,value]
            plan["settings"][name]=value
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0323"
    plan["diagnostic_scope"].update(
        question=("Does the common adapter preserve real World player GetEye in an ordinary Session on us_intro?" if world
                  else "Does the common adapter preserve actual Actor GetEye in the issued Training partial step?"),
        expected=("The controlled root finds the real connected player. World GetEye returns vectors at two consecutive physical frames."
                  if world else "At 1050 ms actual Step and Drain wake the scripted waiter. The cold ASB receiver publishes a vector, reuses the same-tick cache and the controller resumes."),
        outside_scope=("The map is loaded directly with a diagnostic GSC root in an ordinary mode. The natural campaign transition is still outside this run."
                       if world else "The diagnostic GSC causes the original animation controller's notetrack. The E0321 input and receiver are reused; the adapter at the installed host has changed."),
        branch="world" if world else "actor")
    return supervise(plan)


if __name__=="__main__":
    world="--world" in sys.argv
    if world:
        sys.argv.remove("--world")
    native.run=observer
    module["main"]()

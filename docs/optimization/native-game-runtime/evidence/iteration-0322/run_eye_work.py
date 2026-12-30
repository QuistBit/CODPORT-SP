"""Run one E0324 native work capture from a fresh connected Training profile."""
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
    mode="10" if world else "7"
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
    if sparse:
        for name in ("g_cod1NativeAnimTree","g_cod1NativeDObj"):
            plan["command"][-2:-2]=["+set",name,"1"]
            plan["settings"][name]="1"
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["experiment"]="E0324"
    plan["diagnostic_scope"].update(
        question="How much recorded work does the E0323 GetEye proposal execute in open, cold partial and cached paths?",
        expected="At 1050 ms authentic Step and Drain wake the scripted waiter. The owner samples SourcePose and the foreign receiver samples ASB before replaying its same-tick cache. The VM, Session and GAME counters report these alongside the natural open requests.",
        outside_scope="Counters cover the observed sites and first 200 logical ms. This test does not measure isolated CPU, renderer performance, full-game performance or original-engine equivalence.",
        profile="world" if world else "sparse_dobj" if sparse else "dense",indexed=indexed)
    if world:
        plan["diagnostic_scope"].update(
            question="Does the indexed dispatch preserve the ordinary World GetEye from root Task serial zero?",
            expected="The private GSC calls World player GetEye in two consecutive 50ms frames and completes.",
            outside_scope="This direct us_intro load proves the World route with a private root only. Its work is outside the early Actor counter window.")
    return supervise(plan)


if __name__=="__main__":
    sparse="--sparse" in sys.argv
    world="--world" in sys.argv
    indexed="--indexed" in sys.argv
    assert not world or (indexed and not sparse)
    for flag in ("--sparse","--world","--indexed"):
        if flag in sys.argv:
            sys.argv.remove(flag)
    native.run=observer
    module["main"]()

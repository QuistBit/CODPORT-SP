"""Run one E0320 ASB survey using the connected GAME supervisor."""
from pathlib import Path
import runpy

ROOT=Path.cwd()
PREVIOUS=ROOT/"docs/optimization/native-game-runtime/evidence/iteration-0315/run_partial_child.py"
module=runpy.run_path(str(PREVIOUS))
native=module["native"]
supervise=native.run


def observer(plan):
    assert plan["settings"]["g_cod1DiagPartialEye"]=="2" and plan["settings"]["sv_fps"]=="20"
    key="g_cod1DiagPartialEye"
    plan["command"][plan["command"].index(key)+1]="5"
    plan["settings"][key]="5"
    plan["experiment"]="E0320"
    plan["diagnostic_scope"].update(
        question="Does connected Training without player input produce a genuinely cold ASB receiver inside a real issued partial controller window?",
        expected="Observe actual ready-row provider selection. If a valid cold ASB receiver is present in the issued window, obtain the real ASB head vector and same-tick cache reuse, then resume the original controller.",
        outside_scope="The diagnostic adds no animation commands or player input. It cannot certify unsampled post-objective phases or full Training/us_intro.")
    return supervise(plan)


if __name__=="__main__":
    native.run=observer
    module["main"]()

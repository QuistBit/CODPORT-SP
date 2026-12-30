"""Compose the retained retask planner candidate on E0376."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0375")
EVIDENCE=Path(__file__).resolve().parent
FILES=("actor_retask_probe.c","extract_retask_probe.py","build_game_verified.cmd",
       "build_retask_probe.cmd","location_abi_probe.c","compare_retask_hints.py",
       "RETAIL_HINT_ORDER.json","verify_retail_hint_order.py","verify_retail_retask.py","verify_retail_retreat.py")

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0374/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-grenade-retask-plan.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

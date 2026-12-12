"""Compose the retained Actor route candidate on E0377."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0376")
EVIDENCE=Path(__file__).resolve().parent
FILES=("actor_route_probe.c", "build_actor_route_probe.cmd", "build_game_verified.cmd",
       "build_game_abi.cmd", "location_abi_probe.c", "verify_next_retail_path.py",
       "verify_next_retail_constrained_path.py", "compare_route.py",
       "NEXT_RETAIL_PATH.json", "NEXT_RETAIL_CONSTRAINED_PATH.json")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0375/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-actor-route.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

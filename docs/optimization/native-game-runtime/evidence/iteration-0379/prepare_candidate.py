"""Compose the retained Actor/Sentient path publication candidate on E0380."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0379")
EVIDENCE=Path(__file__).resolve().parent
FILES=("actor_route_owner_probe.c","extract_actor_route_owner.py","build_actor_route_owner.cmd",
       "build_game_verified.cmd","build_game_abi.cmd")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0378/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-actor-route-owner.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

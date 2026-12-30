"""Compose the native missile entity-turn candidate on E0381."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0380")
EVIDENCE=Path(__file__).resolve().parent
FILES=("grenade_turn_probe.c","extract_grenade_turn.py","build_grenade_turn_probe.cmd",
       "build_game_verified.cmd","build_game_abi.cmd")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0379/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-grenade-entity-turn.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)
    shutil.copyfile(EVIDENCE.parent/"iteration-0376/location_abi_probe.c",WORK/"location_abi_probe.c")


if __name__=="__main__":
    main()

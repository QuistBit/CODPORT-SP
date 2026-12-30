"""Compose the native held grenade candidate on E0384."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0384")
EVIDENCE=Path(__file__).resolve().parent
FILES=("native_held_probe.c","extract_native_held.py","build_native_held.cmd",
       "actor_bounce_route_probe.c","extract_actor_bounce_route.py","build_actor_bounce_route.cmd",
       "build_game_verified.cmd","build_game_abi.cmd")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0382/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-held-grenade.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)
    shutil.copyfile(EVIDENCE.parent/"iteration-0376/location_abi_probe.c",WORK/"location_abi_probe.c")


if __name__=="__main__":
    main()

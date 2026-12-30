"""Compose the retained graph-owned Actor route candidate on E0378."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0378")
EVIDENCE=Path(__file__).resolve().parent
FILES=("route_graph_owner_probe.c","extract_route_graph_probe.py","build_route_graph_probe.cmd",
       "build_game_verified.cmd","build_game_abi.cmd","build_actor_route_probe.cmd")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0376/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-actor-route-graph.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

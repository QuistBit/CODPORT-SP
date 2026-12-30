"""Compose the Actor notice candidate after the private E0375 field patch."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0374")
EVIDENCE=Path(__file__).resolve().parent
FILES=("actor_notice_probe.c","extract_notice_probe.py","build_game_acceptance.cmd",
       "build_notice_probe.cmd","location_abi_probe.c","prepare_terminal_regression.py",
       "build_terminal_regression.cmd","verify_original_actor_notice.py","verify_original_actor_invalidation.py")

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0373/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-grenade-actor-notice.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

"""Reproduce the live movement prefix over the E0365 candidate."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0364")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_game_move.cmd","extract_grenade_move_probe.py","native_grenade_move_cases.inc",
       "build_grenade_move_probe.cmd","verify_move_forecast_loop.cmd","compare_native_grenade_move.py")

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0363/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-live-movement.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

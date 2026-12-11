"""Compose the candidate on the checked-out source and prior evidence."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0369")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_native_bounce_final.cmd","build_native_bounce_probe.cmd","extract_native_bounce_probe.py",
       "native_bounce_cases.inc","recheck_move_and_cache.cmd","verify_retail_live_bounce.py",
       "compare_native_bounce.py")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0368/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-bounce.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

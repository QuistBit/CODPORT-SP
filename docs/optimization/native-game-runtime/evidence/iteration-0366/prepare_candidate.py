"""Compose the candidate on the checked-out source and prior evidence."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0366")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_grenade_segment_game.cmd","build_grenade_segment_probe.cmd",
       "extract_grenade_segment_probe.py","grenade_segment_probe.c",
       "verify_retail_grenade_segment.py","compare_grenade_segment.py")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0365/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-segment.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

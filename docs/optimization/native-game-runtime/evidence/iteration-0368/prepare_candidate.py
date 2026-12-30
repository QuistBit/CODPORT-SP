"""Compose the candidate on the checked-out source and prior evidence."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0368")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_terminal_brush_game.cmd","build_terminal_brush_probe.cmd","prepare_terminal_brush_probe.py",
       "verify_retail_terminal_brush.py","compare_terminal_brush.py")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0366/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-terminal-brush.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

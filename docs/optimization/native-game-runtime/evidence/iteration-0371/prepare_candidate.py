"""Compose the candidate on the checked-out source and prior evidence."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0371")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_terminal_modules.cmd","build_terminal_modules.py","build_native_terminal_probe.cmd",
       "extract_native_terminal_probe.py","native_terminal_cases.inc","prepare_terminal_wire_codec.py",
       "terminal_cgame_abi_probe.c","compare_native_terminal.py","recheck_move_and_bounce.cmd")


def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0369/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-terminal-step.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)


if __name__=="__main__":
    main()

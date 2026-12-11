"""Compose the reference-field candidate on the checked-out source."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0373")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_game_verified.cmd","build_session_probe.cmd","build_game_probe.cmd","build_item_control.cmd",
       "extract_reference_probe.py","prepare_item_control.py","reference_session_probe.c",
       "reference_game_probe.c","location_abi_probe.c","verify_retail_field.py")

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0371/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    test=Path("tools/tests/gsc_declaration_items_test.c")
    (stage/test).parent.mkdir(parents=True,exist_ok=True)
    (stage/test).write_bytes((ROOT/test).read_bytes().replace(b"\r\n",b"\n"))
    command=["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all"]
    patch=str(EVIDENCE/"native-entity-reference-field.patch")
    subprocess.run(command+["--check",patch],cwd=ROOT,check=True)
    subprocess.run(command+[patch],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

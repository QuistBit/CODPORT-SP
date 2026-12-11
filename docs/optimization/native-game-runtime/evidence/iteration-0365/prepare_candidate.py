"""Reproduce the material event over the E0366 candidate."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0365")
EVIDENCE=Path(__file__).resolve().parent
FILES=("build_material_modules.py","build_material_modules.cmd","extract_material_event_probe.py",
       "material_event_cases.inc","prepare_material_wire_codec.py","build_material_event_probe.cmd",
       "material_cgame_abi_probe.c","verify_retail_material_source.py")

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0364/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-material-impact-event.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

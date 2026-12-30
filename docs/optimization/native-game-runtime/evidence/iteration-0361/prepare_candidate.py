"""Reproduce E0363 on top of the exact E0362 candidate."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0361")
EVIDENCE=Path(__file__).resolve().parent
FILES=(
    "prepare_production_build.py","build_engine_masked.cmd","build_game_forecast.cmd",
    "extract_masked_forecast_probe.py","build_masked_forecast_probes.cmd","location_medium_cases.inc",
    "location_forecast_cases.inc","compare_forecast_loop.py","verify_retail_forecast_loop.py",
    "RETAIL_FORECAST_LOOP.json",
)

def main():
    previous=EVIDENCE.parent/"iteration-0360/prepare_candidate.py"
    prior=runpy.run_path(str(previous))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
        str(EVIDENCE/"masked-medium-native-forecast.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

"""Reproduce the exact-slot retrace patch over the E0364 candidate."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0363")
EVIDENCE=Path(__file__).resolve().parent
FILES=(
    "build_game_retrace.cmd","build_engine_retrace.cmd","extract_contents_retrace_probe.py",
    "contents_retrace_engine.inc","contents_retrace_game.inc","build_contents_retrace_probes.cmd",
    "verify_retrace_forecast_cache.cmd","verify_retail_water_impact.py",
)

def main():
    prior=runpy.run_path(str(EVIDENCE.parent/"iteration-0362/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"]=WORK
    prior()
    stage=WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-exact-retrace.patch")],cwd=ROOT,check=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)
    previous=EVIDENCE.parent/"iteration-0361"
    for name in ("prepare_production_build.py","compare_forecast_loop.py","RETAIL_FORECAST_LOOP.json"):
        shutil.copyfile(previous/name,WORK/name)
    subprocess.run(["python",str(WORK/"prepare_production_build.py")],cwd=ROOT,check=True)

if __name__=="__main__":
    main()

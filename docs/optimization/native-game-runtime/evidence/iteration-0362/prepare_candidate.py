"""Reproduce the grenade forecast-owner patch over the E0363 candidate."""
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT = Path.cwd()
WORK = Path("build/native-game-runtime/iteration-0362")
EVIDENCE = Path(__file__).resolve().parent
FILES = (
    "build_game_cache.cmd", "build_forecast_cache_probe.cmd", "extract_forecast_cache_probe.py",
    "forecast_cache_cases.inc", "prepare_forecast_cache_factory.py", "forecast_cache_factory_witness.inc",
    "build_forecast_cache_factory.cmd", "compare_forecast_cache.py",
)

def main():
    prior = runpy.run_path(str(EVIDENCE.parent/"iteration-0361/prepare_candidate.py"))["main"]
    prior.__globals__["WORK"] = WORK
    prior()
    stage = WORK/"candidate-src"
    subprocess.run(["git","apply","--directory="+stage.as_posix(),"--whitespace=error-all",
                    str(EVIDENCE/"native-grenade-forecast-owner.patch")],cwd=ROOT,check=True)
    for name in ("tools/windows-x86.json", "tools/windows-headers.json",
                 "main/ui/menudef.h", "main/training_player.cfg"):
        dest = stage/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,dest)
    for name in ("tools/source-revisions", "packaging/windows"):
        shutil.copytree(ROOT/name,stage/name,dirs_exist_ok=True)
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

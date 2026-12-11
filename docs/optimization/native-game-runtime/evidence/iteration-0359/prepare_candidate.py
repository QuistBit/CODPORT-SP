"""Stage E0361 production and fixture inputs in the ignored build directory."""
from pathlib import Path
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0359")
EVIDENCE=Path(__file__).resolve().parent
SOURCES="3ceeb3d9e35de33e46a14e4a81128693cc2e243b"
TOOLS="15230c4472c9f8482d45d826e29322dd9438b0cb"
PATCHES=(
    EVIDENCE.parent/"iteration-0353/dobj-box-trace.patch",
    EVIDENCE.parent/"iteration-0355/server-model-collision-owner.patch",
    EVIDENCE.parent/"iteration-0356/dobj-bulk-pose.patch",
    EVIDENCE.parent/"iteration-0357/server-dobj-frame-work.patch",
    EVIDENCE.parent/"iteration-0358/paired-dobj-physical-pose.patch",
    EVIDENCE/"physical-dobj-location-trace.patch",
)
FILES=(
    "prepare_production_build.py", "build_location_engine.cmd", "extract_location_probe.py",
    "location_probe.c", "resource_location_cases.inc", "build_location_probes.cmd",
    "verify_retail_admission.py", "RETAIL_LOCATION_ADMISSION.json", "compare_location_probe.py",
    "verify_location_probes.cmd", "check_location_grenade_composition.py",
    "physical-dobj-location-trace.patch",
)

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()

def main():
    if git("rev-parse","HEAD:src","HEAD:tools").splitlines()!=[SOURCES,TOOLS]:
        raise SystemExit("Select the source and tools trees recorded by E0361.")
    git("diff","--quiet","HEAD","--","src","tools")
    WORK.mkdir(parents=True)
    stage=WORK/"candidate-src"
    shutil.copytree("src",stage/"src")
    for patch in PATCHES:
        git("apply","--directory="+stage.as_posix(),"--whitespace=error-all",str(patch))
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

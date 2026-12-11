"""Reproduce E0362 from the pinned source plus the checked 13-patch baseline."""
from pathlib import Path
import shutil
import subprocess

ROOT=Path.cwd()
WORK=Path("build/native-game-runtime/iteration-0360")
EVIDENCE=Path(__file__).resolve().parent
SOURCES="3ceeb3d9e35de33e46a14e4a81128693cc2e243b"
TOOLS="15230c4472c9f8482d45d826e29322dd9438b0cb"
PREDICTION_PATCHES=(
    "0344/noncapsule-world-sight","0345/noncapsule-entity-sight","0346/noncapsule-server-sight",
    "0347/paired-grenade-arc","0348/grenade-map-hints","0349/prepared-grenade-actor",
    "0351/native-grenade-creation",
)
DOBJ_PATCHES=(
    "0353/dobj-box-trace","0355/server-model-collision-owner","0356/dobj-bulk-pose",
    "0357/server-dobj-frame-work","0358/paired-dobj-physical-pose","0359/physical-dobj-location-trace",
)
FILES=(
    "prepare_production_build.py","build_engine_location_game.cmd","build_game_checked.cmd",
    "extract_paired_location_probe.py","build_paired_location_probes.cmd",
    "location_engine_cases.inc","location_game_probe.c","location_abi_probe.c","verify_retail_flight_medium.py",
)

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def main():
    if git("rev-parse","HEAD:src","HEAD:tools").decode().splitlines()!=[SOURCES,TOOLS]:
        raise SystemExit("Select the source and tools trees recorded by E0362.")
    git("diff","--quiet","HEAD","--","src","tools")
    WORK.mkdir(parents=True)
    target=WORK/"candidate-src"
    shutil.copytree("src",target/"src")
    old=[EVIDENCE.parent/f"iteration-{name}.patch" for name in PREDICTION_PATCHES]
    dos=[EVIDENCE.parent/f"iteration-{name}.patch" for name in DOBJ_PATCHES]
    dos.append(EVIDENCE/"paired-game-location-ray.patch")
    paths={line.split("\t")[2] for patch in old+dos for line in git(
        "apply","--numstat",str(patch)).decode().splitlines()}
    for path in sorted(paths):
        source=target/path
        if source.exists():
            source.write_bytes(git("show","HEAD:"+path))
    for patch in old:
        git("apply","--directory="+target.as_posix(),"--unidiff-zero","--whitespace=nowarn",str(patch))
    for patch in dos:
        git("apply","--directory="+target.as_posix(),"--whitespace=error-all",str(patch))
    for name in FILES:
        shutil.copyfile(EVIDENCE/name,WORK/name)

if __name__=="__main__":
    main()

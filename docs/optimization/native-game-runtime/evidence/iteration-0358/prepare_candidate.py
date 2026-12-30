"""Stage E0360 compiler inputs in the ignored build directory."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path.cwd()
WORK = Path("build/native-game-runtime/iteration-0358")
EVIDENCE = Path(__file__).resolve().parent
SOURCES = "3ceeb3d9e35de33e46a14e4a81128693cc2e243b"
TOOLS = "15230c4472c9f8482d45d826e29322dd9438b0cb"
PATCHES = (
    EVIDENCE.parent / "iteration-0353/dobj-box-trace.patch",
    EVIDENCE.parent / "iteration-0355/server-model-collision-owner.patch",
    EVIDENCE.parent / "iteration-0356/dobj-bulk-pose.patch",
    EVIDENCE.parent / "iteration-0357/server-dobj-frame-work.patch",
    EVIDENCE / "paired-dobj-physical-pose.patch",
)
SCRIPTS = (
    "prepare_production_build.py", "build_engine_pose.cmd", "build_game_pose.cmd",
    "extract_pose_engine_probe.py", "dobj_pose_bridge_probe.c", "dobj_pose_abi_probe.c",
    "build_pose_probes.cmd", "actor_bone_physical_frame.inc", "run_physical_bones.py",
    "build_physical_bones.cmd",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main():
    if git("rev-parse", "HEAD:src", "HEAD:tools").splitlines() != [SOURCES, TOOLS]:
        raise SystemExit("Select the source and tools trees recorded by E0360.")
    git("diff", "--quiet", "HEAD", "--", "src", "tools")
    WORK.mkdir(parents=True)
    stage = WORK / "candidate-src"
    shutil.copytree("src", stage / "src")
    for patch in PATCHES:
        git("apply", "--directory=" + stage.as_posix(), "--whitespace=error-all", str(patch))
    for name in SCRIPTS:
        shutil.copyfile(EVIDENCE / name, WORK / name)


if __name__ == "__main__":
    main()

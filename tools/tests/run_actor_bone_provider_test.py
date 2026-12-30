"""Build the production GAME bone-cache and group sampler over synthetic resources.

Reuses real GAME record/lease extraction and existing component fixtures.
No original PK3 is required. Retained binaries accept
`benchmark ITERATIONS unmounted|dismount|mounted warm|cold|dense`.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import run_actor_eye_query_test as base


ROOT = base.ROOT


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    goal = (ROOT / "src/game/gsc_host/g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    with (directory / "actor_bone_lease.inc").open("x", encoding="utf-8") as destination:
        destination.write(base.function(goal, "static int ActorGoalLease("))
    paths = (ROOT / "src/game/gsc_host/g_cod1_actor_dobj_bones.h",
             ROOT / "src/game/gsc_host/g_cod1_actor_group_bones.inc",
             ROOT / "src/qcommon/cod1_dobj_bone_query.h",
             ROOT / "src/qcommon/cod1_actor_sample_bones14.h",
             ROOT / "src/qcommon/cod1_actor_sparse_tree14.h",
             ROOT / "src/qcommon/cod1_actor_unmounted_tree14.h",
             ROOT / "src/qcommon/cod1_actor_look_tree14.h",
             ROOT / "tools/tests/actor_bone_provider_test.c", Path(__file__))
    manifest = {"timing": timing, "resource_fixture": "synthetic decoded clips and 55-bone DObj",
                "sources": [{"path": str(path.relative_to(ROOT)),
                             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]}
    with (directory / "actor-bone-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
        destination.write("\n")
    command[command.index(str(ROOT / "tools/tests/actor_eye_query_test.c"))] = str(ROOT / "tools/tests/actor_bone_provider_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-bone-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-eye-query.exe"))] = "/Fe:" + str(directory / "actor-bone-provider.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="retain a build in a new or empty directory")
    parser.add_argument("--build-only", action="store_true", help="compile without running the functional cases")
    parser.add_argument("--timing", action="store_true", help="compile without counters or malloc poison")
    options = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if options.build_only and not options.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="actor-bone-provider-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        subprocess.run(build_command(directory, options.timing), cwd=directory, check=True)
        if not options.build_only:
            subprocess.run([directory / "actor-bone-provider.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

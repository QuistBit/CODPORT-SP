"""Build the exact GAME face-owner current/fence checks with authority fixtures.

Real GAME records, Goal guards, generic header ownership and face staging
privacy are retained. Resource readiness, selectors, storage-protection leaf
and external current authority are controlled inputs. No FS/pose chain runs.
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
HOST = base.HOST


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    face_path = HOST / "g_cod1_actor_face_tags.inc"
    face = face_path.read_text(encoding="utf-8")
    generic_path = HOST / "g_cod1_actor_generic_host.inc"
    generic = generic_path.read_text(encoding="utf-8")
    layout = face[:face.index("static int ActorFaceTagResourcePrivate(")]
    private = base.function(face, "static int ActorFaceTagResourcePrivate(")
    private += base.function(face, "static int ActorFaceTagPrivate(")
    fragments = {"actor_face_owner_layout.inc": base.base.includes(layout, face_path),
                 "actor_face_owner_private.inc": private,
                 "actor_face_owner_generic.inc": base.function(generic, "static int ActorGenericReadOwnerCurrent("),
                 "actor_face_owner_jumper.inc": base.function(face, "static int ActorFaceTagJumperCurrent("),
                 "actor_face_owner_current.inc": base.function(face, "static int ActorFaceTagCurrent("),
                 "actor_face_owner_fence.inc": base.function(face, "static int ActorFaceTagFence(")}
    for name, text in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(text)
    paths = (face_path, generic_path, HOST / "g_cod1_actor_goal.inc",
             ROOT / "src/qcommon/cod1_exact_bytes_r242.h",
             ROOT / "tools/tests/actor_face_owner_test.c", Path(__file__))
    manifest = {"timing": timing,
                "scope": "face Current/Fence and generic header ownership over preloaded synthetic state",
                "sources": [{"path": str(path.relative_to(ROOT)),
                             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]}
    with (directory / "actor-face-owner-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
        destination.write("\n")
    command[command.index(str(ROOT / "tools/tests/actor_eye_query_test.c"))] = str(ROOT / "tools/tests/actor_face_owner_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-face-owner-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-eye-query.exe"))] = "/Fe:" + str(directory / "actor-face-owner.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="retain a build in a new or empty directory")
    parser.add_argument("--build-only", action="store_true", help="compile without running the functional cases")
    parser.add_argument("--timing", action="store_true", help="compile without observation counters or malloc poison")
    options = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if options.build_only and not options.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="actor-face-owner-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        from actor_pose_read_fixture import install_unborrowed
        command = build_command(directory, options.timing)
        install_unborrowed(directory, eye_query=False)
        subprocess.run(command, cwd=directory, check=True)
        if not options.build_only:
            subprocess.run([directory / "actor-face-owner.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

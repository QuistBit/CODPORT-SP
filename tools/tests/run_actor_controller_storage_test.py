"""Replay the production controller privacy predicate and storage wrapper.

GAME records and controller/range predicates are exact production fragments.
Other wrapper subtrees, animation privacy and host tables are controlled
fixtures. No resource loading, ownership transaction or whole GAME runs.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import run_actor_float_query_test as base
from run_actor_eye_query_test import function


ROOT = base.ROOT
HOST = base.HOST


def prefix(source, end):
    return source[:source.index(end) + len(end)] + "\n"


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    names_path = HOST / "g_cod1_actor_notify_names.inc"
    generic_path = HOST / "g_cod1_actor_generic_host.inc"
    frame_path = HOST / "g_cod1_actor_face_frame.inc"
    record_path = HOST / "g_cod1_actor_scripted_record.inc"
    native_path = HOST / "g_cod1_entity_native_static.inc"
    resources_path = HOST / "g_cod1_actor_scripted_resources.inc"
    controller_path = HOST / "g_cod1_actor_scripted_controller.inc"
    entity_path = HOST / "g_cod1_entity_host.c"
    thread_path = HOST / "g_cod1_script_model_thread.inc"
    generic = generic_path.read_text(encoding="utf-8")
    controller = controller_path.read_text(encoding="utf-8")
    entity = entity_path.read_text(encoding="utf-8")
    layout = base.includes(generic[:generic.index('#include "g_cod1_actor_notify_names.inc"')], generic_path)
    resources = resources_path.read_text(encoding="utf-8")
    layout += base.includes(resources[:resources.index("typedef struct {")], resources_path)
    for path, end in ((frame_path, "} C1FaceFrame;"), (record_path, "} C1NormalRecord;"),
                      (native_path, "} cod1EntityNativeStaticRecord_t;")):
        layout += base.includes(prefix(path.read_text(encoding="utf-8"), end), path)
    layout += base.includes(controller[:controller.index("static int ActorControllerProviderDeny(")], controller_path)
    scope = controller.index("typedef struct {\n int active,cancelled,now;GscSession")
    scope_end = "static C1PlacedControllerScope cod1PlacedControllerScope;"
    layout += controller[scope:controller.index(scope_end, scope) + len(scope_end)] + "\n"
    thread = thread_path.read_text(encoding="utf-8")
    layout += thread[:thread.index("static int ScriptModelThreadBody(")]
    for declaration in ("static cod1CarbineSpawnCallback_t cod1CarbineSpawn;",
                        "static uint64_t cod1CarbineSpawnEpoch;"):
        if declaration not in entity:
            raise ValueError(f"Missing production declaration {declaration}")
        layout += declaration + "\n"
    fragments = {"actor_controller_storage_layout.inc": layout,
                 "actor_controller_storage_names.inc": function(names_path.read_text(encoding="utf-8"), "static int ActorGenericNamesPrivate("),
                 "actor_controller_storage_private.inc": function(controller, "static int ActorControllerPrivate("),
                 "actor_controller_storage_wrapper.inc": function(entity, "int G_Cod1EntityStorageProtected(")}
    for name, text in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(text)
    paths = (names_path, generic_path, frame_path, record_path, native_path, resources_path, controller_path,
             entity_path, thread_path, ROOT / "tools/tests/actor_controller_storage_test.c", Path(__file__))
    manifest = {"timing": timing,
                "scope": "actual controller privacy and outer dispatch over preloaded fixture ranges; other subtrees are controlled leaves",
                "sources": [{"path": str(path.relative_to(ROOT)),
                             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]}
    with (directory / "actor-controller-storage-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
        destination.write("\n")
    command[command.index(str(ROOT / "tools/tests/actor_float_query_test.c"))] = str(ROOT / "tools/tests/actor_controller_storage_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-controller-storage-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-float-query.exe"))] = "/Fe:" + str(directory / "actor-controller-storage.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="retain a build in a new or empty directory")
    parser.add_argument("--build-only", action="store_true", help="compile without running functional cases")
    parser.add_argument("--timing", action="store_true", help="compile without observation counters or allocation poison")
    options = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if options.build_only and not options.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="actor-controller-storage-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        subprocess.run(build_command(directory, options.timing), cwd=directory, check=True)
        if not options.build_only:
            subprocess.run([directory / "actor-controller-storage.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

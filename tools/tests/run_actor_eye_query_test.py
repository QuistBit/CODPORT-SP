"""Build the production GAME GetEye caller and tag-world conversion wrappers.

Matrix providers use a controlled two-bone DObj pose and the production world
matrix math. ENGINE resources, actor-clock selection and call ownership are
host fixtures. Retained binaries accept `benchmark ITERATIONS [face|turret|unmounted]`.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import run_actor_float_query_test as base


ROOT = base.ROOT
HOST = base.HOST


def function(source, signature):
    begin = source.index(signature)
    opening = source.index("{", begin)
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth = 0
    for token in tokens.finditer(source, opening):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if not depth:
                return source[begin:token.end()] + "\n"
    raise ValueError(f"Unclosed production function {signature}")


def observed(body, name, declaration, arguments, counter, marker=None):
    wrapper = (f"static int {name}({declaration}) {{ EYECOUNT({counter}, 1); " +
               (f"EyeMark('{marker}'); " if marker else "") +
               f"return Production_{name}({arguments}); }}\n")
    return f"#define {name} Production_{name}\n" + body + f"#undef {name}\n" + wrapper


def build_command(directory, timing=False):
    """Reuse actual GAME layout extraction and retain exact GetEye fragments."""
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    generic_path = HOST / "g_cod1_actor_generic_host.inc"
    generic = generic_path.read_text(encoding="utf-8")
    layout = generic[:generic.index('#include "g_cod1_actor_notify_names.inc"')]
    layout += "\nstatic C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];\n"
    look_path = HOST / "g_cod1_actor_look_host.inc"
    look = look_path.read_text(encoding="utf-8")
    look_layout = look[:look.index("static int ActorLookScope(")]
    snapshot = look.index("typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;")
    look_layout += look[snapshot:look.index("static int ActorEyeSnapshots(", snapshot)]
    goal_path = HOST / "g_cod1_actor_goal.inc"
    goal = goal_path.read_text(encoding="utf-8")
    registry = (HOST / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    goals = "static int cod1ActorGoalBusy,cod1ActorGoalCancelled;\n"
    goals += function(registry, "static int ActorArguments(")
    goals += function(goal, "static int ActorGoalPrivate(")
    goals += observed(function(goal, "static int ActorGoalBuffers("), "ActorGoalBuffers",
                      "const void *p,size_t n,void *out,size_t bytes,char *error,size_t size",
                      "p,n,out,bytes,error,size", "bufferChecks")
    goals += observed(function(goal, "static int ActorGoalLease("), "ActorGoalLease",
                      "const GscEntityRef *ref,cod1ActorLease_t *lease", "ref,lease", "leaseChecks")
    bodies = observed(function(look, "static int ActorLookScope("), "ActorLookScope",
                      "C1ALCall *c", "c", "scopeChecks")
    bodies += observed(function(look, "static int ActorLookFence("), "ActorLookFence",
                       "void *context", "context", "fences", "F")
    for name in ("ActorLookPreparePose", "ActorLookPrepareQuery", "ActorLookTagWorld", "ActorLookTagMatrix",
                 "ActorLookBegin", "ActorEyeSnapshots", "ActorEyeInvoke"):
        if name == "ActorEyeInvoke" and "static int ActorEyeMatrixOrigin(" in look:
            bodies += function(look, "static int ActorEyeMatrixOrigin(")
        bodies += function(look, f"static int {name}(")
    tag_paths = (HOST / "g_cod1_actor_face_tags.inc", HOST / "g_cod1_turret_actor_tags.inc",
                 HOST / "g_cod1_actor_unmounted_tags.inc")
    world = "".join(function(path.read_text(encoding="utf-8"), signature)
                    for path, signature in zip(tag_paths, (
                        "int G_Cod1ActorFaceTagWorld(", "int G_Cod1TurretActorTagWorld(",
                        "int G_Cod1ActorUnmountedTagWorld(")))
    fragments = {"actor_eye_layout.inc": base.includes(layout, generic_path) + base.includes(look_layout, look_path),
                 "actor_eye_goals.inc": goals, "actor_eye_functions.inc": bodies,
                 "actor_eye_world.inc": world}
    for name, text in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(text)
    paths = (look_path, goal_path, generic_path, *tag_paths,
             ROOT / "src/qcommon/cod1_actor_tags14.h", ROOT / "src/qcommon/cod1_dobj_bone_query.h",
             ROOT / "tools/tests/actor_eye_query_test.c", Path(__file__))
    manifest = {"timing": timing, "sources": [
        {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        for path in paths]}
    with (directory / "actor-eye-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
        destination.write("\n")
    command[command.index(str(ROOT / "tools/tests/actor_float_query_test.c"))] = str(ROOT / "tools/tests/actor_eye_query_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-eye-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-float-query.exe"))] = "/Fe:" + str(directory / "actor-eye-query.exe")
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
    with tempfile.TemporaryDirectory(prefix="actor-eye-query-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        from actor_pose_read_fixture import install_unborrowed
        command = build_command(directory, options.timing)
        install_unborrowed(directory, eye_query=True)
        subprocess.run(command, cwd=directory, check=True)
        if not options.build_only:
            subprocess.run([directory / "actor-eye-query.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

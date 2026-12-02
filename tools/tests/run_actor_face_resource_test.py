"""Replay exact FACE resource acquisition under real Current/Fence guards.

Original Foley model/parts bytes live only in the accepted private-resource
context. FS, readiness, clock selection and external Current are fixtures;
no pose sampling, complete public tag entry or Session/VM executes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import run_actor_face_owner_test as base
from native_game_resource_suites import prepare_resources, validate_main
from run_native_game_runtime import measure, windows_api, require_x86

ROOT, HOST = base.ROOT, base.HOST


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    owner_path = ROOT / "tools/tests/actor_face_owner_test.c"
    owner = owner_path.read_text(encoding="utf-8")
    anchor = "int main(int argc, char **argv)"
    if owner.count(anchor) != 1:
        raise ValueError("Face owner fixture main changed")
    owner = owner.replace(anchor, "int ActorFaceOwnerFixtureMain(int argc, char **argv)")
    # The copied fixture retains its original relative Float include.
    owner = owner.replace('#include "actor_float_query_test.c"', '#include "' +
                          str(owner_path.with_name("actor_float_query_test.c")).replace("\\", "/") + '"')
    # Float temporarily replaces/undefines malloc/free for its own query.
    # Install our observers after that include and before actual DObj headers.
    owner = owner.replace('#undef main\n#include "actor_eye_layout.inc"',
                          '#undef main\n#define malloc FRMalloc\n#define free FRFree\n#include "actor_eye_layout.inc"')
    face_path = HOST / "g_cod1_actor_face_tags.inc"
    face = face_path.read_text(encoding="utf-8")
    entry = base.base.function(face, "int G_Cod1ActorFaceTagMatrix(")
    cleanup = entry[entry.index("done:\n") + len("done:\n"):entry.index(" return ok;")]
    cleanup = "static void FaceResourceUnwind(C1FActorTagCall *c){unsigned i;\n" + cleanup + "}\n"
    witness_path = ROOT / "tools/tests/dobj_bone_query_test.c"
    witness = witness_path.read_text(encoding="utf-8")
    start = witness.index("typedef struct {\n    unsigned magic,tick,slot,generation,kind,models,bone,bones;")
    end = witness.index("} WitnessPrefix;", start) + len("} WitnessPrefix;")
    fragments = {"face_resource_owner_fixture.inc": owner,
                 "face_resource_witness.inc": witness[start:end] + "\n",
                 "face_resource_reset.inc": base.base.function(face, "static void ActorFaceTagReset("),
                 "face_resource_read.inc": base.base.function(face, "static void *ActorFaceTagRead("),
                 "face_resource_resource.inc": base.base.function(face, "static C1FActorTagResource *ActorFaceTagResource("),
                 "face_resource_unwind.inc": cleanup}
    for name, body in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(body)
    sources = (owner_path, face_path, witness_path, ROOT / "tools/tests/actor_face_resource_test.c", Path(__file__))
    with (directory / "actor-face-resource-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump({"timing": timing, "scope": __doc__, "sources": [
            {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            for path in sources]}, destination, indent=2)
        destination.write("\n")
    command[command.index(str(owner_path))] = str(ROOT / "tools/tests/actor_face_resource_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-face-resource-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-face-owner.exe"))] = "/Fe:" + str(directory / "actor-face-resource.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, help="original Main with PK3")
    parser.add_argument("--build-dir", type=Path, help="new or empty retained directory")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--timing", action="store_true")
    options = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if options.build_only and not options.build_dir:
        parser.error("--build-only requires --build-dir")
    if not options.build_only and not options.main:
        parser.error("functional execution requires --main")
    if options.main:
        try: options.main = validate_main(options.main)
        except ValueError as error: parser.error(str(error))
    with tempfile.TemporaryDirectory(prefix="actor-face-resource-build-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        if options.main:
            install = options.main.parent if options.main.name.lower() == "main" else options.main
            if directory == install or directory.is_relative_to(install):
                parser.error("build directory must stay outside the original installation")
        directory.mkdir(parents=True, exist_ok=True)
        report = {"status": "running", "steps": [], "resource_inputs": []}
        api = windows_api()
        try:
            command = build_command(directory, options.timing)
            compiled = measure(command, directory, "compile", api)
            report["steps"].append(compiled)
            if compiled["exit_code"]: raise RuntimeError("Compilation failed; see retained compiler logs")
            exe = directory / "actor-face-resource.exe"
            require_x86(exe)
            report["binary_sha256"] = hashlib.sha256(exe.read_bytes()).hexdigest()
            deps = directory / "actor-face-resource-includes.json"
            json.loads(deps.read_text(encoding="utf-8-sig"))
            report["dependencies_sha256"] = hashlib.sha256(deps.read_bytes()).hexdigest()
            if not options.build_only:
                with prepare_resources("actor-face-resource", options.main, exe, directory, report, measure, api) as resources:
                    result = measure([str(exe)], directory, "functional", api, cwd=resources["cwd"])
                    report["steps"].append(result)
                    text = Path(result["stdout"]).read_text(encoding="utf-8")
                    if result["exit_code"] or "PASS actor face resource" not in text:
                        raise RuntimeError("Face resource replay failed; see retained functional logs")
            report["status"] = "passed"
        except BaseException as error:
            report["status"] = "failed"
            report["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            (directory / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"PASS {directory / 'report.json'}")


if __name__ == "__main__": main()

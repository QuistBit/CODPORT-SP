"""Build real Generic/Turret storage predicates over decoded synthetic clips.

No original resources or resource admission/VM/provider chain runs. Nested
storage subtrees are controlled range leaves; all retained layouts, range
predicates, body packing, clone storage and selected reset bodies are real.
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

ROOT, HOST = base.ROOT, base.HOST


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    paths = {name: HOST / name for name in (
        "g_cod1_turret_animation_bank.inc", "g_cod1_turret_host.inc", "g_cod1_actor_generic_host.inc",
        "g_cod1_actor_xanim.inc", "g_cod1_actor_notify_names.inc", "g_cod1_actor_clone_storage45.h")}
    sources = {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    bank = sources["g_cod1_turret_animation_bank.inc"]
    generic = sources["g_cod1_actor_generic_host.inc"]
    xanim = sources["g_cod1_actor_xanim.inc"]
    turret = sources["g_cod1_turret_host.inc"]
    layout = base.includes(bank[:bank.index("static int TurretClipRange(")], paths["g_cod1_turret_animation_bank.inc"])
    layout += base.includes(generic[:generic.index('#include "g_cod1_actor_notify_names.inc"')], paths["g_cod1_actor_generic_host.inc"])
    layout += '#include "' + str(paths["g_cod1_actor_clone_storage45.h"]).replace("\\", "/") + '"\n'
    start = generic.index("static C1GARecord cod1GenericActors[")
    layout += base.includes(generic[start:generic.index('#include "g_cod1_actor_xanim.inc"', start)], paths["g_cod1_actor_generic_host.inc"])
    layout += base.includes(xanim[:xanim.index("static void ActorXAnimRetire(")], paths["g_cod1_actor_xanim.inc"])
    layout += "static TurretClipExtent cod1GenericClipExtent;\n"
    turret_layout = turret[:turret.index("static int TurretStoragePrivate(")]
    turret_layout = turret_layout.replace('#include "g_cod1_turret_animation_bank.inc"', "")
    layout += base.includes(turret_layout, paths["g_cod1_turret_host.inc"])
    names = sources["g_cod1_actor_notify_names.inc"]
    layout += names[names.index("static const char actorGenericEmptyName"):names.index("static unsigned ActorGenericNameAt(")]
    fragments = {"resource_storage_layout.inc": layout,
                 "resource_storage_clone_reset.inc": function(xanim, "static void ActorXAnimRetire(") + function(generic, "static void ActorGenericReset("),
                 "resource_storage_bank_reset.inc": function(bank, "static void TurretBankReset("),
                 "resource_storage_pack.inc": function(bank, "static void *TurretCopyTrack(") + function(bank, "static void TurretPackDecodedBody(")}
    functions = (("clip_range", bank, "static int TurretClipRange("),
                 ("body_ranges", bank, "static int TurretBodyRanges("),
                 ("bank_data", bank, "static int TurretBankData("),
                 ("bank_private", bank, "static int TurretBankPrivate("),
                 ("names", names, "static int ActorGenericNamesPrivate("),
                 ("xanim", xanim, "static int ActorXAnimStoragePrivate("),
                 ("generic_ranges", generic, "static int ActorGenericClipRanges("),
                 ("generic_private", generic, "static int ActorGenericPrivate("),
                 ("turret_private", turret, "static int TurretStoragePrivate("))
    fragments.update({f"resource_storage_{name}.inc": function(source, signature) for name, source, signature in functions})
    for name, body in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(body)
    provenance = [*paths.values(), ROOT / "src/game/bg_cod1_turret_resources.h",
                  ROOT / "tools/tests/actor_resource_storage_test.c", Path(__file__)]
    with (directory / "actor-resource-storage-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump({"timing": timing, "scope": __doc__, "sources": [
            {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            for path in provenance]}, destination, indent=2)
        destination.write("\n")
    command[command.index(str(ROOT / "tools/tests/actor_float_query_test.c"))] = str(ROOT / "tools/tests/actor_resource_storage_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-resource-storage-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-float-query.exe"))] = "/Fe:" + str(directory / "actor-resource-storage.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="retain a build in a new or empty directory")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--timing", action="store_true")
    args = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if args.build_only and not args.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="actor-resource-storage-") as temporary:
        directory = (args.build_dir or Path(temporary)).resolve()
        if args.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        subprocess.run(build_command(directory, args.timing), cwd=directory, check=True)
        if not args.build_only:
            subprocess.run([directory / "actor-resource-storage.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

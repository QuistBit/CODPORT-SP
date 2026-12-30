"""Build the production GAME float query and census with controlled host services.

Run in an MSVC x86 environment. Retained builds support a functional run and
`actor-float-query.exe benchmark ITERATIONS ACTIVE_SENTIENTS [enemy|path|motion]`.
The timing build removes observation counters and allocation poisoning.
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


ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"


def function(source, signature):
    begin = source.index(signature)
    end = source.index("\n}", begin) + 2
    return source[begin:end] + "\n"


def includes(source, origin):
    return re.sub(r'^#include "([^"]+)"',
                  lambda match: '#include "' + str((origin.parent / match[1]).resolve()).replace("\\", "/") + '"',
                  source, flags=re.MULTILINE)


def build_command(directory, timing=False):
    """Prepare exact production fragments and return the MSVC compile command."""
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    registry_path = HOST / "g_cod1_actor_registry.inc"
    registry = registry_path.read_text(encoding="utf-8")
    entity_path = HOST / "g_cod1_entity_host.c"
    entity = entity_path.read_text(encoding="utf-8")
    layout = registry[:registry.index("static cod1ActorCriticalState_t ActorStateQueueKernel(")]
    sentient = registry.index("typedef struct {\n    int32_t activation;", registry.index("static void ActorStateQueueCommit("))
    layout += registry[sentient:registry.index("static int ActorSpatialUnlinkLease(")]
    bodies = "".join(function(registry, signature) for signature in (
        "static int ActorRefEqual(", "static inline int ActorOverlap(",
        "static int ActorMapAvailable(", "static int ActorLeaseRecordsValid(",
        "static int ActorLeaseValid(", "int G_Cod1ActorCollectReservations("))
    bodies += "".join(function(entity, signature) for signature in (
        "static void EntityError(", "uint64_t G_Cod1EntityMapEpoch(",
        "int G_Cod1EntitySameAllocation(", "int G_Cod1EntityCapture(",
        "static int EntityCollectionContext(", "int G_Cod1EntityCollectionReady("))
    math_path = ROOT / "src/game/q_math.c"
    bodies += function(math_path.read_text(encoding="utf-8"), "vec_t VectorLengthSquared(")
    # EntityError and identity services are declared by the harness before the
    # copied registry functions. Function bodies and record layouts stay exact.
    float_path = HOST / "g_cod1_actor_float.inc"
    float_source = float_path.read_text(encoding="utf-8")
    fence = function(float_source, "static int r243_actor_float_game_fence(")
    observed_fence = ("#define r243_actor_float_game_fence ProductionFloatFence\n" + fence +
                      "#undef r243_actor_float_game_fence\n" +
                      "static int r243_actor_float_game_fence(void *opaque) {\n"
                      "    COUNT(fences, 1); Mark('F'); return ProductionFloatFence(opaque);\n}\n")
    float_source = float_source.replace(fence, observed_fence, 1)
    fragments = {"actor_float_layout.inc": includes(layout, registry_path),
                 "actor_float_core.inc": bodies,
                 "actor_float_query.inc": includes(float_source, float_path)}
    for name, text in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination:
            destination.write(text)
    paths = (registry_path, entity_path, float_path, math_path, HOST / "g_cod1_ai_array_host.inc",
             ROOT / "tools/tests/actor_float_query_test.c", Path(__file__))
    manifest = {"timing": timing, "sources": [
        {"path": str(path.relative_to(ROOT)),
         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]}
    with (directory / "actor-float-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
        destination.write("\n")
    command = [shutil.which("cl") or "cl", "/nologo", "/std:c11", "/O2", "/Ob2", "/Oy-",
               "/MT", "/Gy", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
               "/DCOD1_GSC_TEST_WIP=1", "/Isrc/game", "/I" + str(ROOT / "src/game"),
               "/I" + str(directory), str(ROOT / "tools/tests/actor_float_query_test.c"),
               "/sourceDependencies", str(directory / "actor-float-includes.json"),
               "/Fe:" + str(directory / "actor-float-query.exe"),
               "/link", "/OPT:REF", "/STACK:8388608"]
    if timing:
        command.insert(1, "/DACTOR_FLOAT_QUERY_TIMING=1")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="retain a build in a new or empty directory")
    parser.add_argument("--build-only", action="store_true", help="compile without running the functional cases")
    parser.add_argument("--timing", action="store_true", help="compile without counters and malloc poison")
    options = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if options.build_only and not options.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="actor-float-query-") as temporary:
        directory = (options.build_dir or Path(temporary)).resolve()
        if options.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        command = build_command(directory, options.timing)
        subprocess.run(command, cwd=directory, check=True)
        if not options.build_only:
            subprocess.run([directory / "actor-float-query.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()

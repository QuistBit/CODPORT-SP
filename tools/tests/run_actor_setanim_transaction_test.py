"""Build the real typed SETANIM Invoke/transaction over original ATR topology.

Whole GAME records, clone/XAnim and command bodies are retained. Current,
controller, resource readiness and frame/provider admission are fixtures;
this component does not execute VM marshalling or a GAME server tick.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

import run_actor_eye_query_test as base
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure, windows_api, require_x86

ROOT, HOST = base.ROOT, base.HOST


def build_command(directory, timing=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    paths = {name: HOST / name for name in ("g_cod1_actor_generic_host.inc", "g_cod1_actor_xanim.inc",
        "g_cod1_turret_animation_bank.inc", "g_cod1_turret_host.inc", "g_cod1_actor_locomotion_resources.inc",
        "g_cod1_actor_named_notify.inc", "g_cod1_actor_notify_names.inc")}
    text = {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    generic = text["g_cod1_actor_generic_host.inc"]
    bank = text["g_cod1_turret_animation_bank.inc"]
    turret = text["g_cod1_turret_host.inc"]
    loco = text["g_cod1_actor_locomotion_resources.inc"]
    layout = base.base.includes(bank[:bank.index("static int TurretClipRange(")], paths["g_cod1_turret_animation_bank.inc"])
    layout += base.base.includes(generic[:generic.index('#include "g_cod1_actor_notify_names.inc"')], paths["g_cod1_actor_generic_host.inc"])
    layout += '#include "' + str(HOST / "g_cod1_actor_clone_storage45.h").replace("\\", "/") + '"\n'
    start = generic.index("static C1GARecord cod1GenericActors[")
    layout += base.base.includes(generic[start:generic.index('#include "g_cod1_actor_xanim.inc"', start)], paths["g_cod1_actor_generic_host.inc"])
    layout += "static TurretClipExtent cod1GenericClipExtent;\n"
    turret = turret[:turret.index("static int TurretStoragePrivate(")].replace('#include "g_cod1_turret_animation_bank.inc"', "")
    layout += base.base.includes(turret, paths["g_cod1_turret_host.inc"])
    layout += base.base.includes(loco[:loco.index("static void ActorLocomotionFree(")], paths["g_cod1_actor_locomotion_resources.inc"])
    xanim = text["g_cod1_actor_xanim.inc"]
    xanim = xanim.replace("static C1ActorXAnim *ActorXAnimAcquire(", "static C1ActorXAnim *SAOriginalAcquire(", 1)
    xanim = xanim.replace("static void ActorXAnimRetire(", "static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *);\nstatic void ActorXAnimRetire(", 1)
    fragments = {"setanim_layout.inc": layout,
        "setanim_xanim.inc": base.base.includes(xanim, paths["g_cod1_actor_xanim.inc"]),
        "setanim_names.inc": text["g_cod1_actor_notify_names.inc"],
        "setanim_named.inc": text["g_cod1_actor_named_notify.inc"].split("static int ActorGenericNotifyOwnerCurrent(")[0]}
    generic_functions = ("ActorGenericDt", "ActorGenericBuild", "ActorGenericFresh", "ActorGenericOrdinal",
        "ActorGenericShuffleIndex", "ActorGenericMGMap", "ActorDismountTrees", "ActorGenericPrivate",
        "ActorGenericActiveAssets", "ActorXAnimFinishSpecialized", "ActorGenericTransactionCore",
        "ActorGenericTransaction", "ActorGenericBinding", "ActorIndependentIdleLook", "ActorIndependentNamedKnob",
        "ActorIndependentNamedSet", "ActorGenericMutate", "ActorGenericInvoke", "ActorGenericReset")
    for name in generic_functions:
        signature = ("static unsigned " if name == "ActorGenericOrdinal" else "static void " if name == "ActorGenericReset" else "static int ") + name + "("
        if name == "ActorGenericMutate": signature += "C1GARecord *stage,void *user)"
        fragments[f"setanim_{name}.inc"] = base.function(generic, signature)
    for name in ("ActorLocomotionFourInactive", "ActorLocomotionClosureView", "ActorLocomotionClosure",
                 "ActorSpecializedSetCanStage", "ActorSpecializedSetCurrent", "ActorXAnimStageSpecializedSet",
                 "ActorLocomotionCommandClosure", "ActorLocomotionMutate"):
        fragments[f"setanim_{name}.inc"] = base.function(loco, "static int " + name + "(")
    for name, body in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination: destination.write(body)
    sources = [*paths.values(), ROOT / "tools/tests/actor_setanim_transaction_test.c", Path(__file__)]
    with (directory / "actor-setanim-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump({"timing": timing, "scope": __doc__, "sources": [{"path": str(p.relative_to(ROOT)),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources]}, destination, indent=2)
    command[command.index(str(ROOT / "tools/tests/actor_eye_query_test.c"))] = str(ROOT / "tools/tests/actor_setanim_transaction_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-setanim-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-eye-query.exe"))] = "/Fe:" + str(directory / "actor-setanim-transaction.exe")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path)
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--timing", action="store_true")
    args = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if args.build_only and not args.build_dir: parser.error("--build-only requires --build-dir")
    if not args.build_only and not args.main: parser.error("functional execution requires --main")
    with tempfile.TemporaryDirectory(prefix="actor-setanim-build-") as temporary:
        directory = (args.build_dir or Path(temporary)).resolve()
        if args.build_dir and directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        if args.main:
            args.main = args.main.resolve()
            installation = args.main.parent if args.main.name.lower() == "main" else args.main
            if directory == installation or directory.is_relative_to(installation): parser.error("build directory is inside original installation")
        directory.mkdir(parents=True, exist_ok=True)
        report = {"status": "running", "steps": [], "resource_inputs": []}; api = windows_api()
        try:
            compiled = measure(build_command(directory, args.timing), directory, "compile", api); report["steps"].append(compiled)
            if compiled["exit_code"]: raise RuntimeError("Compilation failed; see retained compiler logs")
            exe = directory / "actor-setanim-transaction.exe"; require_x86(exe)
            report["binary_sha256"] = hashlib.sha256(exe.read_bytes()).hexdigest()
            dependencies = directory / "actor-setanim-includes.json"
            json.loads(dependencies.read_text(encoding="utf-8-sig")); report["dependencies_sha256"] = hashlib.sha256(dependencies.read_bytes()).hexdigest()
            if not args.build_only:
                with prepare_setanim_assets(args.main, directory, report) as cwd:
                    result = measure([str(exe)], directory, "functional", api, cwd=cwd); report["steps"].append(result)
                    if result["exit_code"] or "PASS actor setanim transaction" not in Path(result["stdout"]).read_text(encoding="utf-8"):
                        raise RuntimeError("SETANIM replay failed; see retained functional logs")
            report["status"] = "passed"
        except BaseException as error:
            report.update(status="failed", error=f"{type(error).__name__}: {error}"); raise
        finally: (directory / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"PASS {directory / 'report.json'}")


if __name__ == "__main__": main()

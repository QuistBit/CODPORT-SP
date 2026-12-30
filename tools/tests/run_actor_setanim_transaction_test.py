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
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT, HOST = base.ROOT, base.HOST


def build_command(directory, timing=False, profiling=False, asan=False, detail=False, standalone=False):
    if profiling and not timing:
        raise ValueError("profiling requires timing=True (operation counters disabled)")
    if detail and not (profiling and timing):
        raise ValueError("detail requires profiling=True and timing=True")
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    # Rename only the pre-existing observer wrapper; the production body under
    # Production_ActorGoalBuffers remains byte-for-byte unchanged.
    goal_path = directory / "actor_eye_goals.inc"
    goals = goal_path.read_text(encoding="utf-8")
    wrapper = "static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t bytes,char *error,size_t size) { EYECOUNT(bufferChecks, 1); return Production_ActorGoalBuffers(p,n,out,bytes,error,size); }"
    if goals.count(wrapper) != 1:
        raise ValueError("GoalBuffers observer anchor changed")
    renamed_wrapper = wrapper.replace("int ActorGoalBuffers(", "int SAObservedGoalBuffers(")
    goals = goals.replace(wrapper, renamed_wrapper)
    if goals.replace(renamed_wrapper, wrapper) != goal_path.read_text(encoding="utf-8"):
        raise ValueError("GoalBuffers observer reverse proof failed")
    goal_path.write_text(goals, encoding="utf-8")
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
    original_xanim = xanim = text["g_cod1_actor_xanim.inc"]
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
    original_functions = {name: body for name, body in fragments.items() if name.startswith("setanim_Actor")}
    core_name = "setanim_ActorGenericTransactionCore.inc"
    original_core = fragments[core_name]
    replacements = []
    request = " owner=*ref;memset(&stage,0,sizeof(stage));copy=malloc(bytes);if(!copy)return 0;memcpy(copy,borrowed,bytes);"
    replacements.append((request, " SAP_ENTER(SAP_REQUEST);\n" + request.replace("return 0;", "return SAP_RETURN(SAP_REQUEST,0);") + "\n SAP_LEAVE(SAP_REQUEST);", 1))
    actor = ' actorCopy=malloc(sizeof(*actorCopy));entityCopy=malloc(sizeof(*entityCopy));if(!actorCopy||!entityCopy){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}'
    copies = " memcpy(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy));memcpy(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy));"
    replacements.append((actor + "\n" + copies, " SAP_ENTER(SAP_ACTOR_ENTITY);\n" + actor.replace("goto done;", "SAP_LEAVE(SAP_ACTOR_ENTITY);goto done;") + "\n" + copies + "\n SAP_LEAVE(SAP_ACTOR_ENTITY);", 1))
    replacements.append(("current(ctx)", "SAP_CURRENT_CALL(current,ctx)", 2))
    instrumented = original_core
    for before, after, count in replacements:
        if instrumented.count(before) != count:
            raise ValueError(f"Core profiling anchor changed: expected {count}: {before}")
        instrumented = instrumented.replace(before, after)
    if detail:
        def detail_anchor(before, after):
            nonlocal instrumented
            if instrumented.count(before) != 1:
                raise ValueError("Core detail anchor changed: " + before)
            replacements.append((before, after, 1))
            instrumented = instrumented.replace(before, after)

        # Preserve every original short-circuit and goto. New phase frames are
        # closed before any original jump leaves their exact source span.
        start = instrumented.index(" if(!ActorGoalLease(&owner,&lease))")
        end = instrumented.index(" if(!ActorGenericMGMap(map))", start)
        span = instrumented[start:end]
        detail_anchor(span, " SAD_ENTER(SAD_FENCE);\n" + span.replace("goto done;", "SAD_LEAVE(SAD_FENCE);goto done;") + " SAD_LEAVE(SAD_FENCE);\n")
        start = instrumented.index(" if(!ActorGenericMGMap(map))")
        end = instrumented.index(" /* A specialized provider", start)
        span = instrumented[start:end]
        detail_anchor(span, " SAD_ENTER(SAD_MG_PREPARE);\n" + span.replace("goto done;", "SAD_LEAVE(SAD_MG_PREPARE);goto done;") + " SAD_LEAVE(SAD_MG_PREPARE);\n")
        start = instrumented.index("currentFence:\n")
        end = instrumented.index(" if(command.direct){", start)
        span = instrumented[start:end]
        detail_anchor(span, span.replace("currentFence:\n", "currentFence:\n SAD_ENTER(SAD_FENCE);\n").replace("goto done;", "SAD_LEAVE(SAD_FENCE);goto done;") + " SAD_LEAVE(SAD_FENCE);\n")
        start = instrumented.index("  for(t=0;t<2;t++)for(j=0;j<25;j++){", instrumented.index(" if(command.direct){"))
        end = instrumented.index("  if(command.specialized)", start)
        span = instrumented[start:end]
        guard = "if(row&&memcmp(&row->server,old->nodes+n,sizeof(row->server)))goto done;"
        if span.count(guard) != 1 or span.count("goto done;") != 1:
            raise ValueError("MG row guard detail refusal anchor changed")
        detail_anchor(span, "  SAD_ENTER(SAD_MG_ROWS);\n" + span.replace(guard, guard.replace("goto done;", "{SAD_LEAVE(SAD_MG_ROWS);goto done;}")) + "  SAD_LEAVE(SAD_MG_ROWS);\n")
        detail_anchor("done:cod1GenericOperation.command=", "done:SAD_ENTER(SAD_CLEANUP);cod1GenericOperation.command=")
        detail_anchor("cod1GenericOperation.busy=0;return ok;", "cod1GenericOperation.busy=0;SAD_LEAVE(SAD_CLEANUP);return ok;")
    stripped = instrumented
    for before, after, count in reversed(replacements):
        if stripped.count(after) != count:
            raise ValueError("Core profiling reverse anchor mismatch")
        stripped = stripped.replace(after, before)
    if stripped != original_core:
        raise ValueError("Core profiling reverse body is not exactly production")
    fragments[core_name] = instrumented
    if standalone:
        # This fixture does not export the Look functions supplied by its consumers.
        look_path = HOST / "g_cod1_actor_look_host.inc"
        look = look_path.read_text(encoding="utf-8")
        start = look.index("static int ActorLookBinding(")
        end = base.function(look, "static int ActorLookCommandPreservesNamed(")
        bundle = look[start:look.index(end, start) + len(end)]
        for name in ("ActorLookBinding", "ActorLookApply", "ActorLookStateOnlyProposal",
                     "ActorLookNodeCommandProposal", "ActorLookCommandPreservesNamed"):
            signature = "static int " + name + "("
            if bundle.count(signature) != 1 or base.function(bundle, signature) != base.function(look, signature):
                raise ValueError("Look body extraction changed: " + name)
        fragments["setanim_look.inc"] = bundle
        command.insert(1, "/DSETANIM_STANDALONE_LOOK=1")
    for name, body in fragments.items():
        with (directory / name).open("x", encoding="utf-8") as destination: destination.write(body)
    command[command.index(str(ROOT / "tools/tests/actor_eye_query_test.c"))] = str(ROOT / "tools/tests/actor_setanim_transaction_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-setanim-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-eye-query.exe"))] = "/Fe:" + str(directory / "actor-setanim-transaction.exe")
    if profiling:
        command.insert(1, "/DSETANIM_PROFILE_ENABLED=1")
    if detail:
        command.insert(1, "/DSETANIM_DETAIL_ENABLED=1")
    if asan:
        command = ["/Od" if flag == "/O2" else flag for flag in command]
        command[1:1] = ["/fsanitize=address", "/Zi"]
    digest = lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
    sources = [*paths.values(), ROOT / "tools/tests/actor_setanim_transaction_test.c",
               ROOT / "tools/tests/actor_setanim_profile.h", Path(__file__)]
    if standalone: sources.extend((look_path, ROOT / "src/game/bg_cod1_actor_look14.h"))
    compiler = Path(shutil.which(command[0]) or command[0])
    identity = {"configuration": "profiled" if profiling else "quiet" if timing else "counted",
        "sources": [{"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],
        "fragments": [{"path": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(directory.glob("*.inc"))],
        "command": command, "compiler": {"path": str(compiler), "sha256": hashlib.sha256(compiler.read_bytes()).hexdigest()},
        "target_arch": os.environ.get("VSCMD_ARG_TGT_ARCH"), "asan": bool(asan), "detail": bool(detail),
        "source_tree": git_output("rev-parse", "HEAD:src"),
        "tracked_diff_sha256": hashlib.sha256(git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest()}
    build_id = digest(json.dumps(identity, sort_keys=True))
    (directory / "setanim_profile_build.inc").write_text(f'#define SETANIM_PROFILE_BUILD_ID "{build_id}"\n#define SETANIM_PROFILE_CONFIGURATION "{identity["configuration"]}"\n', encoding="utf-8")
    stripped_xanim = xanim.replace("static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *);\n", "", 1).replace("static C1ActorXAnim *SAOriginalAcquire(", "static C1ActorXAnim *ActorXAnimAcquire(", 1)
    if stripped_xanim != original_xanim:
        raise ValueError("XAnim observer reverse body is not exactly production")
    proofs = {name: {"source_sha256": digest(body), "generated_sha256": digest(fragments[name]),
                    "stripped_sha256": digest(stripped if name == core_name else fragments[name]),
                    "exact_match": (stripped if name == core_name else fragments[name]) == body}
              for name, body in original_functions.items()}
    proofs["setanim_xanim.inc"] = {"source_sha256": digest(original_xanim),
        "generated_sha256": digest(fragments["setanim_xanim.inc"]), "stripped_sha256": digest(stripped_xanim),
        "exact_match": stripped_xanim == original_xanim,
        "normalization": "absolute #include paths; single Acquire definition alias and forward declaration"}
    if not all(proof["exact_match"] for proof in proofs.values()):
        raise ValueError("Extracted function body proof failed")
    manifest = {"timing": timing, "profiling": profiling, "scope": __doc__, "build_id": build_id, **identity,
        "body_proofs": proofs, "all_body_matches": True,
        "core_body_proof": {"source_sha256": digest(original_core), "generated_sha256": digest(instrumented),
            "stripped_sha256": digest(stripped), "exact_match": stripped == original_core,
            "anchors": [{"source": before, "generated": after, "matches": count} for before, after, count in replacements]},
        "goal_observer_reverse_proof": True,
        "qpc_reads_formula": "4 * sum(top.entry_counts.values()) + 4 * sum(detail.entry_counts[phase] for phase not in ('entry_dispatch', 'bookkeeping'))" if detail else "4 * sum(entry_counts.values())",
        "body_hash_normalization": "UTF-8 universal-newline text; raw source and generated file hashes are separate"}
    with (directory / "actor-setanim-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path)
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--timing", action="store_true")
    parser.add_argument("--profiling", action="store_true", help="sampled profiling with operation counters disabled")
    parser.add_argument("--asan", action="store_true", help="MSVC AddressSanitizer, debug symbols and /Od")
    parser.add_argument("--detail", action="store_true", help="partition sampled other into source phases; implies --profiling")
    args = parser.parse_args()
    if args.detail: args.profiling = True
    if args.profiling: args.timing = True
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
            compiled = measure(build_command(directory, args.timing, args.profiling, args.asan, args.detail, standalone=True), directory, "compile", api); report["steps"].append(compiled)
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

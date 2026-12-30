"""Build Training or the campaign profile from an x86 MSVC developer command prompt."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(tool, arguments, directory, label):
    response = directory / (label + ".rsp")
    response.write_bytes(b"\xff\xfe" + subprocess.list2cmdline(arguments).encode("utf-16-le"))
    print(f"{directory.name}: {label}", flush=True)
    with (directory / (label + ".log")).open("wb") as log:
        result = subprocess.run([tool, "@" + str(response)], cwd=directory,
                                stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(f"{tool} failed. See {log.name}")


def stage_actor_profile(inputs, targets, hot=False, trace_memory=True, campaign_route=False, campaign_live=False,
                        campaign_flow=False):
    """Add probes after selecting the campaign sources, before header revisions."""
    tools = ROOT / "tools/actor_benchmark"
    overlay = inputs / "actor-profile"
    # Instrument the same bytes as the staged campaign, even if a checkout
    # changes while this separate build is running.
    command = [sys.executable, "-B", str(tools / "instrument.py"),
               "--root", str(inputs), "--out", str(overlay)]
    if hot:
        command.append("--hot")
    if not trace_memory:
        command.append("--no-memory")
    if campaign_route:
        command.append("--campaign-route")
    if campaign_live:
        command.append("--campaign-live")
    if campaign_flow:
        command.append("--campaign-flow")
    subprocess.run(command, check=True)
    shutil.copytree(overlay / "src", inputs / "src", dirs_exist_ok=True)

    # Keep the generated table private to this TU. The static renderer links
    # to the EXE. Only GAME and CGAME need the forwarding implementation.
    source = "actor-profile/c1perf.c"
    shutil.copyfile(tools / "c1perf.c", inputs / source)
    for name, anchor in (("wolf", "src/qcommon/common.c"),
                         ("game", "src/game/gsc_host/g_cod1_entity_host.c"),
                         ("cgame", "src/cgame/cg_view.c")):
        target = targets[name]
        group = next(g for g in target["compile"] if anchor in g["sources"])
        flags = group["flags"] + ["/Isrc/qcommon"]
        if name != "wolf":
            flags.append("/DC1PERF_MODULE=1")
        target["compile"].append({"flags": flags, "sources": [source]})
        target["objects"].append(source)
    return overlay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build")
    parser.add_argument("--campaign", action="store_true",
                        help="Add the campaign launchers, benchmark map and optional instrumentation.")
    parser.add_argument("--actor-profile", action="store_true",
                        help="Instrument a --campaign build for the actor benchmark.")
    parser.add_argument("--voice-trace", action="store_true",
                        help="Log finite voice admission and cancellations in --campaign.")
    parser.add_argument("--campaign-route", action="store_true",
                        help="Include local campaign command capture and replay in --actor-profile.")
    parser.add_argument("--campaign-flow", action="store_true",
                        help="Check GSC statement order and Actor drops on closed --campaign-route ticks.")
    parser.add_argument("--campaign-live", action="store_true",
                        help="Measure Actor population and state on closed --campaign-route ticks.")
    parser.add_argument("--actor-telemetry", action="store_true",
                        help="Measure local frame, catch-up, logging and swap intervals in an experimental --campaign build.")
    parser.add_argument("--actor-fields", action="store_true",
                        help="Use the indexed Actor field classifier in the campaign GAME module.")
    parser.add_argument("--actor-face-batch", action="store_true",
                        help="Use owner-bound animation event batches in the campaign GAME module.")
    parser.add_argument("--actor-hot", action="store_true",
                        help="Include high frequency probes in --actor-profile.")
    parser.add_argument("--actor-no-memory", action="store_true",
                        help="Omit explicit memory probes in --actor-profile.")
    parser.add_argument("--game-pgd", type=Path,
                        help="Use an existing compatible MSVC GAME profile for the final /LTCG link.")
    parser.add_argument("--openal", type=Path,
                        help="Copy an x86 OpenAL Soft DLL to bin/soft_oal.dll for the launcher.")
    args = parser.parse_args()
    if args.voice_trace and not args.campaign:
        parser.error("--voice-trace requires --campaign")
    if args.actor_telemetry and not args.campaign:
        parser.error("--actor-telemetry requires --campaign")
    if args.actor_fields and not args.campaign:
        parser.error("--actor-fields requires --campaign")
    if args.actor_face_batch and not args.campaign:
        parser.error("--actor-face-batch requires --campaign")
    if args.actor_profile and not args.campaign:
        parser.error("--actor-profile requires --campaign")
    if args.campaign_route and not args.actor_profile:
        parser.error("--campaign-route requires --campaign and --actor-profile")
    if args.campaign_flow and not args.campaign_route:
        parser.error("--campaign-flow requires --campaign-route")
    if args.campaign_live and not args.campaign_route:
        parser.error("--campaign-live requires --campaign-route")
    if (args.actor_hot or args.actor_no_memory) and not args.actor_profile:
        parser.error("--actor-hot and --actor-no-memory require --actor-profile")
    for supplied in (args.game_pgd, args.openal):
        if supplied and not supplied.is_file():
            parser.error(f"File does not exist: {supplied}")
    if os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86":
        parser.error("Run from the x86 Native Tools Command Prompt for Visual Studio.")
    for tool in ("cl.exe", "link.exe", "lib.exe"):
        if not shutil.which(tool):
            parser.error(f"{tool} is missing from PATH.")
    build = args.output.resolve()
    if build.exists() and any(build.iterdir()):
        parser.error(f"Choose an empty output directory: {build}")
    runtime = build / "bin"
    runtime.mkdir(parents=True, exist_ok=True)
    targets = json.loads((ROOT / "tools/windows-x86.json").read_text(encoding="utf-8"))
    header_sets = json.loads((ROOT / "tools/windows-headers.json").read_text(encoding="utf-8"))
    # The released modules inherited objects built against different header revisions.
    # Resolve relative includes in an isolated tree and keep the checkout untouched.
    inputs = build / "obj/inputs"
    shutil.copytree(ROOT / "src", inputs / "src", ignore=shutil.ignore_patterns(".vs"))
    menu_header = Path("main/ui/menudef.h")
    (inputs / menu_header).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / menu_header, inputs / menu_header)
    # Training is the first campaign mission. Its launcher and the full
    # package require the same ENGINE/GAME and CGAME/UI layouts, including
    # script poses, weapon events, render helpers and entity readers.
    campaign = ROOT / "tools/source-revisions/campaign"
    shutil.copytree(campaign / "src", inputs / "src", dirs_exist_ok=True)

    # Player contacts and the map actor host must compile together,
    # including any per-object changes to private headers.
    groups = targets["game"]["compile"]
    player = "src/game/g_active.c"
    legacy = next(group for group in groups if player in group["sources"])
    live = next(group for group in groups if "src/game/gsc_host/g_cod1_entity_host.c" in group["sources"])
    if legacy is not live:
        if legacy["flags"] != live["flags"]:
            parser.error("Incompatible GAME compile flags for player contacts")
        legacy["sources"].remove(player)
        live["sources"].append(player)

    overlay = None
    if args.actor_profile:
        overlay = stage_actor_profile(inputs, targets, args.actor_hot, not args.actor_no_memory,
                                      args.campaign_route, args.campaign_live, args.campaign_flow)
        print(f"Actor profile metadata: {overlay / 'profile.json'}", flush=True)

    def source(path):
        # A group reset must restore the selected profile, including when
        # switching back from a saved per-object header revision.
        # A pinned header (e.g. 118C) must be restored to the measured
        # campaign source when later groups return to their active headers.
        if overlay is not None and (overlay / path).is_file():
            return overlay / path
        if (campaign / path).is_file():
            return campaign / path
        return ROOT / path

    # All TUs that index the SP command rings must agree on their size
    # and on the offset of client_t.reliableCommands. Snapshot and VM
    # structures also travel across DLLs. A captured pre-campaign header
    # must never override the selected campaign ABI.
    shared = {"src/server/server.h", "src/client/client.h", "src/qcommon/qcommon.h",
              "src/game/cod1_precache.h", "src/game/g_cod1_gsc_test.h",
              # The sound mixer decodes packets originating in GAME/CGAME.
              # A captured validator caps owners at 1023 and rejects channel 5.
              "src/game/bg_cod1_script_sound.h", "src/game/bg_cod1_script_sound_packet.h",
              "src/game/bg_cod1_sound_notify.h",
              # Both profiles share the sort packing, late shader remap
              # and rb_surfaceTable layout across renderer groups.
              "src/renderer/tr_local.h"}
    shared.update(path.relative_to(campaign).as_posix()
                  for path in (campaign / "src").rglob("*.h"))
    active_headers = {}
    products = {}
    for name, target in targets.items():
        objdir = build / "obj" / name
        objdir.mkdir(parents=True)
        dependencies = objdir / "dependencies"
        dependencies.mkdir()
        for index, group in enumerate(target["compile"]):
            captured = header_sets[group["headers"]] if "headers" in group else {}
            headers = {k: v for k, v in captured.items() if k not in shared}
            for header in active_headers.keys() | headers.keys():
                revision = headers.get(header, header)
                if revision != active_headers.get(header, header):
                    shutil.copyfile(source(revision), inputs / header)
            active_headers = headers
            sources = [inputs / path for path in group["sources"]]
            flags = ["/I" + str(inputs / flag[2:]) if flag.startswith("/I") else flag
                     for flag in group["flags"]]
            if args.actor_telemetry and name in ("wolf", "renderer"):
                flags.append("/DCOD1_ACTOR_TELEMETRY=1")
            if args.actor_fields and name == "game":
                flags.append("/DCOD1_GSC_ACTOR_FIELDS=1")
            if args.actor_face_batch and name == "game":
                flags.append("/DCOD1_ACTOR_FACE_BATCH=1")
            if args.voice_trace and name in ("wolf", "game", "cgame"):
                flags.append("/DCOD1_VOICE_TRACE=1")
            flags.extend(["/MP2", "/sourceDependencies", str(dependencies)])
            run("cl.exe", flags + [str(path) for path in sources], objdir, f"compile-{index}")
        objects = [str(objdir / (Path(path).stem + ".obj")) for path in target["objects"]]
        library = target["output"].endswith(".lib")
        product = (objdir if library else runtime) / target["output"]
        flags = []
        for flag in target["link"]:
            if flag == "@objects":
                flags.extend(objects)
                continue
            if flag.startswith("@"):
                flag = str(products[flag[1:]])
            elif flag.startswith("/DEF:"):
                flag = "/DEF:" + str(ROOT / flag[5:])
            flags.append(flag)
        if name == "game" and args.game_pgd:
            # MSVC updates the working database during /USEPROFILE.
            profile = objdir / "training.pgd"
            shutil.copyfile(args.game_pgd, profile)
            print("GAME profile SHA-256", hashlib.sha256(profile.read_bytes()).hexdigest(), flush=True)
            flags.append("/USEPROFILE:PGD=" + str(profile))
        run("lib.exe" if library else "link.exe", flags + ["/OUT:" + str(product)],
            objdir, "link")
        products[name] = product

    main_dir = build / "profile/main"
    main_dir.mkdir(parents=True)
    shutil.copyfile(ROOT / "main/training_player.cfg", main_dir / "training_player.cfg")
    shutil.copyfile(ROOT / "packaging/windows/wolfconfig.cfg", main_dir / "wolfconfig.cfg")
    native_main_dir = build / "profile-native/main"
    native_main_dir.mkdir(parents=True)
    shutil.copyfile(ROOT / "packaging/windows/wolfconfig.cfg", native_main_dir / "wolfconfig.cfg")
    for name in ("Play-Training.cmd", "Play-Training-Single.cmd",
                 "Play-Training-Multi.cmd", "Play-Training-Native.cmd", "Play-Training.ps1", "THREADING-MODES.md"):
        shutil.copyfile(ROOT / "packaging/windows" / name, build / name)
    if args.campaign:
        for name in ("Play-Pathfinder.cmd", "Play-Actor-Benchmark.cmd"):
            shutil.copyfile(ROOT / "packaging/windows" / name, build / name)
        # Keep the authored arena beside the executable for bare spmap.
        # Neither generation nor an ordinary build requires retail archives.
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/actor_benchmark/build.py"),
                        "--out", str(runtime / "main")], check=True)
    if args.openal:
        shutil.copyfile(args.openal, runtime / "soft_oal.dll")
    print(f"Game modules: {runtime}\nTraining profile: {main_dir.parent}")


if __name__ == "__main__":
    main()

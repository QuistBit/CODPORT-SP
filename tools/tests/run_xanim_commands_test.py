"""Run sparse command differentials and the GAME dispatcher/lifetime fixture.

Optionally supply --retail path/to/ENGINE-final-fixups.bin to compare original
32-bit instructions in Unicorn as well. On Windows use the MSVC developer shell.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tools/tests"


def build(directory, stem):
    source = TESTS / (stem + ".c")
    includes = ROOT / "src/qcommon"
    if shutil.which("cl"):
        exe = directory / (stem + ".exe")
        args = ["cl", "/nologo", "/O2", "/std:c11", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
                f"/I{directory}", f"/I{includes}", str(source), f"/Fe{exe}", "/link", "/STACK:8388608"]
    else:
        exe = directory / stem
        args = ["cc", "-std=c11", "-O2", "-ffp-contract=off", f"-I{directory}", f"-I{includes}",
                str(source), "-lm", "-o", str(exe)]
    subprocess.run(args, cwd=directory, check=True)
    subprocess.run([str(exe)], cwd=directory, check=True)
    return exe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retail", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary)
        source = (ROOT / "src/game/gsc_host/g_cod1_actor_locomotion_resources.inc").read_text()
        start = source.index("static int ActorSpecializedSetCanStage(")
        end = source.index('#include "g_cod1_phase_profile46.h"', start)
        (directory / "game-locomotion-command.inc").write_text(source[start:end])
        host = ROOT / "src/game/gsc_host"
        generic = (host / "g_cod1_actor_generic_host.inc").read_text()
        start = generic.index("static int ActorXAnimFinishSpecialized(")
        end = generic.index("/* Mutators are pure node/Look arithmetic", start)
        (directory / "game-specialized-command.inc").write_text(generic[start:end])
        start = generic.index("static int ActorGenericPrivate(const void *p,size_t n) {")
        end = generic.index("static void ActorGenericRetire", start)
        (directory / "game-private-ranges.inc").write_text(generic[start:end])
        start = generic.index("command.source=old;command.stage=old;command.direct=1;")
        end = generic.index("if(!mutationOk", start)
        (directory / "game-direct-command-call.inc").write_text(generic[start:end])
        start = generic.index("done:", generic.index("currentFence:")) + len("done:")
        end = generic.index("ActorGenericFreeOwned(&stage)", start)
        (directory / "game-direct-command-release.inc").write_text(generic[start:end])
        entity = (host / "g_cod1_entity_host.c").read_text()
        start = entity.index("static int EntityPredicateRead(")
        end = entity.index("    ent = &g_entities[ref.slot];", start)
        wrappers = entity.index("static int EntityIsAlive(", end)
        finish = entity.index('#include "g_cod1_player_natives.inc"', wrappers)
        # All test entities are expired. The original stale-reference return
        # and the public host are compiled; reaching the live arm is an error.
        (directory / "game-stale-predicate.inc").write_text(
            entity[start:end] + "abort();\n}\n" + entity[wrappers:finish])
        exe = build(directory, "xanim_commands_test")
        build(directory, "xanim_game_command_test")
        if args.retail:
            subprocess.run([sys.executable, str(TESTS / "verify_retail_xanim_commands.py"),
                            str(args.retail.resolve()), str(exe)], check=True)


if __name__ == "__main__":
    main()

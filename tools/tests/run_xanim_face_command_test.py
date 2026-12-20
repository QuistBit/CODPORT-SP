"""Test the GAME FACE provider on the original ATR and five map-owned clips."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
CLIPS = (
    "Training_facial_Elder_001_goodtoseeyou", "Training_facial_Elder_002_goodluck",
    "facial_alert01", "facial_alert02", "facial_neutral",
)


def extract(folder, game):
    wanted = {"animtrees/generic_human.atr", *("xanim/" + clip.lower() for clip in CLIPS)}
    assets = {}
    for path in sorted((game / "main").glob("pak*.pk3")):
        with zipfile.ZipFile(path) as pak:
            for name in pak.namelist():
                key = name.lower()
                if key in wanted:
                    target = folder / Path(name).name
                    target.write_bytes(pak.read(name))
                    assets[key] = target
    if assets.keys() != wanted:
        raise ValueError(f"missing stock assets: {sorted(wanted - assets.keys())}")
    return [assets["animtrees/generic_human.atr"], *(assets["xanim/" + c.lower()] for c in CLIPS)]


def part(source, first, after):
    start = source.index(first)
    return source[start:source.index(after, start)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", required=True, type=Path, help="original Call of Duty directory")
    parser.add_argument("--asan", action="store_true", help="run under AddressSanitizer")
    parser.add_argument("--retail", type=Path, help="original fixed-up ENGINE binary, requires Unicorn")
    parser.add_argument("--game-image", type=Path, help="original decoded GAME binary, requires Unicorn")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        binding = (HOST / "g_cod1_actor_generic_host.inc").read_text()
        (folder / "face-binding.inc").write_text(part(binding, "static int ActorGenericBinding(const GscAnimationLengthRequest *a,", '#include "g_cod1_actor_named_notify.inc"'))
        source = (HOST / "g_cod1_actor_face_frame.inc").read_text()
        (folder / "face-mutation.inc").write_text(part(source, "static int ActorFaceCommandCanStage(", "static int ActorFaceInvoke("))
        source = ROOT / "tools/tests/xanim_face_command_test.c"
        includes = ROOT / "src/qcommon"
        inputs = extract(folder, args.game.resolve())
        if shutil.which("cl"):
            exe = folder / "face.exe"
            command = ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
                       f"/I{folder}", f"/I{includes}", str(source), f"/Fe{exe}", "/link", "/STACK:8388608"]
        else:
            exe = folder / "face"
            command = ["cc", "-O2", "-std=c11", "-ffp-contract=off", f"-I{folder}", f"-I{includes}",
                       str(source), "-lm", "-o", str(exe)]
        if args.asan:
            if command[0] == "cl":
                command[1:1] = ["/fsanitize=address", "/Zi"]
                dll = Path(shutil.which("cl")).parent / "clang_rt.asan_dynamic-i386.dll"
                if dll.is_file():
                    shutil.copy2(dll, folder)
            else:
                command[1:1] = ["-fsanitize=address", "-g"]
        subprocess.run(command, cwd=folder, check=True)
        receipt = folder / "face-witness.txt"
        subprocess.run([exe, *inputs, *([receipt] if args.retail else [])], cwd=folder, check=True)
        if args.retail:
            from verify_retail_face_command import verify
            verify(args.retail, receipt)
        if args.game_image:
            from verify_retail_face_game import verify
            verify(args.game_image)


if __name__ == "__main__":
    main()

"""Run linked Pathfinder animation helpers with controlled model and clock inputs."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import ROOT, stage

# Whole functions only, retaining the line numbers and ATR directives.
# No asset leaves the machine. Only feed the matching source bytes to the VM.
SOURCES = (
    ("maps/pathfinder.gsc", "7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984",
     ((981, 985), (1168, 1171), (2428, 2431), (2439, 2442))),
    ("maps/pathfinder_anim.gsc", "758311517645a5d7906b5299d10a84525d9119a067e7aa46b3a8bc516c9c6fd1",
     None),
    ("maps/_anim.gsc", "47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7",
     ((44, 310), (596, 635), (787, 800), (925, 944))),
    ("animscripts/shared.gsc", "f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef",
     ((5, 5), (188, 368))),
    ("animscripts/scripted.gsc", "f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558", None),
)


def functions(z, source):
    name, expected, groups = source
    data = z.read(name)
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"{name} source differs, review the function ranges first")
    if groups is None:
        return data
    lines = data.splitlines(keepends=True)
    return b"".join(line if any(a <= i <= b for a, b in groups) else b"\n"
                    for i, line in enumerate(lines, 1) if i <= groups[-1][1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path, help="Local pak5.pk3 with adjacent pak4.pk3")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with zipfile.ZipFile(args.archive) as z, zipfile.ZipFile(args.archive.with_name("pak4.pk3")) as maps:
        items = [z.read(f"animtrees/{key}.atr") for key in (
            "generic_human", "animation_rig_parachute", "animation_rig_chessgame", "pathfinder_treeguy", "c47")]
        items.extend(functions(z if item[0].startswith("anim") else maps, item) for item in SOURCES)
    # Resolve other local branches with assertions. Running any of these
    # helpers would be an error in the selected clip / note sequence.
    items[7] += b'\nnotetrack_wait(a,b,c,d){x=getent("unexpected","targetname");}\n'
    items[8] += b'\nDropAIWeapon(){x=getent("unexpected","targetname");}\n'
    payload = b"".join(struct.pack("<I", len(data)) + data for data in items)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        Path(__file__).with_name("campaign_anim_chain.c"), "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_fixture.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "campaign_anim_chain.exe"], cwd=path, input=payload, check=True)


if __name__ == "__main__":
    main()

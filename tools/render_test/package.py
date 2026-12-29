"""Assemble the x86 Lite range from this port and a generated names-only catalog."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile

from build_map import Range
from catalog import CATALOG, initial, read_catalog

HERE = Path(__file__).resolve().parent
MODULES = ("WolfSP.exe", "cgamex86.dll", "qagamex86.dll", "uix86.dll")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def x86(path):
    data = path.read_bytes()
    if data[:2] != b"MZ" or len(data) < 64:
        raise ValueError(f"{path} is not a PE file")
    offset, = struct.unpack_from("<I", data, 60)
    if data[offset:offset+6] != b"PE\0\0L\x01":
        raise ValueError(f"{path} is not Windows x86")
    # Local profiling routes and automated input must stay out of the Lite build.
    if any(token in data for token in (b"[E0330 ROUTE]", b"[probe ", b"[game render] capture time=",
                                       b"[E0595 ", b"[trace688]", b"[R712]", b"[bend712]")):
        raise ValueError(f"{path} contains a private test harness")
    return data


def check_distributable(modules):
    # The local campaign observer can play recorded inputs. Never ship it.
    private = (b"E0330 ROUTE", b"cg_e0330Route", b"E0595 SCENE", b"WEAPON_TRACE", b"886 kick")
    for name in MODULES:
        if any(tag in modules[name] for tag in private):
            raise ValueError(f"{name} contains a private campaign observer")


def launchers(cmd):
    # r_cod1NativeXModel is archived. Keep the range choice out of campaign profiles.
    home = 'set "home=%~dp0render-profile"'
    params = "+set r_cod1NativeXModel 3 +spmap render_test"
    if (cmd.count(home) != 1 or cmd.count(params) != 1 or
            cmd.lower().count("+spmap ") != 1 or cmd.lower().count("r_cod1nativexmodel") != 1 or
            re.search(r"\+(?:god|(?:sp)?devmap)\b", cmd, re.I)):
        raise ValueError("unexpected launcher")
    cmd = cmd.replace("\r\n", "\n").replace("\n", "\r\n")
    campaign = (cmd.replace(home, 'set "home=%~dp0profile"')
                .replace("render_test. Use the console command rt for help.", "Pathfinder.")
                .replace(params, "+spmap pathfinder"))
    return {"RenderTest.cmd": cmd.encode("ascii"), "Pathfinder.cmd": campaign.encode("ascii")}


def add_actor_benchmark(data, binary):
    """Add only the authored, reproducible arena and its manual launcher."""
    import sys
    saved = sys.path.copy()
    sys.path.insert(0, str(HERE.parent))
    try:
        from actor_benchmark import build
    finally:
        sys.path[:] = saved
    for module, tag in (("qagamex86.dll", b"[ActorBench] actions "),
                        ("uix86.dll", b"[ActorBench] pregame ")):
        if tag not in data[module]:
            raise ValueError(f"{module} missing Actor Benchmark controls")
    expected = {"bsp": build.build(),
                "gsc": (HERE.parent/"actor_benchmark/actor_benchmark.gsc").read_bytes().replace(b"\r\n", b"\n")}
    for suffix, content in expected.items():
        relative = f"main/maps/actor_benchmark.{suffix}"
        if (binary/relative).read_bytes() != content:
            raise ValueError(f"inconsistent authored arena {relative}")
        data[relative] = content
    launcher = (HERE.parents[1]/"packaging/windows/Play-Actor-Benchmark.cmd").read_text(encoding="ascii")
    if (launcher.count("+spmap actor_benchmark") != 1 or "+set ab_batch 0" not in launcher or
            "+set ab_exit 0" not in launcher or "ui_e0337ClickPregame" in launcher):
        raise ValueError("unexpected manual benchmark controls")
    data["ActorBenchmark.cmd"] = launcher.replace("\n", "\r\n").encode("ascii")
    # Keep diagnostics opt-in. The same file works with +exec on an EXE-only
    # launcher. These settings are transient and change no renderer or AI cvar.
    data["main/actor_profile.cfg"] = (b"set logfile 1\r\n"
                                      b"set sv_gscTickProfile 2\r\n"
                                      b"set com_speeds 4\r\n")
    # EXE-only launchers can load either diagnostic with a single +exec.
    # These are interactive sessions. Never close the game at sample end.
    for case, count in (("empty", 0), ("standing", 5), ("standing", 16), ("follow", 5), ("follow", 16)):
        controls = ("set ab_batch 0\r\nset ab_exit 0\r\nset ab_seed 2003\r\n"
                    f"set ab_case {case}\r\nset ab_count {count}\r\n"
                    "set ab_duration 60000\r\nspmap actor_benchmark\r\n")
        data[f"main/actor_{case}{count}.cfg"] = data["main/actor_profile.cfg"] + controls.encode("ascii")
    cmd = data["Pathfinder.cmd"].decode("ascii")
    home = 'set "home=%~dp0profile"'
    if cmd.count(home) != 1 or cmd.count("+spmap pathfinder") != 1:
        raise ValueError("unexpected campaign controls")
    data["PathfinderProfile.cmd"] = (
        cmd.replace(home, 'set "home=%~dp0profile-pathfinder-timing"')
           .replace('if not exist "%~dp0main\\maps\\render_test.bsp" goto incomplete',
                    'if not exist "%~dp0main\\actor_profile.cfg" goto incomplete')
           .replace("+spmap pathfinder", "+exec actor_profile.cfg +spmap pathfinder")
           .replace("Loading Pathfinder.", "Timing Pathfinder. See main\\console.log in the profile.")
           .replace("before starting render_test.", "before timing Pathfinder.").encode("ascii"))
    analyzer = (HERE.parent/"actor_benchmark/Actor-Frames.html").read_bytes()
    data["Actor-Frames.html"] = analyzer.replace(b"\r\n", b"\n")
    guide = (HERE.parent/"actor_benchmark/LITE.md").read_text(encoding="utf-8").strip()
    data["README.txt"] = (guide+"\n\n"+data["README.txt"].decode("utf-8-sig")).encode("utf-8-sig")


def package(binary, catalog, out, release, revision, ui=None, actors=False, experimental=False):
    if not re.fullmatch(r"E[0-9]{4}[a-z]?", release) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("specify an E number and full source commit")
    target = "Experimental" if experimental else ("ActorBenchmark" if actors else "RenderTest")
    name = f"CODPORT-SP-{release}-{target}-x86-Lite"
    cases = read_catalog(catalog)
    data = {n: x86(ui if ui and n == "uix86.dll" else binary/n) for n in MODULES}
    check_distributable(data)
    if b"WolfSP engine " + release.encode("ascii") not in data["WolfSP.exe"]:
        raise ValueError("release does not match the engine banner")
    if any(b"[render_test]" not in data[n] for n in MODULES[:3]):
        raise ValueError("missing range diagnostics")
    data["main/maps/render_test.bsp"] = Range().world().serialize()
    for entry in CATALOG:
        data["main/"+entry] = (catalog/entry).read_bytes()
    data["results.jsonl.gz"] = initial(cases)
    data["COPYING.txt"] = (HERE.parents[1]/"COPYING.txt").read_bytes()
    data["README.txt"] = (HERE.parents[1]/"docs/render-test/QUICKSTART.md").read_text(
        encoding="utf-8").replace("\n", "\r\n").encode("utf-8-sig")
    data.update(launchers((HERE/"RenderTest.cmd").read_text(encoding="ascii")))
    if actors:
        add_actor_benchmark(data, binary)
    data["manifest.json"] = (json.dumps({
        "schema": "codport_render_test_package_v1", "release": release, "source": revision,
        **({"channel": "experimental"} if experimental else {}),
        "cases": len(cases), "pages": len({(r.zone, r.page) for r in cases.values()}),
        "files": {k: {"bytes": len(v), "sha256": sha(v)} for k, v in data.items()}
    }, sort_keys=True, indent=2)+"\n").encode()
    out.mkdir(exist_ok=True, parents=True)
    path = out/(name+".zip")
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
        for relative, raw in sorted(data.items()):
            # Fixed entry headers. Never include a profile, archive, texture, game
            # mission script, extracted BSP, captured image or external driver directory.
            info = zipfile.ZipInfo(name+"/"+relative, (1980, 1, 1, 0, 0, 0))
            info.create_system = 0
            z.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(path) as z:
        if len(z.infolist()) != len(data) or any(z.read(name+"/"+k) != v for k, v in data.items()):
            raise ValueError("archive verification failed")
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bin", type=Path, required=True)
    p.add_argument("--ui", type=Path, help="override uix86.dll from an existing CODPORT-SP build")
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--experimental", action="store_true", help="mark an experimental package and archive")
    p.add_argument("--actor-benchmark", action="store_true", help="also ship the authored NPC arena")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--release", required=True)
    p.add_argument("--revision", required=True)
    a = p.parse_args()
    result = package(a.bin, a.catalog, a.out, a.release, a.revision, a.ui, a.actor_benchmark, a.experimental)
    print(result, result.stat().st_size, sha(result.read_bytes()))

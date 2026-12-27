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


def package(binary, catalog, out, release, revision, ui=None):
    if not re.fullmatch(r"E[0-9]{4}[a-z]?", release) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("specify an E number and full source commit")
    name = f"CODPORT-SP-{release}-RenderTest-x86-Lite"
    cases = read_catalog(catalog)
    data = {n: x86(ui if ui and n == "uix86.dll" else binary/n) for n in MODULES}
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
    cmd = (HERE/"RenderTest.cmd").read_text(encoding="ascii").replace("\n", "\r\n")
    if cmd.count("+spmap render_test") != 1 or "+god" in cmd.lower() or "+devmap" in cmd.lower():
        raise ValueError("unexpected launcher")
    data["RenderTest.cmd"] = cmd.encode("ascii")
    # The mission launcher uses the same isolated profile. No changes to the PK3 directory.
    data["Pathfinder.cmd"] = cmd.replace("render_test. Use the console command rt for help.",
                                         "Pathfinder.").replace("+spmap render_test",
                                         "+spmap pathfinder").encode("ascii")
    data["manifest.json"] = (json.dumps({
        "schema": "codport_render_test_package_v1", "release": release, "source": revision,
        "cases": len(cases), "pages": len({(r.zone, r.page) for r in cases.values()}),
        "files": {k: {"bytes": len(v), "sha256": sha(v)} for k, v in data.items()}
    }, sort_keys=True, indent=2)+"\n").encode()
    out.mkdir(exist_ok=True, parents=True)
    path = out/(name+".zip")
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
        for relative, raw in sorted(data.items()):
            # Fixed entry headers. Never include a profile, archive, texture, game
            # script, extracted BSP, captured image or external driver directory.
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
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--release", required=True)
    p.add_argument("--revision", required=True)
    a = p.parse_args()
    result = package(a.bin, a.catalog, a.out, a.release, a.revision, a.ui)
    print(result, result.stat().st_size, sha(result.read_bytes()))

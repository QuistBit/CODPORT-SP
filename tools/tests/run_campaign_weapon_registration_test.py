"""Verify the paired x86 registration reader and the callback-capable legacy path.

Load local, unmodified SP definitions from --main or --manifest. The isolated
host supplies the server bank and mutations. Exercise the same Read and Current
code, descriptor projection, CAR, Session clock, receipt and publication guards.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_weapon_image_test as image


def source(name):
    path = image.OVERLAY / name
    return (path if path.exists() else image.GAME / name).read_text(encoding="utf-8")


def emit(folder):
    def routine(text, start):
        begin = text.index(start)
        return text[begin:text.index("\n}", begin) + 2] + "\n"

    shared = source("q_shared.c")
    gateway = source("g_syscalls.c")
    host = source("gsc_host/g_cod1_gsc_test.c")
    scene = source("gsc_host/g_cod1_item_precache_host.inc")
    clock = source("cod1_gsc/gsc_session.c")
    initial = gateway[gateway.index("static int ( QDECL * syscall )"):
                      gateway.index("/* A module loaded by an older engine")]
    support = "\n".join(image.function(shared, name) for name in ("Q_islower", "Q_stricmpn"))
    support += "\n" + image.READER + initial
    for name in ("AcceptModelReads", "ModelReadsActive", "AcceptRegistrationReads", "RegistrationReadsActive"):
        support += routine(gateway, "int G_Cod1" + name + "(")
    (folder / "host_support.inc").write_text(support, encoding="utf-8")
    checks = routine(clock, "GscSessionClockR50 gsc_session_clock_r50(")
    checks += routine(host, "static void GscTestError(")
    checks += scene[scene.index("typedef struct {"):scene.index("static int GscTestItemCurrentChecked(")]
    (folder / "scene.inc").write_text(checks, encoding="utf-8")
    driver = Path(__file__).with_name("campaign_weapon_registration.c")
    (folder / "test.c").write_bytes(driver.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group(required=True)
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    data = image.payload(image.archive_paths(args))
    if not data:
        parser.error("A complete local SP weapon table is required")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        emit(path)
        mode = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        includes = ["/I" + str(base / folder) for base in (image.OVERLAY, image.GAME)
                    for folder in ("", "gsc_host", "cod1_gsc")]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *mode,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DWIN32", "/DGAMEDLL", "/Gy", "/Gw",
                        *includes, "/I" + str(image.ROOT / "src/qcommon"), "test.c", "/link",
                        "/OPT:REF", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "test.exe"], input=data, check=True, cwd=path)


if __name__ == "__main__":
    main()

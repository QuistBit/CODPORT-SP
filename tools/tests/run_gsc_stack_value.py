"""Build and run the GSC Value bridge or frame-storage test against the production VM."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument("--storage", dest="suite", action="store_const", const="storage",
                          help="run the frame-storage and GC checks")
    selector.add_argument("--frames", dest="suite", action="store_const", const="frame",
                          help="run the lexical key, physical slot and frame lifetime checks")
    parser.set_defaults(suite="value")
    args = parser.parse_args()
    suite = args.suite
    root = Path(__file__).resolve().parents[2]
    gsc = root / "src/game/cod1_gsc"
    sources = [Path(__file__).with_name(f"gsc_stack_{suite}_test.c").resolve(),
               gsc / "gsc_native_imports.c", gsc / "gsc_session.c"]
    with tempfile.TemporaryDirectory(prefix=f"gsc_stack_{suite}_") as tmp:
        exe = Path(tmp) / (suite+".exe" if os.name == "nt" else suite)
        if os.name == "nt":
            if not shutil.which("cl"):
                raise SystemExit("Use the x86 Native Tools Command Prompt for Visual Studio")
            command = ["cl", "/nologo", "/std:c11", "/O2", "/Gy", "/D_CRT_SECURE_NO_WARNINGS",
                       *sources, "/Fe:"+str(exe), "/link", "/OPT:REF", "/STACK:8388608"]
        else:
            command = [os.environ.get("CC","cc"), "-std=c11", "-O2", "-D_POSIX_C_SOURCE=200809L",
                       *sources, "-lm", "-o", exe]
        subprocess.run(command, cwd=tmp, check=True)
        subprocess.run([exe], cwd=tmp, check=True)


if __name__ == "__main__":
    main()

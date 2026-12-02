"""Compile the actual two GSC executors and compare their host-visible behavior.

Run in an MSVC developer command prompt on Windows, or with CC set on POSIX.
Both executors run the same linked scripts with fresh runtime state.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=3,
                        help="alternate executor order between rounds")
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")

    root = Path(__file__).resolve().parents[2]
    vm = root / "src/game/cod1_gsc"
    sources = [Path(__file__).with_name("gsc_stack_compare.c").resolve(),
               vm / "gsc_fixture.c", vm / "gsc_session.c", vm / "gsc_native_imports.c"]
    with tempfile.TemporaryDirectory(prefix="gsc_stack_compare_") as temp:
        work = Path(temp)
        executable = work / ("compare.exe" if os.name == "nt" else "compare")
        if os.name == "nt":
            if not shutil.which("cl"):
                parser.error("Run in the x86 Native Tools Command Prompt for Visual Studio")
            cmd = ["cl", "/nologo", "/std:c11", "/O2", "/Gy", "/D_CRT_SECURE_NO_WARNINGS",
                   *sources, "/Fe:" + str(executable), "/link", "/OPT:REF", "/STACK:8388608"]
        else:
            cmd = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-D_POSIX_C_SOURCE=200809L",
                   *sources, "-lm", "-o", executable]
        subprocess.run(cmd, cwd=work, check=True)
        for i in range(args.rounds):
            for backend in (("stack", "control") if i % 2 else ("control", "stack")):
                subprocess.run([executable, backend], cwd=work, check=True)


if __name__ == "__main__":
    main()

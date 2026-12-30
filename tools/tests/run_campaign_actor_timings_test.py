"""Run production actor frame telemetry with controlled Win32 clocks."""
import argparse
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    opts = ["/O1", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2"]
    with tempfile.TemporaryDirectory(prefix="frame-observer-") as work:
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/WX", *opts,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(here.parents[1] / "src/qcommon"),
                        str(here / "campaign_actor_timings_test.c"), "/Fe:timing.exe",
                        "/link", "/incremental:no"], cwd=work, check=True)
        subprocess.run([Path(work) / "timing.exe"], cwd=work, timeout=30, check=True)


if __name__ == "__main__":
    main()

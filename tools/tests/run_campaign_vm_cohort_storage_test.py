"""Exercise the campaign VM's private task, callback and allocation boundaries."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        case = Path("tools/tests/gsc_vm_cohort_storage_test.c")
        (path / case).parent.mkdir(parents=True, exist_ok=True)
        (path / case).write_bytes((ROOT / case).read_bytes())
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        str(case), "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref",
                        "/stack:8388608", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / case.with_suffix(".exe").name], cwd=path, check=True)


if __name__ == "__main__":
    main()

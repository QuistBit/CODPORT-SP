"""x86 registration and pending-frame checks using the local model archive."""
from pathlib import Path
import argparse
import subprocess
import tempfile

from run_actor_lod_capture import bounds

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GUNS = ("weapon_thompson", "weapon_m1carbine")


def run(pak, asan):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        previous = bounds.MODELS
        try:
            bounds.MODELS = [*previous, *GUNS]
            bounds.inputs(pak, work)
        finally:
            bounds.MODELS = previous
        flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/DWIN32", "/std:c11", "/MT", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", *flags,
                        "/I" + str(ROOT / "src/renderer"), "/I" + str(ROOT / "src/qcommon"),
                        str(HERE / "actor_lod_registration.c"), "/link", "/STACK:16777216",
                        "/INCREMENTAL:NO"], cwd=work, check=True)
        for weapon in GUNS:
            print("Weapon removal", weapon, flush=True)
            subprocess.run([work / "actor_lod_registration.exe", weapon], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pak", type=Path, help="Local main/pak0.pk3")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run(args.pak.resolve(), args.asan)

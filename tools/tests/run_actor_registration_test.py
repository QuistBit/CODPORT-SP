"""Compare normal and recomposed actor registrations on local v14 XModels."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_actor_lod_capture import HERE, ROOT, bounds


def run(main, asan):
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        bounds.inputs(main / "pak0.pk3", work)
        flags = (["/Od", "/Zi", "/fsanitize=address"] if asan else
                 ["/O2", "/Ob2", "/Oy-", "/Gy", "/GL"])
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DWIN32",
                        "/I" + str(ROOT / "src/renderer"), "/I" + str(ROOT / "src/qcommon"),
                        str(HERE / "actor_lod_registration.c"), "/link",
                        "/STACK:16777216", "/INCREMENTAL:NO"], cwd=work, check=True)
        subprocess.run([str(work / "actor_lod_registration.exe")], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run(args.main.resolve(), args.asan)

"""Exercise mounted tree ownership with the retained R232 98-node/82-clip fixture."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("goldens", type=Path, help="r232-design/look-CG-renderer-first/goldens.bin")
    goldens = parser.parse_args().goldens.resolve()
    if hashlib.sha256(goldens.read_bytes()).hexdigest() != "ae7e56a76ca89fd9ec0f9cb78c06ae1ae785bbf0806f6cb7a502212bf2c89ab7":
        raise ValueError("R232 mounted reference changed")
    source = Path(__file__).with_name("shared_dobj_mg_export_test.c").resolve()
    with tempfile.TemporaryDirectory(prefix="cod1-mg-") as folder:
        tmp = Path(folder)
        exe = tmp / "mounted.exe"
        subprocess.run(["cl", "/nologo", "/std:c11", "/O2", "/Gy", "/MT", "/DWIN32", "/D_WINDOWS",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(source.parents[2]/"src/qcommon"),
                        str(source), "/Fe"+str(exe), "/link", "/OPT:REF"], cwd=tmp, check=True)
        subprocess.run([exe, goldens], cwd=tmp, check=True)


if __name__ == "__main__":
    main()

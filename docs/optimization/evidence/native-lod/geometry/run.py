"""Reproduce the byte and x86 tess-channel comparisons from an existing capture."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("capture",type=Path)
    ap.add_argument("pak",type=Path)
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        work=Path(t)
        subprocess.run([sys.executable,"-B",str(HERE/"measure_layout.py"),
                        str(args.capture.resolve()),str(args.pak.resolve()),str(work)],check=True,
                       stdout=subprocess.DEVNULL)
        assert json.loads((work/"shape.json").read_text())==json.loads((HERE/"shape.json").read_text())
        subprocess.run(["cl","/nologo","/O2","/MT","/std:c11","/DWIN32","/D_CRT_SECURE_NO_WARNINGS",
                        "/I"+str(ROOT/"src/renderer"),str(HERE/"compare_backend.c"),
                        "/link","/STACK:8388608"],cwd=work,check=True)
        out=subprocess.check_output([str(work/"compare_backend.exe"),str(args.capture.resolve()),
                                     str(work/"surface-counts.bin")],text=True)
        assert out.strip()==(HERE/"x86.txt").read_text().strip(),out
        print(out.strip())

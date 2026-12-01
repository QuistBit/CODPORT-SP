"""Compile and test the archived candidate's actual cadence and Win32 wait functions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, help="Use an explicitly applied candidate checkout")
args = parser.parse_args()
with tempfile.TemporaryDirectory() as directory:
    out = Path(directory)
    if args.source:
        source = args.source.resolve()
    else:
        source = out / "source"
        patch = HERE / "single-01.patch"
        receipt = json.loads((HERE / "builds.json").read_bytes())
        if sha256(patch.read_bytes()).hexdigest() != receipt["single_01_patch_sha256"]:
            raise ValueError("Candidate patch hash mismatch")
        files = [text.removeprefix("+++ b/") for text in patch.read_text(encoding="utf8").splitlines()
                 if text.startswith("+++ b/")]
        if len(files) != 5 or any(not rel.startswith("src/") or ".." in Path(rel).parts for rel in files):
            raise ValueError("Unexpected source list")
        for rel in files:
            destination = source / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(subprocess.check_output(["git", "show", "91ea4d4:" + rel], cwd=ROOT))
        subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=source, check=True)
    common = (source / "src/qcommon/common.c").read_bytes().replace(b"\r\n", b"\n")
    begin = common.index(b"static int Com_LocalFramePeriod(")
    end = common.index(b"/*\n=================\nCom_Frame", begin)
    (out / "frame_pace_extract.inc").write_bytes(common[begin:end])
    exe = out / "frame_pace_test.exe"
    subprocess.run(["cl.exe", "/nologo", "/std:c11", "/O2", "/I" + str(out),
                    str(HERE / "frame_pace_test.c"), "/Fe:" + str(exe)], cwd=out, check=True)
    subprocess.run([str(exe)], check=True)

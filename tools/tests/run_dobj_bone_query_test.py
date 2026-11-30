"""Compare individual DObj queries with the dense control and an optional captured Training pose."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/optimization/evidence/native-actor-runtime/stage-2b/paired/cost"


def extract(directory, main, evidence):
    receipt = json.loads((evidence / "replay.json").read_text())
    data = gzip.decompress((evidence / "active-witness.bin.gz").read_bytes())
    assert hashlib.sha256(data).hexdigest() == receipt["witness_sha256"]
    (directory / "witness.bin").write_bytes(data)
    magic, _, _, _, _, models, bone, bones = struct.unpack_from("<8I", data)
    assert magic == 0x31574154 and 1 <= models <= 8 and bone < bones < 128
    for kind, prefix, first in (("model", "xmodel", 160), ("parts", "xmodelparts", 160 + 8*128)):
        for i in range(models):
            start = first + 128*i
            name = prefix + "/" + data[start:start+128].split(b"\0", 1)[0].decode("ascii")
            asset = receipt["resources"][name]
            with zipfile.ZipFile(main / asset["archive"]) as archive:
                key = next(k for k in archive.namelist() if k.lower() == name.lower())
                content = archive.read(key)
            assert hashlib.sha256(content).hexdigest() == asset["sha256"], name
            (directory / f"{i}.{kind}").write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, help="original game's main directory with PK3 files")
    parser.add_argument("--evidence", type=Path, default=EVIDENCE, help="archived Training tag witness directory")
    options = parser.parse_args()
    source = ROOT / "tools/tests/dobj_bone_query_test.c"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if shutil.which("cl"):
            exe = folder / "dobj.exe"
            flags = ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
                     str(source), f"/Fe{exe}", "/link", "/STACK:4194304"]
        else:
            exe = folder / "dobj"
            flags = ["cc", "-std=c11", "-O2", "-ffp-contract=off", str(source), "-lm", "-o", str(exe)]
        subprocess.run(flags, cwd=folder, check=True)
        args = [str(exe)]
        if options.main:
            extract(folder, options.main.resolve(), options.evidence.resolve())
            args.append("--witness")
        subprocess.run(args, cwd=folder, check=True)


if __name__ == "__main__":
    main()

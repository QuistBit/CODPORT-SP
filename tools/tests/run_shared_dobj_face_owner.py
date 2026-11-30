"""Check the GAME FACE exporter against the captured 150-row R237 Avery archive."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="the r237-face-joined-chain directory")
    parser.add_argument("--ordinary", type=Path, help="R232 unmounted-CG-renderer-fenced/goldens.bin")
    args = parser.parse_args()
    archive = args.archive.resolve()
    producer = archive / "producer-second-ASAN"
    source = Path(__file__).with_name("shared_dobj_face_owner_test.c").resolve()
    inputs = {
        archive / "native-second-ASAN" / "result.json": "4c902ca3fd6800c0fc560421cf4252d027a328c1dcd03cc9c1dc834bed5e9bb2",
        producer / "actual-avery-face-wires.bin": "0fb47e14eeb4d34b54f3417e6a0dfc01d917add1c19cb51c9c37edde38e5a8d0",
        producer / "actual-avery-face-tags.bin": "e31e86d07579769e824a6d8f3be6a4991e41cdbf587dbb1835859ffef1051cc7",
        archive / "consumer-second-ASAN" / "joined-native-goldens.bin": "4181541c20c797526a761c66d3de25151e2d6f2570b74f32a4907f8175bac45d",
    }
    if args.ordinary:
        inputs[args.ordinary] = "6cfae39283c897d210c060a89ed2b193b19a229ce1cf127359385cf6c7140d1d"
    for path, expected in inputs.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"R237 capture changed: {path}")
    receipt = json.loads((archive / "native-second-ASAN" / "result.json").read_bytes())
    clips = {name: item["sha256"] for name, item in receipt["assets"].items() if name.startswith("xanim/")}
    if len(clips) != 47:
        raise ValueError("expected the complete Avery clip bank")
    for name, expected in clips.items():
        if hashlib.sha256((producer / "original" / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"R237 clip changed: {name}")
    with tempfile.TemporaryDirectory(prefix="cod1-face-owner-") as name:
        tmp = Path(name)
        exe = tmp / "test.exe"
        subprocess.run(["cl", "/nologo", "/std:c11", "/O2", "/MT", "/Gy", "/DWIN32", "/D_WINDOWS",
                        "/D_CRT_SECURE_NO_WARNINGS", str(source), "/Fe" + str(exe),
                        "/link", "/OPT:REF", "/STACK:8388608"], cwd=tmp, check=True)
        extension = [args.ordinary.resolve()] if args.ordinary else []
        subprocess.run([exe, producer / "original", producer / "actual-avery-face-wires.bin", *extension], check=True)


if __name__ == "__main__":
    main()

"""Compile and run the native SP dispatcher with a deterministic GAME and transport."""
import os
from pathlib import Path
import subprocess
import tempfile

tests = Path(__file__).resolve().parent
repo = tests.parents[1]
source = (repo / "src/server/sv_main.c").read_text(encoding="utf-8")
quantum = source.index("static int SV_FrameQuantum(")
frame = source.index("void SV_FrameWithBudget(", quantum)
body = source[quantum:source.index("static void SV_PublishFrame(", quantum)] + source[frame:source.index("\n//====", frame)]
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    (out / "server_frame_body.inc").write_text(body, encoding="utf-8")
    test = tests / "cod1_server_frame_work_test.c"
    if os.name == "nt":
        exe = out / "frame-test.exe"
        cmd = ["cl", "/nologo", "/std:c11", "/O2", "/I" + tmp, str(test), "/Fe:" + str(exe)]
    else:
        exe = out / "frame-test"
        cmd = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", tmp, str(test), "-o", str(exe)]
    subprocess.run(cmd, cwd=tmp, check=True)
    subprocess.run([str(exe)], cwd=tmp, check=True)

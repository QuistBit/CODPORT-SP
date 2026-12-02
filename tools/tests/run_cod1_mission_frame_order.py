"""Exercise the SP mission frame prologue using the production GAME functions."""
import os
from pathlib import Path
import subprocess
import tempfile

tests = Path(__file__).resolve().parent
host = tests.parents[1] / "src/game/gsc_host"
game = (host / "g_cod1_gsc_test.c").read_text(encoding="utf-8")
finale = (host / "g_cod1_training_finale_host.inc").read_text(encoding="utf-8")


def function(source, signature):
    start = source.index(signature)
    end = source.index("\n}", start) + 2
    return source[start:end] + "\n"


with tempfile.TemporaryDirectory() as temp:
    output = Path(temp)
    bodies = function(finale, "static int GscTestFinaleFrame(char *error,size_t capacity){")
    bodies += function(game, "static int GscTestBeginFrame(int levelTime,char *error){")
    (output / "mission_frame.inc").write_text(bodies, encoding="utf-8")
    target = tests / "cod1_mission_frame_order_test.c"
    if os.name == "nt":
        exe = output / "order.exe"
        command = ["cl", "/nologo", "/std:c11", "/O2", "/I" + temp, str(target), "/Fe:" + str(exe)]
    else:
        exe = output / "order"
        command = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", temp, str(target), "-o", str(exe)]
    subprocess.run(command, cwd=output, check=True)
    subprocess.run([str(exe)], cwd=output, check=True)

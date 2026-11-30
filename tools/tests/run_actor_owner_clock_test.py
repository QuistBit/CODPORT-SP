"""Compare clock proposals with the actor-audit baseline in a temporary build."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tools/tests/actor_owner_clock_test.c"
HEADERS = ROOT / "src/qcommon"
REFERENCE = "a149786"


def main():
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for name in ("cod1_actor_frame_weights14.h", "cod1_actor_generic_clock14.h"):
            data = subprocess.check_output(
                ["git", "show", f"{REFERENCE}:src/qcommon/{name}"], cwd=ROOT
            )
            (work / name).write_bytes(data)
        host = (ROOT / "src/game/gsc_host/g_cod1_actor_face_frame.inc").read_text()
        begin = host.index("static int ActorFaceClockCommit(")
        end = host.index("int G_Cod1ActorFaceFrameBegin(", begin)
        native = host.index("static void ActorXAnimFrameMirror(")
        native_end = host.index("static int ActorXAnimRunFrame(", native)
        (work / "clock_commit.inc").write_text(host[native:native_end] + host[begin:end])
        if shutil.which("cl"):
            flags = ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise"]
            subprocess.run(flags + ["/c", "/DCLOCK_REFERENCE", f"/I{work}", f"/I{HEADERS}",
                                    str(SOURCE), "/Foreference.obj"], cwd=work, check=True)
            subprocess.run(flags + [f"/I{HEADERS}", f"/I{work}", str(SOURCE), "reference.obj",
                                    "/Feclock.exe"], cwd=work, check=True)
            exe = work / "clock.exe"
        else:
            flags = ["cc", "-std=c11", "-O2"]
            subprocess.run(flags + ["-c", "-DCLOCK_REFERENCE", f"-I{work}", f"-I{HEADERS}",
                                    str(SOURCE), "-o", "reference.o"], cwd=work, check=True)
            subprocess.run(flags + [f"-I{HEADERS}", f"-I{work}", str(SOURCE), "reference.o", "-lm",
                                    "-o", "clock"], cwd=work, check=True)
            exe = work / "clock"
        subprocess.run([str(exe)], cwd=work, check=True)


if __name__ == "__main__":
    main()

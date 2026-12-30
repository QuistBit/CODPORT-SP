"""Compile sparse XAnim and its independent dense a149786 weight oracle."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
INCLUDE = ROOT / "src/qcommon"
SOURCE = ROOT / "tools/tests/xanim_instance_test.c"


def main():
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        name = "cod1_actor_frame_weights14.h"
        old = subprocess.check_output(["git", "show", f"a149786:src/qcommon/{name}"], cwd=ROOT)
        (work / name).write_bytes(old)
        if shutil.which("cl"):
            flags = ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise"]
            subprocess.run(flags + ["/c", "/DXANIM_REFERENCE", f"/I{work}", f"/I{INCLUDE}",
                                    str(SOURCE), "/Foreference.obj"], cwd=work, check=True)
            subprocess.run(flags + [f"/I{INCLUDE}", str(SOURCE), "reference.obj", "/Feinstance.exe"],
                           cwd=work, check=True)
            binary = work / "instance.exe"
        else:
            flags = ["cc", "-std=c11", "-O2", "-fno-fast-math"]
            subprocess.run(flags + ["-c", "-DXANIM_REFERENCE", f"-I{work}", f"-I{INCLUDE}",
                                    str(SOURCE), "-o", "reference.o"], cwd=work, check=True)
            subprocess.run(flags + [f"-I{INCLUDE}", str(SOURCE), "reference.o", "-lm", "-o", "instance"],
                           cwd=work, check=True)
            binary = work / "instance"
        subprocess.run([str(binary)], cwd=work, check=True)
        host = (ROOT / "src/game/gsc_host/g_cod1_actor_locomotion_resources.inc").read_text()
        start = host.index("static int MotionActiveRootNodes(")
        end = host.index("static int MotionWireExitDistance(", start)
        (work / "game_root_nodes.inc").write_text(host[start:end])
        server = (ROOT / "src/server/sv_main.c").read_text()
        network = (ROOT / "src/server/sv_snapshot.c").read_text()
        def body(text, signature):
            start = text.index(signature)
            return text[start:text.index("\n}", start) + 2]
        (work / "snapshot_publication.inc").write_text("\n".join((
            body(server, "void SV_SetXAnimPublishSupport("),
            body(network, "static void SV_SendLocalFragments("),
            body(network, "qboolean SV_SendClientMessagesForPublish("),
            body(server, "static void SV_PublishFrame("),
        )))
        for name in ("root_interval", "publication"):
            source = ROOT / f"tools/tests/xanim_{name}_test.c"
            if shutil.which("cl"):
                binary = work / f"{name}.exe"
                cmd = flags + [f"/I{INCLUDE}", f"/I{work}", str(source), f"/Fe{binary}"]
            else:
                binary = work / name
                cmd = flags + [f"-I{INCLUDE}", f"-I{work}", str(source), "-lm", "-o", str(binary)]
            subprocess.run(cmd, cwd=work, check=True)
            subprocess.run([str(binary)], cwd=work, check=True)


if __name__ == "__main__":
    main()

"""Exercise the compiled GAME closures with controlled resource and actor providers."""
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
SRC = ROOT / "tools/tests/xanim_closure_test.c"


def extract(filename, begin, end):
    text = (HOST / filename).read_text(encoding="utf-8")
    return text[text.index(begin):text.index(end, text.index(begin))]


def main():
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        base = extract("g_cod1_actor_xanim.inc", "typedef struct {", "/* A pure metadata publication")
        (tmp / "instance_owner.inc").write_text(base, encoding="utf-8")
        face = extract("g_cod1_actor_face_frame.inc", "static int ActorFaceFrameClosureView(",
                       "static int ActorFaceFrameClosure(const C1GARecord*r){")
        loco = extract("g_cod1_actor_locomotion_resources.inc", "static int ActorLocomotionClosureView(",
                       "/* Ordinary MAIN is selected")
        (tmp / "game_closures.inc").write_text(loco + face, encoding="utf-8")
        loco_file = "g_cod1_actor_locomotion_resources.inc"
        text = (HOST / loco_file).read_text(encoding="utf-8")
        tables = text[text.index("static const struct {unsigned ordinal;const char*name;} cod1RestLeaves"):
                      text.index("/* ActorGenericReset retires")]
        (tmp / "game_classification.inc").write_text(tables, encoding="utf-8")
        named = "g_cod1_actor_named_notify.inc"
        predicates = extract(named, "static int ActorGenericNamedActive(", "static void ActorGenericNamedCancelSubtree")
        predicates += extract(named, "static int ActorGenericNamedPending(", "static int ActorGenericNamedAdvance(")
        (tmp / "named_active.inc").write_text(predicates, encoding="utf-8")
        projection = extract("g_cod1_actor_generic_host.inc", "/* Keep the count as well as membership.",
                             "/* Read-only current pose sample.")
        (tmp / "game_pose_projection.inc").write_text(projection, encoding="utf-8")
        include = ROOT / "src/qcommon"
        if shutil.which("cl"):
            exe = tmp / "closures.exe"
            cmd = ["cl", "/nologo", "/std:c11", "/O2", "/fp:precise", f"/I{tmp}", f"/I{include}",
                   str(SRC), f"/Fe{exe}"]
        else:
            exe = tmp / "closures"
            cmd = ["cc", "-std=c11", "-O2", "-fno-fast-math", f"-I{tmp}", f"-I{include}", str(SRC),
                   "-lm", "-o", str(exe)]
        subprocess.run(cmd, check=True, cwd=tmp)
        subprocess.run([str(exe)], check=True, cwd=tmp)


if __name__ == "__main__":
    main()

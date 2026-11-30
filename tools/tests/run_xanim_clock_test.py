"""Build and run the sparse XAnim clock and pose differential tests."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
CLIPS = ("ladder_climbdown", "ladder_climbon", "ladder_climboff", "ladder_climbup",
         "unarmed_run_officer", "leaderwalk_cocky_idle")


def build_and_run(target, test, arguments):
    source = ROOT / "tools/tests" / (test + ".c")
    includes = ROOT / "src/qcommon"
    if shutil.which("cl"):
        exe = target / (test + ".exe")
        args = ["cl", "/nologo", "/O2", "/std:c11", "/fp:precise", f"/I{includes}",
                str(source), f"/Fe{exe}"]
    else:
        exe = target / test
        args = ["cc", "-std=c11", "-O2", "-ffp-contract=off", f"-I{includes}",
                str(source), "-lm", "-o", str(exe)]
    subprocess.run(args, cwd=target, check=True)
    subprocess.run([str(exe), *arguments], cwd=target, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path,
                        help="also exercise the original Training XAnims in main/pak0.pk3")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory)
        names = []
        if options.game:
            with zipfile.ZipFile(options.game / "main" / "pak0.pk3") as pak:
                for name in CLIPS:
                    (target / name).write_bytes(pak.read("xanim/" + name))
                    names.append(name)
        build_and_run(target, "xanim_clock_test", names)
        build_and_run(target, "xanim_pose_test", [])


if __name__ == "__main__":
    main()

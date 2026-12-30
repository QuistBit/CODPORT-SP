"""Run physical-frame row/caching cases on the real GAME group sampler."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

TEST_INPUTS = (
    "run_actor_bone_provider_test.py", "run_actor_eye_query_test.py",
    "run_actor_float_query_test.py", "actor_float_query_test.c",
    "actor_bone_provider_test.c", "actor_eye_query_test.c",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("build_dir", type=Path)
    args = parser.parse_args()
    tools = args.candidate.resolve() / "tools/tests"
    tools.mkdir(parents=True, exist_ok=True)
    for name in TEST_INPUTS:
        shutil.copyfile(Path("tools/tests") / name, tools / name)
    probe = tools / "actor_bone_provider_test.c"
    text = probe.read_text(encoding="utf-8")
    main_start = "int main(int argc, char **argv) {"
    assert text.count(main_start) == 1
    text = text.replace(main_start, Path(__file__).with_name("actor_bone_physical_frame.inc").read_text(
        encoding="utf-8") + "\n" + main_start)
    ending = "BoneWarmGuardCases(); BoneCleanup();"
    assert text.count(ending) == 1
    text = text.replace(ending, "BoneWarmGuardCases(); BonePhysicalFrameCases(); BoneCleanup();")
    probe.write_text(text, encoding="utf-8")
    sys.path.insert(0, str(tools))
    from run_actor_bone_provider_test import build_command
    for mode in ("plain", "asan"):
        directory = (args.build_dir / mode).resolve()
        directory.mkdir(parents=True)
        command = build_command(directory)
        if mode == "asan":
            command[command.index("/O2")] = "/O1"
            command[1:1] = ["/fsanitize=address", "/Zi"]
        with (directory / "build.log").open("wb") as log:
            subprocess.run(command, cwd=directory, check=True, stdout=log, stderr=subprocess.STDOUT)
        output = subprocess.check_output([directory / "actor-bone-provider.exe"], cwd=directory)
        (directory / "results.txt").write_bytes(output)
        print(output.decode().strip())


if __name__ == "__main__":
    main()

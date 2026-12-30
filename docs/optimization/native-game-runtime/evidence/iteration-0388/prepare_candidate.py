"""Replay the E0390 Actor method candidate on the verified E0388 composition."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

EVIDENCE = Path(__file__).resolve().parent
WORK = Path("build/native-game-runtime/iteration-0388")
FIXTURES = ("actor_method_transport_probe.c", "actor_teleport_probe.c",
            "extract_actor_teleport.py", "prepare_entry_audit.py",
            "build_actor_method_transport.cmd", "build_actor_teleport_probe.cmd",
            "build_game_verified.cmd", "build_game_audit.cmd")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=WORK)
    work = parser.parse_args().work
    subprocess.run([sys.executable, EVIDENCE.parent / "iteration-0386/prepare_candidate.py",
                    "--work", work], check=True)
    stage = work / "candidate-src"
    patch = EVIDENCE / "actor-teleport.patch"
    apply = ["git", "apply", "--directory=" + stage.as_posix(), "--whitespace=error-all"]
    subprocess.run(apply + ["--check", str(patch)], check=True)
    subprocess.run(apply + [str(patch)], check=True)
    for line in patch.read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ b/"):
            compiled = stage / line.removeprefix("+++ b/")
            compiled.write_bytes(compiled.read_bytes().replace(b"\r\n", b"\n"))
    # The inherited E0388 checkout was compiled with a mixture of newline
    # conventions. Restore those exact input bytes after replaying its layers.
    for inherited in json.loads((EVIDENCE / "INHERITED_INPUT_NEWLINES.json").read_bytes()):
        compiled = stage / inherited["path"]
        crlf = set(inherited["crlf_lines"])
        lines = compiled.read_bytes().replace(b"\r\n", b"\n").splitlines(keepends=True)
        compiled.write_bytes(b"".join(line[:-1] + b"\r\n" if n in crlf else line
                                      for n, line in enumerate(lines, 1)))
    for name in FIXTURES:
        contents = (EVIDENCE / name).read_text(encoding="utf-8")
        if name.endswith((".cmd", ".py")):
            contents = contents.replace(WORK.as_posix(), work.as_posix())
            contents = contents.replace(str(WORK), str(work))
        (work / name).write_text(contents, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

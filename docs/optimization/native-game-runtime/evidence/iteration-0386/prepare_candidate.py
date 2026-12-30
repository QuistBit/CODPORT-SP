"""Compose the proven grenade layers, the E0339 map entry, and the typed VM methods."""
import argparse
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT = Path.cwd()
EVIDENCE = Path(__file__).resolve().parent
WORK = Path("build/native-game-runtime/iteration-0386")
FILES = ("actor_grenade_transport_probe.c", "native_held_probe.c", "extract_native_held.py",
         "build_actor_grenade_transport.cmd", "build_native_held.cmd",
         "build_game_verified.cmd", "build_engine_verified.cmd", "build_game_abi.cmd")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=WORK)
    work = parser.parse_args().work
    assert not (work / "candidate-src").exists(), "choose a fresh candidate output"
    earlier = runpy.run_path(str(EVIDENCE.parent / "iteration-0384/prepare_candidate.py"))["main"]
    earlier.__globals__["WORK"] = work
    earlier()
    stage = work / "candidate-src"
    entry = EVIDENCE.parent / "iteration-0337/campaign-entry.patch"
    for line in entry.read_text(encoding="utf-8").splitlines():
        if line.startswith("--- a/tools/"):
            name = line.removeprefix("--- a/")
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            (stage / name).write_bytes(subprocess.check_output(["git", "show", f"HEAD:{name}"]))
    apply = ["git", "apply", "--directory=" + stage.as_posix(), "--whitespace=error-all"]
    native = EVIDENCE / "actor-grenade-methods.patch"
    for patch in (entry, native):
        subprocess.run(apply + ["--check", str(patch)], cwd=ROOT, check=True)
        subprocess.run(apply + [str(patch)], cwd=ROOT, check=True)
    for line in native.read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ b/"):
            compiled = stage / line.removeprefix("+++ b/")
            raw = compiled.read_bytes()
            compiled.write_bytes(raw.replace(b"\r\n", b"\n"))
    for name in FILES:
        contents = (EVIDENCE / name).read_text(encoding="utf-8")
        if name.endswith(".cmd"):
            contents = contents.replace(WORK.as_posix(), work.as_posix())
            contents = contents.replace(str(WORK), str(work))
        (work / name).write_text(contents, encoding="utf-8", newline="\n")
    builder = EVIDENCE.parent / "iteration-0101/build_proposal_game.py"
    source = builder.read_text(encoding="utf-8")
    selector = 'if name not in ("game",): continue'
    assert source.count(selector) == 1
    source = source.replace(selector, 'if name not in ("botlib","renderer","splines","wolf"): continue')
    (work / "build_proposal_engine.py").write_text(source, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

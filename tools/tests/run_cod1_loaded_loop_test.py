"""Run from an x86 MSVC developer environment; no game data or GUI required."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

import run_gsc_float32_randomfloat_test as w

ROOT = Path(__file__).resolve().parents[2]


def fragment(path, name):
    text = path.read_text(encoding="utf-8")
    masked = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                    lambda m: " " * len(m[0]), text, flags=re.S)
    match = re.search(r"^(?:static )?void " + re.escape(name) + r"\s*\(", masked, re.M)
    if not match:
        raise ValueError(name)
    start = match.start()
    opened = masked.index("{", start)
    depth = 0
    for end in range(opened, len(masked)):
        if masked[end] == "{":
            depth += 1
        elif masked[end] == "}":
            depth -= 1
            if not depth:
                return text[start:end + 1] + "\n"
    raise ValueError("Unclosed " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    out = args.build_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cc = Path(shutil.which("cl.exe") or "cl.exe")
    inputs = [ROOT / p for p in ("src/client/snd_mix.c", "src/client/snd_dma.c",
                                "src/client/snd_cod1_loaded_loop.inc", "src/client/snd_local.h",
                                "src/client/snd_cod1_alias.h", "tools/tests/cod1_loaded_loop_test.c")]
    body = fragment(inputs[0], "S_PaintChannelFrom16")
    body += fragment(inputs[0], "S_PaintChannelFrom16Cod1")
    body += '#include "snd_cod1_loaded_loop.inc"\n'
    body += fragment(inputs[1], "S_AddLoopSounds")
    (out / "loaded_loop_production.inc").write_text(body, encoding="utf-8")
    flags = ["/nologo", "/W4", "/O2", "/MT", "/fp:precise", "/DWIN32",
             "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src/client"), "/I" + str(out)]
    if args.asan:
        flags += ["/fsanitize=address", "/Zi"]
        shutil.copyfile(cc.parent / "clang_rt.asan_dynamic-i386.dll", out / "clang_rt.asan_dynamic-i386.dll")
    exe = out / "loaded-loop.exe"
    commands = [("compile", [str(cc), *flags, str(inputs[-1]), "/Fe:" + str(exe),
                              "/Fo:" + str(out / "test.obj"), "/link", *(["/DEBUG"] if args.asan else [])]),
                ("run", [str(exe)])]
    report = {"status": "running", "asan": args.asan, "inputs": [
        {"path": p.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in inputs], "steps": []}
    try:
        for label, command in commands:
            step = w.measure(command, out, label, w.windows_api(), 90)
            report["steps"].append(step)
            if step["exit_code"] or step["timed_out"] or not step["owned_child_reaped"]:
                raise RuntimeError(label + " failed; inspect " + str(out))
        report["status"] = "passed"
        report["result"] = (out / "run.stdout.log").read_text().strip()
        print(report["result"], flush=True)
    finally:
        (out / "receipt.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

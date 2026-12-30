"""Build disposable offline renderer probes and locate local PK3 inputs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def archive_paths(args):
    if args.main:
        return sorted((p for p in args.main.iterdir() if p.suffix.lower() == ".pk3"),
                      key=lambda p: p.name.lower())
    if args.manifest:
        entries = json.loads(args.manifest.read_text("utf-8"))["original_archives_before"]
        return [Path(row["path"]) for row in entries]
    return []


def run_probe(source, module, asan, payload=b""):
    with tempfile.TemporaryDirectory(prefix="render_material_") as tmp:
        path = Path(tmp)
        (path / "probe.c").write_text(source, encoding="utf-8")
        includes = [ROOT / "tools/source-revisions/campaign/src" / module, ROOT / "src" / module]
        if shutil.which("cl"):
            flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
            cmd = ["cl", "/nologo", "/std:c11", "/W3", "/MT", "/D_CRT_SECURE_NO_WARNINGS",
                   "/DWIN32", *flags, *["/I" + str(p) for p in includes], "probe.c",
                   "/link", "/incremental:no"]
        else:
            flags = ["-O1", "-fsanitize=address"] if asan else ["-O2"]
            cmd = ["cc", "-std=c11", *flags, *["-I" + str(p) for p in includes],
                   "probe.c", "-o", "probe.exe", "-lm"]
        subprocess.run(cmd, check=True, cwd=path, stdout=sys.stderr)
        return subprocess.run([path / "probe.exe"], input=payload, stdout=subprocess.PIPE,
                              check=True, cwd=path).stdout.decode("ascii").splitlines()

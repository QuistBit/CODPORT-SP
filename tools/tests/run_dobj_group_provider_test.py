"""Run on original CoD main PK3s. The numbers supplied to the three providers are controlled."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from run_dobj_bone_query_test import EVIDENCE, ROOT, extract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path)
    parser.add_argument("--evidence", type=Path, default=EVIDENCE)
    options = parser.parse_args()
    source = ROOT / "tools/tests/dobj_group_provider_test.c"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        exe = out / ("providers.exe" if shutil.which("cl") else "providers")
        if shutil.which("cl"):
            cmd = ["cl", "/nologo", "/O2", "/fp:precise", "/std:c11", "/D_CRT_SECURE_NO_WARNINGS",
                   str(source), f"/Fe{exe}", "/link", "/STACK:4194304"]
        else:
            cmd = ["cc", "-O2", "-ffp-contract=off", "-std=c11", str(source), "-lm", "-o", str(exe)]
        subprocess.run(cmd, cwd=out, check=True)
        extract(out, options.main, options.evidence)
        names = subprocess.check_output([str(exe), "--names"], cwd=out, text=True).splitlines()
        needed = {("xanim/" + name).lower(): i for i, name in enumerate(names)}
        assert len(needed) == 84
        for pak in sorted(options.main.glob("*.pk3"), reverse=True):
            if not needed:
                break
            with zipfile.ZipFile(pak) as archive:
                for name in archive.namelist():
                    i = needed.pop(name.lower(), None)
                    if i is not None:
                        (out / f"{i}.clip").write_bytes(archive.read(name))
        if needed:
            raise ValueError("Missing original clips: " + str(needed))
        subprocess.run([str(exe)], cwd=out, check=True)


if __name__ == "__main__":
    main()

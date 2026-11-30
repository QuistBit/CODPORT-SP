"""Build and run the production ENGINE snapshot history fixture with the x86 MSVC tools."""
import subprocess
import tempfile
from pathlib import Path

source = Path(__file__).with_name("shared_dobj_history_test.c").resolve()
with tempfile.TemporaryDirectory(prefix="cod1-shared-history-") as tmp:
    path = Path(tmp)
    exe = path / "history.exe"
    subprocess.run(["cl", "/nologo", "/O2", "/GL", "/Gy", "/MT", "/std:c11", "/DWIN32", "/D_WINDOWS",
                    "/D_CRT_SECURE_NO_WARNINGS", str(source), "/Fe" + str(exe), "/link",
                    "/LTCG", "/OPT:REF", "/INCREMENTAL:NO"], cwd=path, check=True)
    subprocess.run([str(exe)], cwd=path, check=True)

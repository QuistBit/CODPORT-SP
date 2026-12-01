"""Exercise actual map/load/restart handlers with a reentrant GAME drain."""
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = (root / "src/server/sv_ccmds.c").read_text(encoding="utf-8")
start = source.index("static qboolean SV_ReadSaveGameHeader(")
end = source.index("//================================================", source.index("void    SV_LoadGame_f", start))
with tempfile.TemporaryDirectory(prefix="cod1-load-barrier-") as temp:
    directory = Path(temp)
    (directory / "server_load_functions.inc").write_text(source[start:end], encoding="utf-8")
    test = Path(__file__).with_name("cod1_server_load_barrier_test.c")
    exe = directory / ("test.exe" if os.name == "nt" else "test")
    if os.name == "nt":
        args = ["cl", "/nologo", "/std:c11", "/O2", "/I"+temp, str(test), "/Fe:"+str(exe)]
    else:
        args = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", temp, str(test), "-o", str(exe)]
    subprocess.run(args, cwd=temp, check=True)
    subprocess.run([str(exe)], cwd=temp, check=True)

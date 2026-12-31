"""Exercise actual map/load/restart handlers with a reentrant GAME drain."""
import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asan", action="store_true")
options = parser.parse_args()
root = Path(__file__).resolve().parents[2]
source = (root / "src/server/sv_ccmds.c").read_text(encoding="utf-8")
start = source.index("static qboolean SV_ReadSaveGameHeader(")
end = source.index("//================================================", source.index("void    SV_LoadGame_f", start))
with tempfile.TemporaryDirectory(prefix="cod1-load-barrier-") as temp:
    directory = Path(temp)
    (directory / "server_load_functions.inc").write_text(source[start:end], encoding="utf-8")
    shutil.copyfile(root / "src/server/sv_cod1_render_bsp.inc", directory / "sv_cod1_render_bsp.inc")
    test = Path(__file__).with_name("cod1_server_load_barrier_test.c")
    if os.name == "nt":
        args = ["cl", "/nologo", "/std:c11", "/O2", "/I"+temp, str(test)]
    else:
        args = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", temp, str(test)]
    if options.asan and os.name == "nt":
        dll = "clang_rt.asan_dynamic-i386.dll"
        shutil.copyfile(Path(shutil.which("cl")).parent / dll, directory / dll)
        args.extend(["/fsanitize=address", "/Zi"])
    elif options.asan:
        args.append("-fsanitize=address")
    for campaign in (False, True):
        # Windows can retain the image handle briefly after process exit.
        name = "campaign" if campaign else "base"
        exe = directory / (name + ".exe" if os.name == "nt" else name)
        output = ["/Fe:" + str(exe)] if os.name == "nt" else ["-o", str(exe)]
        flags = []
        if campaign:
            prefix = "/" if os.name == "nt" else "-"
            folder = root / "tools/source-revisions/campaign/src/server"
            flags = [prefix + "DSV_COD1_CAMPAIGN_HANDOFF=1", prefix + "I" + str(folder)]
        subprocess.run(args + flags + output, cwd=temp, check=True)
        subprocess.run([str(exe)], cwd=temp, check=True)

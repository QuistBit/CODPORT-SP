"""Compile and link the existing GAME profile with the patch in build inputs."""
from pathlib import Path
import importlib.util
import os
import shutil
import subprocess
import sys
import types

from proposal_sources import ROOT, all_sources


def msvc_environment():
    dev = Path("C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat")
    result = subprocess.run(
        'cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',
        env=dict(os.environ, CODPORT_VSDEVCMD=str(dev)), capture_output=True, check=True)
    for line in result.stdout.decode("utf-16-le").splitlines():
        if "=" in line and not line.startswith("="):
            name, value = line.split("=", 1)
            os.environ[name] = value


def build():
    msvc_environment()
    os.environ["CODPORT_PROPOSAL_ROOT"] = str(ROOT)
    path = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py"
    spec = importlib.util.spec_from_file_location("build_e0310", path)
    existing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(existing)
    proposal = all_sources()

    def copy_game_sources(source, destination, **kwargs):
        destination = shutil.copytree(source, destination, **kwargs)
        assert Path(source).resolve() == ROOT / "src"
        for name, contents in proposal.items():
            target = Path(destination).parent / name
            target.write_text(contents, encoding="utf-8", newline="\n")
        return destination

    existing.shutil = types.SimpleNamespace(which=shutil.which, copyfile=shutil.copyfile, copytree=copy_game_sources, ignore_patterns=shutil.ignore_patterns)
    existing.main()


if __name__ == "__main__":
    build()

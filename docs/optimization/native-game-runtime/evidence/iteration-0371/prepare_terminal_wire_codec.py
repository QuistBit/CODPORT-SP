"""Prepare the exact header profile used by the ENGINE snapshot codec."""
import json
from pathlib import Path
import shutil

w=Path(__file__).resolve().parent
repo=Path.cwd()
candidate=w/"candidate-src"
engine=w/"wire-engine"
shutil.copytree(candidate/"src",engine/"src")
settings=json.loads((repo/"tools/windows-x86.json").read_text(encoding="utf-8"))
group=next(group for group in settings["wolf"]["compile"] if "src/qcommon/msg.c" in group["sources"])
assert group["headers"]=="118C"
headers=json.loads((repo/"tools/windows-headers.json").read_text(encoding="utf-8"))
for dest,source in headers[group["headers"]].items():
    shutil.copyfile(repo/source,engine/dest)

from pathlib import Path
import json
import shutil
import subprocess

root=Path.cwd()
base=Path(__file__).parent
stage=base/"candidate-src"
for name in (
    "tools/windows-x86.json","tools/windows-headers.json","main/ui/menudef.h","main/training_player.cfg",
):
    dest=stage/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/name,dest)
for name in ("tools/source-revisions","packaging/windows"):
    shutil.copytree(root/name,stage/name,dirs_exist_ok=True)
config=json.loads((root/"tools/windows-x86.json").read_text())
versions=json.loads((root/"tools/windows-headers.json").read_text())
units=("src/server/sv_main.c","src/server/sv_world.c","src/server/sv_game.c")
directory=base/"engine-deps"
directory.mkdir(exist_ok=True)
for path in units:
    group=next(g for g in config["wolf"]["compile"] if path in g["sources"])
    inputs=stage
    if "headers" in group:
        inputs=base/("engine-"+group["headers"])
        shutil.copytree(stage/"src",inputs/"src",dirs_exist_ok=True)
        for destination,version in versions[group["headers"]].items():
            shutil.copyfile(root/version,inputs/destination)
    prefix=inputs.relative_to(base).as_posix()+"/"
    flags=[("/I"+prefix+arg[2:]) if arg.startswith("/I") else arg for arg in group["flags"]]
    name=Path(path).stem
    flags.extend(["/sourceDependencies",str(directory/(name+".json")),prefix+path])
    (base/(name+".rsp")).write_bytes(b"\xff\xfe"+subprocess.list2cmdline(flags).encode("utf-16-le"))

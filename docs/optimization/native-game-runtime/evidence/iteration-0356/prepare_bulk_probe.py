from pathlib import Path
import importlib.util
import json
import subprocess
import sys

repo=Path.cwd()
base=Path(__file__).parent
config=json.loads((repo/"tools/windows-x86.json").read_text())
target="src/game/gsc_host/g_cod1_entity_host.c"
group=next(g for g in config["game"]["compile"] if target in g["sources"])
assert "headers" not in group
flags=[("/Icandidate-src/"+arg[2:]) if arg.startswith("/I") else arg
       for arg in group["flags"]]
flags.extend(["/sourceDependencies","GAME_DEPENDENCIES.json","candidate-src/"+target])
(base/"GAME_COMPILE.rsp").write_bytes(b"\xff\xfe"+subprocess.list2cmdline(flags).encode("utf-16-le"))
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("existing_bone_checks",repo/"tools/tests/run_dobj_bone_query_test.py")
existing=importlib.util.module_from_spec(spec)
spec.loader.exec_module(existing)
folder=base/"witness"
folder.mkdir(exist_ok=True)
existing.extract(folder,Path(sys.argv[1]),existing.EVIDENCE)

"""Load Pathfinder directly to test its fresh GAME start descriptor."""
import argparse
import json
from pathlib import Path
import subprocess
import runpy
import sys

root=Path.cwd()
work=root/"build/native-game-runtime/iteration-0336"
docs=root/"docs/optimization/native-game-runtime/evidence"
earlier=runpy.run_path(str(docs/"iteration-0315/run_partial_child.py"))
native=earlier["native"]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--game",type=Path,default=work/"campaign-entry-game/bin/qagamex86.dll")
args=parser.parse_args()
out=args.out.resolve()
assert out.parent==root/"build/native-campaign-runtime"
commands=out.with_name(out.name+"-commands")
assert not out.exists() and not commands.exists()
old=json.loads((out.parent/"e0330-full-continuous-build-manifest.json").read_bytes())
game=args.game.resolve()
manifest=dict(status="passed",production_src_tree=native.git("rev-parse","HEAD:src"),
    binaries=[dict(**native.pin(game),name=game.name) if row["name"]==game.name else row for row in old["binaries"]],
    scope="Clean map-entry candidate, reused observation-only x86 ENGINE, CGAME and UI.")
manifest_path=out.with_name(out.name+"-build-manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
config=argparse.Namespace(case="port",experiment="E0339",capture_crash=False,record_events=False,
    steam_dir=None,mesa_extension_max_year=None,
    mesa_manifest=out.parent/"dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json",
    test_mouse_controls=False,test_mouse_preset="basic",out=out,map="pathfinder",menu=False,
    seconds=900,build_manifest=manifest_path,assets_manifest=docs/"iteration-0049/map-process-report.json")
plan=native.make_plan(config)
assert plan["command"][-2:]==["+spmap","pathfinder"]
for name in ("s_e0331Pcm","ui_e0337ClickPregame"):
    plan["command"][-2:-2]=["+set",name,"1"]
    plan["settings"][name]="1"
assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
plan["diagnostic_scope"]=dict(question="Does fresh BSP-derived owner select and start the original Pathfinder Session?",
    expected="Native profile, exact original VFS preparation, normal ClientBegin, original root with real early services.",
    outside_scope="Direct Pathfinder admission witness; not natural campaign acceptance or comparable FPS.",
    source_tree=native.git("rev-parse","HEAD:src"),game_patch=native.pin(Path(__file__).with_name("campaign-entry.patch")),
    command_files=str(commands))
commands.mkdir()
sys.stdin=earlier["CommandFiles"](commands)
native.run(plan)

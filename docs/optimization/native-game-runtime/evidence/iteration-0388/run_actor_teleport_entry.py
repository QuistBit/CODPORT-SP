"""Load Pathfinder directly to test its fresh GAME start descriptor."""
import argparse
import json
from pathlib import Path
import subprocess
import runpy
import sys

root=Path.cwd()
work=root/"build/native-game-runtime/iteration-0388"
docs=root/"docs/optimization/native-game-runtime/evidence"
earlier=runpy.run_path(str(docs/"iteration-0315/run_partial_child.py"))
native=earlier["native"]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--game",type=Path,default=work/"game-audit/bin/qagamex86.dll")
parser.add_argument("--engine",type=Path,default=root/"build/native-game-runtime/iteration-0386/engine-candidate/bin/WolfSP.exe")
args=parser.parse_args()
out=args.out.resolve()
assert out.parent==root/"build/native-campaign-runtime"
commands=out.with_name(out.name+"-commands")
assert not out.exists() and not commands.exists()
old=json.loads((out.parent/"e0330-full-continuous-build-manifest.json").read_bytes())
game=args.game.resolve()
engine=args.engine.resolve()
selected={game.name:game,engine.name:engine}
manifest=dict(status="passed",production_src_tree=native.git("rev-parse","HEAD:src"),
    binaries=[dict(**native.pin(selected[row["name"]]),name=row["name"]) if row["name"] in selected else row for row in old["binaries"]],
    scope="Matched x86 ENGINE/GAME ABI 78 candidate, prior CGAME/UI with the same client ABI.")
manifest_path=out.with_name(out.name+"-build-manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
config=argparse.Namespace(case="port",experiment="E0390",capture_crash=False,record_events=False,
    steam_dir=None,mesa_extension_max_year=None,
    mesa_manifest=out.parent/"dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json",
    test_mouse_controls=False,test_mouse_preset="basic",out=out,map="pathfinder",menu=False,
    seconds=900,build_manifest=manifest_path,assets_manifest=docs/"iteration-0049/map-process-report.json")
plan=native.make_plan(config)
assert plan["command"][-2:]==["+spmap","pathfinder"]
for name in ("ui_e0337ClickPregame",):
    plan["command"][-2:-2]=["+set",name,"1"]
    plan["settings"][name]="1"
assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
plan["diagnostic_scope"]=dict(question="Does the actual Actor teleport let the original Pathfinder graph pass the E0388 cover_crouch:82 binding stop and start?",
    expected="Pass animscripts/cover_crouch:82 receiver binding, then observe normal ClientBegin and the original Pathfinder root or the next concrete first blocker.",
    outside_scope="Fresh direct Pathfinder diagnostic, with a receiver index printed only following a real binding refusal. Natural sequence, held-grenade gameplay and hardware performance remain separate.",
    source_tree=native.git("rev-parse","HEAD:src"),game_candidate=native.pin(game),engine_candidate=native.pin(engine),
    command_files=str(commands))
commands.mkdir()
sys.stdin=earlier["CommandFiles"](commands)
native.run(plan)

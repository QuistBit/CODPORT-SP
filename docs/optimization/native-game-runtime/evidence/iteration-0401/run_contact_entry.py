"""Load Pathfinder directly to test its fresh GAME start descriptor."""
import argparse
import json
from pathlib import Path
import subprocess
import runpy
import sys

root=Path.cwd()
work=root/"build/native-game-runtime/iteration-0401"
docs=root/"docs/optimization/native-game-runtime/evidence"
earlier=runpy.run_path(str(docs/"iteration-0315/run_partial_child.py"))
native=earlier["native"]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--game",type=Path,default=work/"game-final/bin/qagamex86.dll")
parser.add_argument("--engine",type=Path,default=root/"build/native-game-runtime/iteration-0386/engine-candidate/bin/WolfSP.exe")
args=parser.parse_args()
out=args.out.resolve()
assert out.parent==root/"build/native-campaign-runtime"
commands=out.with_name(out.name+"-commands")
assert not out.exists() and not commands.exists()
old=json.loads((out.parent/"e0330-full-continuous-build-manifest.json").read_bytes())
game=args.game.resolve()
engine=args.engine.resolve()
assert native.pin(game)['sha256'].lower()=="4f328fbcd88c28bf6dabb6999d0ab842b7a71824c398c388b1f950ae675b0594"
assert native.pin(engine)['sha256'].lower()=="84b3419c9c6fd8653bfea89d29e7de8a7a180e338ef8185c3d60088e02ea5922"
selected={game.name:game,engine.name:engine}
manifest=dict(status="passed",production_src_tree=native.git("rev-parse","HEAD:src"),
    binaries=[dict(**native.pin(selected[row["name"]]),name=row["name"]) if row["name"] in selected else row for row in old["binaries"]],
    scope="Matched x86 ENGINE/GAME ABI 78 candidate, prior CGAME/UI with the same client ABI.")
manifest_path=out.with_name(out.name+"-build-manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
config=argparse.Namespace(case="port",experiment="E0403",capture_crash=False,record_events=False,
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
plan["diagnostic_scope"]=dict(question="Does the full prediction family pass E0390 death:352 in the current physical GAME binding pass?",
    expected="Pass BeginPrediction and EndPrediction and record the next actual runtime preparation stop, or initial root evidence.",
    outside_scope="Direct startup only. No campaign transition, hardware measurement or runtime prediction claim.",
    parent="dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4",candidate_sources="8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050",
    source_tree=native.git("rev-parse","HEAD:src"),game_candidate=native.pin(game),engine_candidate=native.pin(engine),
    command_files=str(commands))
commands.mkdir()
sys.stdin=earlier["CommandFiles"](commands)
native.run(plan)

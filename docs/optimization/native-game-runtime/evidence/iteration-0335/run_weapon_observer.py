"""Run an ordinary Training route with the scoped prone VM command candidate."""
from pathlib import Path
import subprocess
import runpy
import sys
import argparse
import json

ROOT=Path.cwd()
WORK=Path(__file__).resolve().parent
BASE=ROOT/"build/native-game-runtime"
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=runpy.run_path(str(DOCS/"iteration-0315/run_partial_child.py"))
native=earlier["native"]

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--experiment",default="E0337")
parser.add_argument("--seconds",type=int,default=3600)
parser.add_argument("--sparse",action="store_true")
entry=parser.add_mutually_exclusive_group()
entry.add_argument("--manual-pregame",action="store_true")
entry.add_argument("--native-pregame",action="store_true")
args=parser.parse_args()
out=args.out.resolve()
assert out.parent==ROOT/"build/native-campaign-runtime" and not out.exists()
commands=out.with_name(out.name+"-commands")
assert not commands.exists()
voice=BASE/"iteration-0329"
files=[
    voice/"engine-pcm/bin/WolfSP.exe",
    BASE/"iteration-0334/course-retirement-game/bin/qagamex86.dll",
    WORK/"weapon-observer-cgame/bin/cgamex86.dll",
    (WORK/"pregame-ui/bin/uix86.dll" if args.native_pregame else BASE/"iteration-0311/observed-game/bin/uix86.dll"),
]
manifest=dict(status="passed",production_src_tree=native.git("rev-parse","HEAD:src"),
    binaries=[dict(**native.pin(path),name=path.name) for path in files],
    scope="Private GAME with the generic VM operation class and original E0331 route/PCM witnesses.")
manifest_path=out.with_name(out.name+"-build-manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
config=argparse.Namespace(case="port",experiment=args.experiment,capture_crash=False,record_events=False,
    steam_dir=None,mesa_extension_max_year=None,
    mesa_manifest=ROOT/"build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json",
    test_mouse_controls=False,test_mouse_preset="basic",out=out,map="training",menu=False,
    seconds=args.seconds,build_manifest=manifest_path,
    assets_manifest=DOCS/"iteration-0049/map-process-report.json")
plan=native.make_plan(config)
assert plan["command"][-2:]==["+spmap","training"]
names=("cg_e0330Route","s_e0331Pcm")
if args.native_pregame:
    names+=("ui_e0337ClickPregame",)
elif not args.manual_pregame:
    names+=("ui_e0313AcknowledgePause",)
if args.sparse:
    names+=("g_cod1NativeAnimTree","g_cod1NativeDObj")
for name in names:
    plan["command"][-2:-2]=["+set",name,"1"]
    plan["settings"][name]="1"
plan["command"][-2:-2]=["+set","cl_anglespeedkey","0.1"]
plan["settings"]["cl_anglespeedkey"]="0.1"
assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
plan["diagnostic_scope"]=dict(
    question="Can the ordinary pickup show owned M1 ammo and transmit a chosen weapon through the next usercmd into the server snapshot?",
    expected="Observe client snapshot ownership, raw M1 ammo, client selection and usercmd before and after the original pickup; continue ordinary objectives while supported.",
    outside_scope="E0333 plus the proposed exact placed-actor retirement read, private CGAME control overlay, E0331 software PCM output, dense profile; original resources and active source untouched. Full Training requires a natural us_intro transition.",
    source_tree=native.git("rev-parse","HEAD:src"),
    game_patch=native.pin(DOCS/"iteration-0331/prone-command.patch"),
    retirement_patch=native.pin(BASE/"iteration-0334/course-retirement.patch"),
    command_files=str(commands),profile="sparse_dobj" if args.sparse else "dense")
commands.mkdir()
sys.stdin=earlier["CommandFiles"](commands)
native.run(plan)

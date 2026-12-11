"""Run the private regular-input CGAME overlay through the existing owned supervisor."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path.cwd()
WORK = Path(__file__).resolve().parent
BASE = ROOT / "build/native-game-runtime"
helper = runpy.run_path(str(ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0315/run_partial_child.py"))
native = helper["native"]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out", required=True, type=Path)
parser.add_argument("--seconds", type=int, default=3600)
parser.add_argument("--gate-observer", action="store_true")
args = parser.parse_args()
out = args.out.resolve()
assert out.parent == ROOT / "build/native-campaign-runtime" and not out.exists()
commands = out.with_name(out.name + "-commands")
assert not commands.exists()

prior = BASE / "delivery-fa1c2ac/windows-x86/bin"
game = (WORK / "gate-game/bin/qagamex86.dll" if args.gate_observer
        else BASE / "iteration-0313/observed-final/bin/qagamex86.dll")
ui = BASE / "iteration-0311/observed-game/bin/uix86.dll"
files = [prior / "WolfSP.exe", game, WORK / "route-cgame-final/bin/cgamex86.dll", ui]
manifest = dict(status="passed", production_src_tree=native.git("rev-parse","HEAD:src"),
                binaries=[dict(**native.pin(path), name=path.name) for path in files],
                scope="Private CGAME button-and-snapshot observer with previously qualified GAME Look observer.")
manifest_path = out.with_name(out.name + "-build-manifest.json")
manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
config = argparse.Namespace(case="port", experiment="E0330", capture_crash=False,
    record_events=False, steam_dir=None, mesa_extension_max_year=None,
    mesa_manifest=ROOT/"build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json",
    test_mouse_controls=False, test_mouse_preset="basic", out=out, map="training", menu=False,
    seconds=args.seconds, build_manifest=manifest_path,
    assets_manifest=ROOT/"docs/optimization/native-game-runtime/evidence/iteration-0049/map-process-report.json")
plan = native.make_plan(config)
assert plan["command"][-2:] == ["+spmap", "training"]
for name in ("ui_e0313AcknowledgePause", "cg_e0330Route"):
    plan["command"][-2:-2] = ["+set", name, "1"]
    plan["settings"][name] = "1"
assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs")) < 1024
plan["diagnostic_scope"] = dict(
    question="Can the current Training architecture progress through its native sign, touch and Elder-to-Foley boundaries using ordinary accepted client commands?",
    expected="Observe server-backed view/motion, objective progression and, if reached, the stock Look notification at training::go_gate.",
    outside_scope="The diagnostic uses ordinary client commands with a private CGAME driver and startup menu acknowledgement. Full Training/us_intro and production admission remain separate.",
    command_files=str(commands),
    gate_observer=args.gate_observer,
)
commands.mkdir()
sys.stdin = helper["CommandFiles"](commands)
native.run(plan)

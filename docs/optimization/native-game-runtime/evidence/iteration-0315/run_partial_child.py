"""Run one private diagnostic with the ordinary connected-player startup."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools/automation"))
import native_campaign_runtime as native


class CommandFiles:
    """Feed the stock owned-process supervisor its existing command grammar."""
    def __init__(self, directory):
        self.directory = directory

    def __iter__(self):
        seen = set()
        while True:
            for path in sorted(self.directory.glob("*.cmd")):
                if path in seen:
                    continue
                command = path.read_text(encoding="ascii").strip()
                if re.fullmatch(r"status|stop|extend [1-9][0-9]{0,5}", command):
                    seen.add(path)
                    yield command
            time.sleep(.25)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", required=True, type=Path)
    parser.add_argument("--game-module", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--commands", required=True, type=Path)
    parser.add_argument("--inspect-cached",action="store_true")
    parser.add_argument("--seconds", default=3600, type=int)
    args = parser.parse_args()
    base = ROOT / "build/native-game-runtime"
    stage = args.build.resolve()
    out = args.out.resolve()
    commands = args.commands.resolve()
    assert stage.is_relative_to(base) and commands.is_relative_to(base)
    assert not commands.exists() and not out.exists()
    prior = base / "delivery-fa1c2ac/windows-x86/bin"
    game = args.game_module.resolve() if args.game_module else stage / "bin/qagamex86.dll"
    files = [prior / "WolfSP.exe", game,
             prior / "cgamex86.dll", stage / "bin/uix86.dll"]
    for path in files:
        assert path.stat().st_size>10000
    manifest = dict(status="passed", production_src_tree=native.git("rev-parse","HEAD:src"),
                    binaries=[dict(**native.pin(path),name=path.name) for path in files],
                    scope="Chosen GAME from the active base or private overlay, with an opt-in UI observation module.")
    manifest_path = commands.parent / (out.name + "-build-manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    config = argparse.Namespace(case="port", experiment="E0317", capture_crash=False,
        record_events=False, steam_dir=None, mesa_extension_max_year=None,
        mesa_manifest=ROOT/"build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json",
        test_mouse_controls=False, test_mouse_preset="basic", out=out, map="training", menu=False,
        seconds=args.seconds, build_manifest=manifest_path,
        assets_manifest=ROOT/"docs/optimization/native-game-runtime/evidence/iteration-0049/map-process-report.json")
    plan = native.make_plan(config)
    assert plan["command"][-2:]==["+spmap","training"]
    plan["command"][-2:-2]=["+set","ui_e0313AcknowledgePause","1"]
    plan["settings"]["ui_e0313AcknowledgePause"]="1"
    mode="2" if args.inspect_cached else "1"
    plan["command"][-2:-2]=["+set","g_cod1DiagPartialEye",mode]
    plan["settings"]["g_cod1DiagPartialEye"]=mode
    assert len(subprocess.list2cmdline(plan["command"][1:]).encode("mbcs"))<1024
    plan["diagnostic_scope"] = dict(
        question=("Can the real issued owner window read its ASB matrix and revalidate the final receipt while returning its unchanged cached value?"
                  if args.inspect_cached else "Can a controlled GetEye child use the actual partial Actor controller window, and is a committed cold foreign ASB receiver naturally available there?"),
        expected="Observe the real partial step and native queued task, controlled child, same-tick owner cache and, if naturally ready, a cold foreign read through the real VM/Session/GAME and resume.",
        outside_scope="This launch supplies no gameplay input. It qualifies only the reached native window with a controlled script caller. It cannot certify Elder/Foley or natural full Training/us_intro.",
        command_files=str(commands))
    commands.mkdir()
    sys.stdin = CommandFiles(commands)
    native.run(plan)


if __name__ == "__main__":
    main()

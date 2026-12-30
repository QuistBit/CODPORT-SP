#!/usr/bin/env python3
"""Compare real SP Actor frames before and after the synchronized death wave.

Run capture twice in separate fresh home directories, then use compare on
those directories. No pixel tolerance or time shifting. Keep the entire
startup in the report. The initial fade integrates trap_Milliseconds() and
can differ even at fixedtime 25. This is a regression test between builds,
not a retail reference or a performance measurement.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
from types import SimpleNamespace

import bench
from campaign_log import read_log
from death_audit import console_event
from report import require

# Allow the batch menu to append cod1pregamestart. A tail of explicit wait
# and screenshot commands would leave the world hidden by the pregame fade.
CFG = (b"set fixedtime 200\nwait 6\nset fixedtime 25\nfixedtime\n"
       b"set con_notifytime 0\nset cl_avidemo 40\ncl_avidemo\n")
SIZE = (960, 540)
FRAMES = [[4 + i, 1050 + (i // 2) * 50] for i in range(220)]
# CL_Frame requests a readback of the previous image. Keep the same request
# indices in both runs, including the two immediately before event frame 126.
START = 120
GAME = "qagamex86.dll"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def options(port, game):
    return SimpleNamespace(port=port, game=game, visible=False, seed=2003, cap=60,
                           clock_offset=0, commands="fixed", vm="results",
                           resolution=list(SIZE), software=True, timeout=390, warmup=1000,
                           duration=4500, thread_clock=True, profile=0)


def command(args, folder, count):
    cmd = bench.command(args, folder, "damage", count)
    require(cmd[-2:] == ["+spmap", "actor_benchmark"], "check startup order")
    cmd[-2] = "+spdevmap"
    cmd.extend(["+exec", "ab_visual.cfg"])
    enc = "mbcs" if os.name == "nt" else "utf-8"
    require(sum(s.startswith("+") for s in cmd) <= 31 and
            len(subprocess.list2cmdline(cmd[1:]).encode(enc)) < 1024, "shorten startup paths")
    return cmd


def inputs(args, folder):
    main = folder / "main"
    files = ("ab_visual.cfg", "ab_vm.cfg", "maps/actor_benchmark.bsp", "maps/actor_benchmark.gsc")
    for key in files:
        p = args.port / "main" / key
        require(not p.exists() or bench.digest(p) == bench.digest(main / key),
                "different installed input " + key)
    require((main/"ab_visual.cfg").read_bytes() == CFG and
            (main/"ab_vm.cfg").read_bytes() == bench.vm_config(args.vm), "wrong capture script")
    return dict(local={k: bench.digest(main/k) for k in files}, archives=bench.assets(args.game),
                software_gl={n: bench.digest(args.port/n)
                             for n in ("opengl32.dll", "libgallium_wgl.dll")})


def capture(port, game, folder, count):
    require(not port.is_relative_to(game) and not game.is_relative_to(port) and
            not folder.is_relative_to(game) and not folder.is_relative_to(port),
            "use separate game, port and capture directories")
    args = options(port, game)
    cmd = command(args, folder, count)
    files = bench.identify(port)
    folder.mkdir(parents=True)
    require(shutil.disk_usage(folder).free > 450 * 1024**2, "need 450 MiB for one run")
    main = folder/"main"
    bench.install(main)
    with (main/"ab_vm.cfg").open("xb") as f:
        f.write(bench.vm_config(args.vm))
    with (main/"ab_visual.cfg").open("xb") as f:
        f.write(CFG)
    data = inputs(args, folder)
    bench.store(folder/"launch.json", dict(command=cmd, files=files, inputs=data))
    bench.execute(args, folder, cmd)
    result = inspect(folder, count)
    bench.store(folder/"pixels.json", result)
    print("screenshots", len(result["frames"]), "wave SHA256", result["wave"])


def pixels(raw, size=SIZE):
    header = struct.pack("<BBB9xHHBB", 0, 0, 2, *size, 24, 0)
    require(len(raw) == 18 + size[0] * size[1] * 3 and raw[:18] == header,
            "expected complete 24-bit BGR bottom-up TGA")
    data = raw[18:]
    return sha(data), len(set(data[::997]))


def image_rows(folder, times):
    root = folder/"screenshots"
    expected = [f"shot{i:04}.tga" for i in range(len(times))]
    require(root.resolve() == root and sorted(p.name for p in root.iterdir()) == expected,
            "missing, additional or misnumbered screenshots")
    rows = []
    for i, (frame, time_ms) in enumerate(times):
        path = root/expected[i]
        require(path.resolve() == path and path.is_file(), "indirect screenshot")
        digest, levels = pixels(path.read_bytes())
        require(i < START or levels >= 32, "blank or low variation event frame")
        rows.append(dict(index=i, request=frame, tick=time_ms, pixels=digest))
    require(len({x["pixels"] for x in rows[START:]}) > 1, "frozen event frames")
    return rows


def evidence(main, count):
    event = console_event(main, 4100, count, 3050)
    data = (main/"console.log").read_bytes()
    require(sha(data) == event["console_sha256"] and event["frame"] == 126,
            "changed console log or shifted death frame")
    text = data.decode("latin1")
    bench.verify_executor(text, "results")
    lines = text.splitlines()
    for expected in ('"fixedtime" is:"25^7" default:"0^7"', '"cl_avidemo" is:"40^7" default:"0^7"',
                     "[ActorBench] pregame start=1 pause=0 catcher=0"):
        require(lines.count(expected) == 1, "missing or repeated startup " + expected)
    records, errors = read_log(data, "actor_benchmark")
    require(not errors and len(records) == 1, "bad game clock")
    record = records[0]
    times = [[f[2], f[0]] for f in record["frames"]]
    require(times == FRAMES, "shifted frame/simulation sequence")
    require(record["meta"]["resolution"] == list(SIZE) and record["meta"]["software"],
            "expected software 960x540")
    names = ("GL_VENDOR: ", "GL_RENDERER: ", "GL_VERSION: ")
    drivers = sorted({s for s in lines if s.startswith(names)})
    require(len(drivers) == 3 and all(any(s.startswith(n) for s in drivers) for n in names),
            "missing or changed GL identity")
    owners = [{k: v for k, v in row.items() if k != "line"} for row in event["owners"]]
    samples = [s for s in lines if s.startswith("[ActorBench] sample ")]
    require(len(samples) >= 5, "incomplete actor state")
    return dict(count=count, drivers=drivers, owners=owners, samples=samples,
                damage=event["damage"]), event["console_sha256"]


def sequence(rows):
    return sha(b"".join(bytes.fromhex(r["pixels"]) for r in rows))


def inspect(folder, count):
    launch = read(folder/"launch.json")
    process = read(folder/"process.json")
    require(process["exit_code"] == 0 and process["aborted"] is None, "unfinished run")
    cmd = launch["command"]
    args = options(Path(cmd[0]).parent, Path(cmd[cmd.index("fs_cdpath")+1]))
    require(cmd == command(args, folder, count), "launch or home changed")
    require(launch["files"] == bench.identify(args.port), "port changed")
    require(inputs(args, folder) == launch["inputs"], "capture inputs changed")
    main = folder/"main"
    conditions, log = evidence(main, count)
    conditions["inputs"] = launch["inputs"]
    frames = image_rows(main, FRAMES)
    return dict(schema="actor-pixels-v1", conditions=conditions, files=launch["files"],
                console_sha256=log, frames=frames, wave=sequence(frames[START:]))


def confirm(folder, count):
    run = inspect(folder, count)
    require(run == read(folder/"pixels.json"), "capture receipt or frames changed")
    return run


def compare(left, right, allow_game_change=False):
    require(left["schema"] == right["schema"] == "actor-pixels-v1" and
            left["conditions"] == right["conditions"], "different actor or capture inputs")
    same_game = left["files"][GAME] == right["files"][GAME]
    require(same_game or allow_game_change, "different GAME module")
    for run in (left, right):
        rows = run["frames"]
        require([[f["index"], f["request"], f["tick"]] for f in rows] ==
                [[i, *pair] for i, pair in enumerate(FRAMES)], "unpaired request sequence")
        require(all(re.fullmatch(r"[a-f0-9]{64}", x["pixels"]) for x in rows) and
                sequence(rows[START:]) == run["wave"], "malformed frame signature")
    changed = [i for i, (a, b) in enumerate(zip(left["frames"], right["frames"]))
               if a["pixels"] != b["pixels"]]
    return dict(schema="actor-pixel-pair-v1", count=left["conditions"]["count"],
                game_identical=same_game, frames=len(FRAMES), wave_from_index=START,
                changed_before=[i for i in changed if i < START],
                changed_wave=[i for i in changed if i >= START],
                left=left, right=right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    capture_args = subs.add_parser("capture")
    capture_args.add_argument("--port", type=Path, required=True)
    capture_args.add_argument("--game", type=Path, required=True)
    compare_args = subs.add_parser("compare")
    compare_args.add_argument("left", type=Path)
    compare_args.add_argument("right", type=Path)
    compare_args.add_argument("--allow-game-change", action="store_true")
    for p in (capture_args, compare_args):
        p.add_argument("--count", type=int, required=True, choices=(4, 16, 32))
        p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(not args.out.exists(), "use a fresh output")
    if args.action == "capture":
        capture(args.port.resolve(), args.game.resolve(), args.out.resolve(), args.count)
        return
    require(not args.left.samefile(args.right), "use two independent runs")
    pair = compare(confirm(args.left.resolve(), args.count), confirm(args.right.resolve(), args.count),
                   args.allow_game_change)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(pair, f, indent=2, allow_nan=False)
        f.write("\n")
    print("different readbacks before window", len(pair["changed_before"]),
          "in window", len(pair["changed_wave"]))
    if pair["changed_wave"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

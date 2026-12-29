#!/usr/bin/env python3
"""Exercise the SP Actor matrix one isolated engine process at a time.

The runner sets ab_batch=1 and ab_exit=1. In a fresh local actor_benchmark
session the UI focuses the visible Start action and sends Enter within that
menu. No operating-system input is generated. Interactive spmap sessions
without those flags keep the normal diary.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

from build import CASES, COUNTS, MAX_ACTORS, install
from report import Profile, require, stats
from campaign_log import extract
from bench_progress import Progress, batches
import sound_backend
# build.py adds the existing diagnostic tools directory to the import path.
from run import MODULES, assets, resolution, store

ERROR = re.compile(rb"^(?:ERROR:|\[GSC\] stack VM compilation failed:|\[GSC R77\].*failed|Campaign GSC.*failed|Com_Error|"
                   rb"\[R227\] sound completion failed:|\[R229\] finale frame refused:|"
                   rb"\[R216\] grenade bootstrap/currentness failed:|\[Campaign\] changelevel frame ownership refused|"
                   rb"\[GSC\] paused frame lost its owner at |\[GSC_TICK_ABORT\]|"
                   rb"\[ActorBench\] pregame Start unavailable|Campaign Actor.*failed|Actor controller failed|drop:|\*+ ERROR:)", re.M)

def engine_failure(raw):
    """Report the first session failure even after a clean process exit."""
    problem = ERROR.search(raw)
    if problem is None:
        return None
    return raw[problem.start():problem.start()+256].splitlines()[0].decode("latin1")


FIELDS = "ms steps actors live wire moving enemies peak born moved hurt died acquired poses state".split()
WITNESSES = "contact animation playing done hit lastspawn waited".split()
ACTIONS = ("shots fireevents cover_claim cover_arrive cover_hold cover_switch follow_bound "
           "follow_pending follow_goal follow_route follow_moved follow_arrive follow_switch").split()
LEADER = "steps inputs moved turns state".split()
BEGIN = 1050


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def identify(port):
    files = {f: digest(port/f) for f in MODULES}
    manifest = port/"manifest.json"
    if manifest.is_file():
        source = json.loads(manifest.read_text("utf8"))
        require(all(source["files"][p]["sha256"] == h for p, h in files.items()), "Lite manifest mismatch")
    return files


def fields(line, required):
    pairs = re.findall(r"(\w+)=([^\s]+)", line)
    d = dict(pairs)
    require(len(pairs) == len(d) and set(required) <= d.keys(), f"bad record {line}")
    out = {}
    for key in required:
        if key == "state":
            require(re.fullmatch(r"[a-fA-F0-9]{8}", d[key]), "invalid state hash")
            out[key] = d[key]
        else:
            require(d[key].isdigit(), f"invalid {key}")
            out[key] = int(d[key])
    return out


def environment(text, audio=None):
    if audio is None:
        audio = sound_backend.evidence(text.splitlines())

    def match(expr):
        part = re.search(expr, text, re.M)
        return part[1].strip() if part else None
    return dict(vendor=match(r"^GL_VENDOR: (.+)"), renderer=match(r"^GL_RENDERER: (.+)"),
                version=match(r"^GL_VERSION: (.+)"),
                audio=sound_backend.identity(audio))


def frame_times(text, start, stop):
    series = []
    previous = None
    pattern = r"^\[GSC_FRAME\] map=actor_benchmark time=(\d+) frame=(\d+) wall_us=([0-9.]+)"
    for clock, frame, wall in re.findall(pattern, text, re.M):
        if start <= int(clock) < stop:
            require(previous is None or int(frame) == previous + 1, "frame sequence interrupted")
            previous = int(frame)
            require(float(wall) > 0, "invalid wall clock")
            series.append(float(wall))
    return stats(series, .001)


def validate_actions(case, count, last, w, a, leader, length, fixed=False, stationary=False):
    require(all(v in (0, 1) for v in w.values()), "invalid script evidence")
    require(a["fireevents"] <= a["shots"], "weapon event without a shot")
    require(a["cover_switch"] <= a["cover_hold"] <= a["cover_arrive"] <= a["cover_claim"],
            "inconsistent cover history")
    require(a["follow_arrive"] <= a["follow_moved"] <= a["follow_route"] <=
            a["follow_goal"] <= a["follow_bound"] <= last["born"] and
            a["follow_pending"] <= a["follow_bound"], "inconsistent follow history")
    if not count:
        require(not any(a.values()) and not any(w.values()), "events on an empty control")
    if case == "waiting" and count:
        require(w["waited"], "the waiting thread did not resume")
    if case == "combat" and count >= 2:
        require(a["fireevents"], "no published NPC weapon fire")
    if case == "cover" and count >= 2:
        require(a["cover_switch"], "no actor reached and held two distinct cover nodes")
    if case == "follow" and not stationary:
        require(leader and leader["steps"] == length // 50 and
                leader["inputs"] == max(0, min(length, 6000) - 1500) // 50,
                "leader did not receive the prescribed commands")
        require(leader["moved"] and (length < 5500 or leader["turns"] >= 2),
                "leader did not follow the prescribed route")
    elif fixed or stationary:
        # External forces can move the player even with all axes neutral.
        require(leader and leader["steps"] == length // 50 and leader["inputs"] == 0
                and 0 <= leader["turns"] <= leader["moved"] <= leader["steps"],
                "missing or invalid neutral player command sequence")
    else:
        require(leader is None, "unexpected player input playback")
    if case == "follow" and count:
        require(a["follow_moved"], "no assigned follower advanced along a route")


def clock_valid(offset):
    return type(offset) is int and 0 <= offset <= 3600000 and offset % 50 == 0


def start_error(epoch, seed, expected_seed, clock_offset=0):
    if epoch != BEGIN + clock_offset or seed != expected_seed:
        return (f"unexpected begin time={epoch} seed={seed}, "
                f"expected time={BEGIN + clock_offset} seed={expected_seed}")
    return None


def poll_error(progress, args):
    if progress.begin_count > 1:
        return "incomplete or restarted benchmark"
    row = progress.first_begin
    return start_error(row["time"], row["seed"], args.seed, getattr(args, "clock_offset", 0)) if row else None


def retry_start(args):
    """Check a rejected start from an immutable, completed matrix. Never replay a command from disk."""
    name, key = args.retry_start
    path = Path(name).resolve()
    encoded = path.read_bytes()
    old = json.loads(encoded)
    require(old["schema"] == "actor-matrix-v1" and old.get("unchanged") is True and "retry" not in old,
            "need a completed original matrix with unchanged inputs")
    require(old["source"] == args.source, "different source build")
    require(not args.out.is_relative_to(path.parent), "use a separate output outside the original matrix")
    row = old["trials"][key]
    case, count, repeat = row["case"], row["count"], row["repeat"]
    require(row["status"] == "INVALID" and case in CASES and type(count) is int and
            0 <= count <= MAX_ACTORS and (case != "empty" or count == 0) and
            type(repeat) is int and 0 <= repeat < 100 and key == f"{case}-{count:02d}-{repeat:02d}",
            "only one original INVALID start may be retried")
    conf = old["settings"]
    for field in ("duration", "warmup", "seed", "cap", "profile"):
        require(type(conf[field]) is int, "invalid saved setting " + field)
        setattr(args, field, conf[field])
    require(type(conf["software"]) is bool and args.profile in range(4), "invalid saved profile")
    args.software = conf["software"]
    args.pcm = conf.get("pcm", False)
    require(type(args.pcm) is bool, "invalid saved PCM option")
    args.vm = conf.get("vm")
    require(args.vm in (None, "results", "stack"), "unknown saved executor")
    args.commands = conf.get("commands", "legacy")
    require(args.commands in ("legacy", "fixed", "stationary"), "unknown player command mode")
    args.thread_clock = conf.get("thread_clock", False)
    require(type(args.thread_clock) is bool, "invalid saved thread option")
    args.clock_offset = conf.get("clock_offset", 0)
    require(clock_valid(args.clock_offset), "invalid saved clock offset")
    args.resolution = resolution("x".join(map(str, conf["resolution"])))
    args.case, args.count, args.repeat = [case], [count], 1
    args.hash_pk3 = any("sha256" in info for info in old["archives"].values())
    folder = path.parent / key
    launch = json.loads((folder/"launch.json").read_bytes())
    process = json.loads((folder/"process.json").read_bytes())
    log = (folder/"main/console.log").read_bytes()
    begins = re.findall(rb"^\[ActorBench\] begin time=(\d+) seed=(\d+)\r?\n", log, re.M)
    require(len(begins) == len(re.findall(rb"^\[ActorBench\] begin ", log, re.M)) == 1 and
            not ERROR.search(log), "original log has no unique clean start")
    epoch, seed = map(int, begins[0])
    reason = start_error(epoch, seed, args.seed, args.clock_offset)
    actual = process["progress"]["begin"]
    require(reason and actual["time"] == epoch and actual["seed"] == seed,
            "no confirmed begin mismatch")
    # Earlier runners combined clock, seed and end-time failure in a single message.
    legacy = (row["reason"] == "unexpected clock or seed" and process["aborted"] is None and
              process["exit_code"] == 0 and
              process["progress"]["end"]["time"] == epoch + args.duration + args.warmup)
    require(legacy or row["reason"] == process["aborted"] == reason,
            "an invalid end, timeout or engine error cannot be retried")
    if args.vm or args.pcm:
        verify_vm_config(folder, args.vm, launch, args.pcm)
    require(launch["command"] == command(args, folder, case, count), "original launch settings changed")
    link = dict(matrix=Path(os.path.relpath(path, args.out)).as_posix(),
                matrix_sha256=hashlib.sha256(encoded).hexdigest(), original=key,
                attempt=key+"-retry-01", reason=reason)
    return dict(link=link, repeat=repeat, maps=launch["maps"], matrix=old)


def inspect(text, case, count, seed, length, warmup, fixed=False, stationary=False, clock_offset=0):
    failure = engine_failure(text.encode("latin1", "replace"))
    require(failure is None, failure)
    start = re.findall(r"^\[ActorBench\] begin time=(\d+) seed=(\d+)", text, re.M)
    end = re.findall(r"^\[ActorBench\] end time=(\d+)", text, re.M)
    require(len(start) == len(end) == 1, "incomplete or restarted benchmark")
    epoch, actual = map(int, start[0])
    why = start_error(epoch, actual, seed, clock_offset)
    require(why is None, why)
    receipts = [line for line in text.splitlines() if line.startswith("[ActorBench] clock ")]
    expected = [f"[ActorBench] clock offset={clock_offset}"] if clock_offset else []
    require(receipts == expected, "missing or unexpected benchmark clock offset")
    require(int(end[0]) == epoch + length, f"unexpected end time={end[0]}, expected {epoch + length}")
    rows = [fields(x, FIELDS) for x in re.findall(r"^\[ActorBench\] sample (.*)", text, re.M)]
    events = [fields(x, WITNESSES) for x in re.findall(r"^\[ActorBench\] witnesses (.*)", text, re.M)]
    require(len(events) == 1 and rows and rows[0]["ms"] == 0 and rows[-1]["ms"] == length,
            "missing scenario evidence")
    require(all(b["ms"] > a["ms"] for a, b in zip(rows, rows[1:])) and
            all(r["steps"] * 50 == r["ms"] + 50 for r in rows), "non-monotone simulation clock")
    w = events[0]
    last = rows[-1]
    actions = [fields(x, ACTIONS) for x in re.findall(r"^\[ActorBench\] actions (.*)", text, re.M)]
    leaders = [fields(x, LEADER) for x in re.findall(r"^\[ActorBench\] leader (.*)", text, re.M)]
    require(len(actions) == 1 and len(leaders) <= 1, "missing or duplicated action data")
    leader = leaders[0] if leaders else None
    validate_actions(case, count, last, w, actions[0], leader, length, fixed, stationary)
    require(last["peak"] == count and last["born"] == count, "actor creation count mismatch")
    if case == "spawn":
        require(not count or w["lastspawn"], "spawn sequence did not finish")
        # A fresh Actor can spend one or two steps awaiting its first pose.
        # Check the completed population together at the final GAME sample.
        require(last["actors"] == last["live"] == count, "incomplete live spawn population")
        require(last["wire"] == count and (last["poses"] >= count if count else not last["poses"]),
                "incomplete final spawn publication, allow one or two ticks after the last birth")
    if count:
        require(last["poses"] and any(r["wire"] for r in rows), "no live pose / publication witness")
        if case in ("standing", "waiting"):
            require(not last["moved"], "stationary group moved")
        if case in ("move", "opposing", "follow", "cover"):
            require(last["moved"], "no movement")
        if case in ("detect", "combat", "cover") and count >= 2:
            require(w["contact"] and last["acquired"], "contact was not established")
        if case == "damage":
            require(w["hit"] and any(r["live"] == count and r["hurt"] >= count and not r["died"]
                                     for r in rows), "nonlethal damage not observed")
            require(last["hurt"] >= 2*count and last["died"] == count, "damage/death not observed")
        if case == "animation":
            require(w["animation"] and w["playing"] and w["done"], "incomplete scripted animation")
    lo, hi = epoch + warmup, epoch + length
    times, totals = [], []
    for line in text.splitlines():
        if not line.startswith("[GSC_TICK] map=actor_benchmark active=1 "):
            continue
        tick = dict(re.findall(r"(\w+)=(\S+)", line))
        t = int(tick["time"])
        if lo < t < hi:
            require(tick["step"] == "50", "unexpected tick period")
            times.append(t)
            totals.append(float(tick["total_us"]))
    require(times == list(range(lo + 50, hi, 50)), "incomplete tick series")
    # publish_us is part of total_us. 'all' from com_speeds omits early frame waits.
    audio = sound_backend.evidence(text.splitlines())
    return dict(samples=rows, witnesses=w, actions=actions[0], leader=leader,
                runtime=environment(text, audio), audio_evidence=audio,
                engine_tick_ms=stats(totals, .001), window=[lo+50, hi])


def vm_config(mode, pcm=False):
    # Software GL + profile + stationary + clock offset can use all 32 lines.
    require(mode in ("results", "stack") or (pcm and mode is None), "invalid executor")
    lines = ["set g_skill 1"]
    if mode:
        lines.append(f"set g_cod1GscStackVm {int(mode == 'stack')}")
    if pcm:
        lines.append("set ab_exit 1")
    return ("\n".join(lines)+"\n").encode("ascii")


def verify_vm_config(folder, mode, launch, pcm=False):
    cfg = folder/"main/ab_vm.cfg"
    require(cfg.read_bytes() == vm_config(mode, pcm) and digest(cfg) == launch["vm_config"],
            "benchmark executor config changed")


def verify_executor(text, mode):
    require(mode in ("results", "stack"), "invalid executor")
    found = [line for line in text.splitlines() if line.startswith("[ActorBench] executor")]
    require(found == [f"[ActorBench] executor={mode} skill=1"],
            "missing, duplicate or wrong prepared GSC executor")
    return mode


def command(args, folder, case, count):
    width, height = args.resolution
    # execute() pins the working directory to the verified port. A relative
    # base keeps room for the profiling and playback options on Windows.
    cfg = dict(fs_basepath=".", fs_homepath=folder, fs_cdpath=args.game, logfile=1,
               com_introplayed=1, com_recommendedSet=1, r_fullscreen=0, r_mode=-1,
               r_customwidth=width, r_customheight=height, r_ignorehwgamma=1,
               r_picmip=1, r_cod1NativeXModel=3, sv_fps=20, com_maxfps=args.cap,
               sv_gscTickProfile=2 if getattr(args, "thread_clock", False) else 1, g_skill=1, ab_batch=1,
               ab_case=case, ab_count=count, ab_seed=args.seed, ab_exit=1,
               ab_duration=args.warmup + args.duration)
    offset = getattr(args, "clock_offset", 0)
    mode = getattr(args, "commands", "legacy")
    if offset:
        cfg.update(ab_clockOffset=offset)
    if case == "follow":
        cfg.update(g_syncronousClients=1)  # Spelling in the engine's cvar table.
        if mode == "stationary":
            cfg.update(ab_fixed=2)
    elif mode in ("fixed", "stationary"):
        cfg.update(g_syncronousClients=1, ab_fixed=1)
    if args.software:
        cfg.update(r_allowSoftwareGL=1, r_glDriver=args.port/"opengl32.dll")
    if args.profile:
        cfg.update(ab_profile=args.profile, ab_from=BEGIN + offset + args.warmup)
    else:
        cfg.update(com_speeds=4)
    pcm = getattr(args, "pcm", False)
    cmd = [str(args.port/MODULES[0])]
    for k, v in cfg.items():
        # Com_StartupVariable needs the +set before S_Init. Leave ab_exit,
        # needed only at map start, in the same script as skill and VM.
        if k == "g_skill" and pcm:
            cmd.extend(["+set", "s_e0331Pcm", "1"])
            continue
        if (k == "ab_exit" and pcm) or (k == "g_skill" and getattr(args, "vm", None)):
            cmd.extend(["+exec", "ab_vm.cfg"])
            continue
        require(not re.search(r'[;"\r\n+]', str(v)), "reserved character in path")
        cmd.extend(["+set", k, str(v)])
    cmd.extend(["+spmap", "actor_benchmark"])
    encoding = "mbcs" if os.name == "nt" else "utf8"
    # Com_ParseCommandLine reserves the initial line and a final +spmap.
    require(len(cfg) + 2 <= 32 and len(subprocess.list2cmdline(cmd[1:]).encode(encoding)) < 1024,
            "console limits exceeded, use shorter paths")
    return cmd


def execute(args, folder, cmd):
    env = os.environ.copy()
    if args.software:
        env["GALLIUM_DRIVER"] = "llvmpipe"
    startup = None
    if os.name == "nt" and not args.visible:
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = subprocess.SW_HIDE
    start = time.monotonic()
    console = folder/"main/console.log"
    why = None
    progress = Progress()
    with (folder/"stdout.txt").open("xb") as f:
        proc = subprocess.Popen(cmd, cwd=args.port, env=env, stdin=subprocess.DEVNULL,
                                stdout=f, stderr=subprocess.STDOUT, startupinfo=startup)
        try:
            while proc.poll() is None:
                try:
                    proc.wait(1)
                except subprocess.TimeoutExpired:
                    elapsed = time.monotonic() - start
                    if elapsed > args.timeout:
                        why = "timeout"
                        break
                    tail = progress.read(console, elapsed)
                    why = engine_failure(tail)
                    if why:
                        break
                    why = poll_error(progress, args)
                    if why:
                        break
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            elapsed = time.monotonic() - start
            # Include final flushed rows on success and failures between polls.
            # An unreadable final file must not replace the original exit reason.
            try:
                final = progress.read(console, elapsed)
                if why is None:
                    why = engine_failure(final)
                if why is None and proc.returncode == 0:
                    why = poll_error(progress, args)
            except OSError:
                pass
            store(folder/"process.json", dict(pid=proc.pid, exit_code=proc.returncode, aborted=why,
                                              seconds=round(elapsed, 3), progress=progress.snapshot(elapsed)))
    require(why is None and proc.returncode == 0, why or f"exit {proc.returncode}")
    text = console.read_bytes()
    failure = engine_failure(text)
    require(failure is None, failure)
    return text.decode("latin1")


def trial(args, folder, case, count, repeat):
    folder.mkdir()
    cmd = command(args, folder, case, count)
    install(folder/"main")
    pair = {p.name: digest(p) for p in (folder/"main/maps").iterdir()}
    if getattr(args, "retry", None):
        require(pair == args.retry["maps"], "original benchmark content changed")
    # A Lite installation may have its own arena. Avoid mixing revisions.
    for name, h in pair.items():
        p = args.port/"main/maps"/name
        require(not p.exists() or digest(p) == h, "installed benchmark differs from generator")
    launch = dict(command=cmd, maps=pair)
    mode = getattr(args, "vm", None)
    pcm = getattr(args, "pcm", False)
    if mode or pcm:
        cfg = folder/"main/ab_vm.cfg"
        with cfg.open("xb") as f:
            f.write(vm_config(mode, pcm))
        launch["vm_config"] = digest(cfg)
    store(folder/"launch.json", launch)
    text = execute(args, folder, cmd)
    require([line for line in text.splitlines() if line.startswith("[ActorBench] pregame ")] ==
            ["[ActorBench] pregame start=1 pause=0 catcher=0"], "missing or failed benchmark Start")
    rec = inspect(text, case, count, args.seed, args.duration + args.warmup, args.warmup,
                  getattr(args, "commands", "legacy") == "fixed",
                  getattr(args, "commands", "legacy") == "stationary", getattr(args, "clock_offset", 0))
    rec.update(case=case, count=count, repeat=repeat, maps=pair)
    if mode or pcm:
        verify_vm_config(folder, mode, launch, pcm)
    if pcm:
        require(rec["audio_evidence"]["state"] in ("PCM_READY", "PCM_MIXING"),
                "missing or ambiguous PCM startup")
    if mode:
        rec["executor"] = verify_executor(text, mode)
    if not args.profile:
        frames = frame_times(text, *rec["window"])
        require(frames, "missing measured frames, check com_speeds 4 support")
        rec["frame_ms"] = frames
    if getattr(args, "thread_clock", False):
        measured = extract(text.encode("latin1"), "actor_benchmark", "other",
                           start=rec["window"][0], stop=rec["window"][1])["observed"]
        for key in ("thread_ticks", "thread_frames"):
            require(key in measured, "missing " + key + ", check sv_gscTickProfile 2 support")
            rec[key] = measured[key]
    if args.profile:
        p = Profile(folder/"main/actor_profile.bin")
        require(p.mode == args.profile, "unexpected profile mode")
        result = p.report()
        rec["instrumentation"] = {k: result[k] for k in ("mode", "hot", "memory")}
        require(result["ticks"] and result["frames"], "empty profile")
        require(result["ticks"]["first"] >= rec["window"][0] and
                result["ticks"]["last"] < rec["window"][1], "profile outside measurement window")
        store(folder/"report.json", result)
        for key in ("ticks", "frames"):
            row = result[key]
            rec[key] = {k: row[k] for k in ("first", "last", "wall_ms", "thread_cpu_ms", "groups",
                                              "over_2_ms", "over_60hz", "over_90hz")}
            rec[key]["top"] = [{"name": f["name"], "calls": f["calls"], "self_ms": f["self_ms"]}
                               for f in row["functions"][:10]]
    rec["batches"] = batches(text, *rec["window"])
    return rec


def run(args):
    port, game = args.port, args.game
    require(game != port and not port.is_relative_to(game), "use a separate port directory")
    require(not args.out.is_relative_to(game) and not args.out.is_relative_to(port), "use separate output")
    require(not args.software or (port/"opengl32.dll").is_file(), "missing software GL in --port")
    files = identify(port)
    original = assets(game, args.hash_pk3)
    records = {}
    bench = dict(schema="actor-matrix-v1", files=files, platform=platform.platform(), cpu=platform.processor(),
                 settings={k: getattr(args,k) for k in ("duration", "warmup", "seed", "resolution", "cap",
                                                       "profile", "software")},
                 source=args.source, archives=original, trials=records)
    if getattr(args, "pcm", False):
        bench["settings"]["pcm"] = True
    if getattr(args, "vm", None):
        bench["settings"]["vm"] = args.vm
    if args.commands != "legacy":
        bench["settings"]["commands"] = args.commands
    if getattr(args, "thread_clock", False):
        bench["settings"]["thread_clock"] = True
    if args.clock_offset:
        bench["settings"]["clock_offset"] = args.clock_offset
    if args.retry:
        old = args.retry["matrix"]
        require(all(bench[k] == old[k] for k in ("files", "archives", "platform", "cpu")),
                "retry requires the original build, archives and host")
        bench["retry"] = args.retry["link"]
    args.out.mkdir(parents=True)
    ledger = args.out/"matrix.json"
    store(ledger, bench)
    try:
        for i in ([args.retry["repeat"]] if args.retry else range(args.repeat)):
            for case in dict.fromkeys(args.case):
                for count in dict.fromkeys([0] if case == "empty" else args.count):
                    key = f"{case}-{count:02d}-{i:02d}"
                    if args.retry:
                        key = args.retry["link"]["attempt"]
                    folder = args.out/key
                    print(key, flush=True)
                    try:
                        rec = trial(args, folder, case, count, i)
                        rec["status"] = "MEASURED"
                    except (ValueError, KeyError, OSError) as exc:
                        rec = dict(case=case, count=count, repeat=i, status="INVALID", reason=str(exc))
                    records[key] = rec
                    store(ledger, bench)
                    print(key, rec["status"], rec.get("reason", rec.get("engine_tick_ms")), flush=True)
                    if rec["status"] != "MEASURED" and args.fail_fast:
                        return 1
    finally:
        bench["unchanged"] = files == identify(port) and original == assets(game, args.hash_pk3)
        store(ledger, bench)
        require(bench["unchanged"], "installation changed during benchmark")
    return int(any(v["status"] != "MEASURED" for v in records.values()))


def options(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("port", "game", "out"):
        p.add_argument("--"+arg, required=True, type=lambda s: Path(s).resolve())
    p.add_argument("--source", required=True, help="exact source revision / build ID")
    p.add_argument("--case", nargs="+", choices=CASES, default=CASES)
    p.add_argument("--count", type=int, nargs="+", default=COUNTS)
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--seed", type=int, default=2003)
    p.add_argument("--duration", type=int,
                   help="measurement ms (default 11000 with cover, otherwise 6000)")
    p.add_argument("--warmup", type=int, default=1000, help="discard this many simulation ms")
    p.add_argument("--resolution", type=resolution, default=(960, 540))
    p.add_argument("--cap", type=int, default=60)
    p.add_argument("--profile", type=int, choices=range(4), default=0)
    p.add_argument("--vm", choices=("results", "stack"),
                   help="force a GSC executor and require GAME to confirm its selection")
    p.add_argument("--pcm", action="store_true",
                   help="use and verify the E0331 software PCM output without a playback device")
    p.add_argument("--thread-clock", action="store_true",
                   help="sample foreground thread CPU time and cycles once per segment and frame")
    p.add_argument("--commands", choices=("fixed", "legacy", "stationary"), default="fixed",
                   help="fixed input per tick, stationary leader even in follow, or legacy client input")
    p.add_argument("--clock-offset", type=int, default=0,
                   help="add this many ms to the initial fresh benchmark clock (0..3600000, step 50)")
    p.add_argument("--timeout", type=int, default=480)
    for k in ("software", "visible", "hash-pk3", "fail-fast"):
        p.add_argument("--"+k, action="store_true")
    p.add_argument("--retry-start", nargs=2, metavar=("MATRIX", "KEY"),
                   help="retry one rejected begin in a separate output with the original settings")
    args = p.parse_args(argv)
    args.retry = None
    if args.retry_start:
        allowed = {"--port", "--game", "--out", "--source", "--timeout", "--visible", "--retry-start"}
        if any(s.startswith("--") and s.split("=")[0] not in allowed
               for s in (sys.argv[1:] if argv is None else argv)):
            p.error("--retry-start inherits the original scenario and measurement settings")
        try:
            args.retry = retry_start(args)
        except (ValueError, KeyError, TypeError, OSError, argparse.ArgumentTypeError) as exc:
            p.error(f"cannot retry this start. {exc}")
    # One common interval for every entry, including zero-NPC controls.
    # The second hold follows movement and the first crouch at ~10 s.
    if args.duration is None:
        args.duration = 11000 if "cover" in args.case else 6000
    if not (0 < args.repeat <= 100 and 0 < args.seed < 2**31 and 1 <= args.cap <= 1000 and args.timeout > 0):
        p.error("invalid repeat count, seed, cap or timeout")
    if args.thread_clock and args.profile:
        p.error("--thread-clock requires --profile 0, use separate runs for instrumented timings")
    if not clock_valid(args.clock_offset):
        p.error("clock offset must be in 0..3600000 ms, aligned to 50 ms")
    if min(args.count) < 0 or max(args.count) > MAX_ACTORS:
        p.error(f"count must be in 0..{MAX_ACTORS}")
    if (args.warmup < 0 or args.duration < 500 or args.duration+args.warmup > 600000
            or args.warmup % 50 or args.duration % 50):
        p.error("intervals must align to 50 ms and total 500..600000 ms")
    return args


if __name__ == "__main__":
    sys.exit(run(options()))

#!/usr/bin/env python3
"""Attribute a witnessed group death to a sealed Actor profile and its console.

Use the main directory of a single run. For example, run
python death_audit.py MAIN --console-only --count 16 --out quiet.json
or, for a traced run,
python death_audit.py MAIN --tick 4100 --logical-tick 3050 --count 4 --strict --out damage.json
or, for a legacy recording without DropWeapon acknowledgements,
python death_audit.py MAIN --map pathfinder --tick 234000 --logical-tick 232850 --count 4 --out pf.json

An Actor row records exclusive scope times charged to one slot. Only a
strictly larger maximum than every other scope proves a run_task_results
or run_task_stack sample. The resulting lower bound covers slots that started death MAIN on
this tick. It cannot identify an instruction or assign all their time to
DropWeapon. Call edges cover the whole recording, never just this tick.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import bench
from campaign_log import TICK, completed_steps, read_log
from report import Profile, require


DEATH = re.compile(r"\[464 owned MAIN\] tick=(\d+) owner=(\d+) source=animscripts/death "
                   r"task=(\d+) selection=(\d+) receipt=(\d+) status=(\d+)")
ACK = ("drop_vm_ack", "drop_session_ack", "drop_game_item", "drop_game_none")
CHAIN = ("actor_drop_invoke", "session_map_drop_invoke", "GscMapDropInvoke",
         "DropActorInvoke", "G_Cod1DroppedItemSpawn", "DropActorFinalize")
FOCUS = {"SV_Tick", "SV_EarlyWork", "run_task_results", "results_eval_continuation",
         "refresh_state_context", "results_guard_read", "r243_spawn_initial",
         "entity_certificate_current", "actor_animation_current",
         "r243_actor_script_phase6_owned_hook", "ActorFaceTagCurrent", "C1ASC14_MapVisit",
         "GscNativeProgramCurrent", "ActorMapDeathStep"}


def relevant(label):
    key = label.lower()
    return (label in FOCUS or "drop" in key or "weaponregistration" in key or
            key.startswith(("car_", "registry_", "stack_", "queue_", "retire_", "result_")) or
            key in ("run_task_stack", "endon_collect_retired", "r237_drain_bucket_core54",
                    "task_results_clear", "gscsoundresolve", "gscsoundread", "gscsoundlist",
                    "gscsoundexists", "vfsdirtry", "unzreopen", "fs_fopenfileread"))


def tick_owners(text, when, where, number, logical_tick=None):
    require(0 < number <= 2048 and when >= 0 and re.fullmatch(r"[a-zA-Z0-9_]+", where),
            "invalid map, time or owner count")
    records, pending, entry = [], [], None
    for line_no, line in enumerate(text.split("\n")[:-1], 1):
        if line.startswith(("[GSC_TICK_INVALID]", "[GSC_FRAME_INVALID]")):
            raise ValueError("invalid console clock")
        if line.startswith(("----- Server Shutdown", "[GSC_TICK_ABORT]")):
            pending = []
        if line.startswith("[464 owned MAIN] ") and " source=animscripts/death " in line:
            match = DEATH.fullmatch(line)
            require(match, "malformed death dispatch")
            row = dict(zip(("tick", "owner", "task", "selection", "receipt", "status"),
                           map(int, match.groups())))
            pending.append(dict(row, line=line_no))
        if not line.startswith("[GSC_TICK]"):
            continue
        tick = TICK.fullmatch(line)
        require(tick, "malformed console tick")
        if int(tick[3]) == when:
            require(entry is None, "duplicate host tick")
            step, n, due, split = map(int, tick.group(4, 5, 6, 7))
            total, publish = map(float, tick.group(8, 9))
            segments = int(tick[12])
            require(tick[1] == where and tick[2] == "1" and step == 50 and 1 <= n <= due and
                    segments >= 1 and split == int(segments > 1) and total > 0 and publish <= total + .001,
                    "unexpected tick source")
            records = pending
            entry = dict(line=line_no, total_us=total, publish_us=publish, n=n, due=due, segments=segments)
        pending = []
    require(entry and len(records) == number, "missing or extra death dispatch")
    for key in ("owner", "task", "receipt"):
        require(len({x[key] for x in records}) == number, "duplicate " + key)
    require(len({x["tick"] for x in records}) == 1, "different logical ticks")
    require(logical_tick is None or records[0]["tick"] == logical_tick, "unexpected logical tick")
    require(all(x["status"] == 3 and x["task"] and x["selection"] and x["receipt"] and
                x["owner"] < 2048 for x in records), "unconfirmed death task")
    return records, entry


def damage_evidence(text, count, origin, warmup, clock_offset):
    init = re.findall(r"^\[ActorBench\] init seed=(\d+) duration=(\d+)$", text, re.M)
    require(len(init) == 1 and bench.clock_valid(clock_offset) and origin == bench.BEGIN + clock_offset,
            "unexpected damage clock")
    seed, length = map(int, init[0])
    require(0 <= warmup < length and not warmup % 50, "invalid warmup")
    require([s for s in text.splitlines() if s.startswith("[ActorBench] pregame ")] ==
            ["[ActorBench] pregame start=1 pause=0 catcher=0"], "missing benchmark Start")
    result = bench.inspect(text, "damage", count, seed, length, warmup, fixed=True, clock_offset=clock_offset)
    leader = result["leader"]
    require(not leader["moved"] and not leader["turns"], "leader moved")
    return dict(seed=seed, length=length, clock_offset=clock_offset, window=result["window"],
                leader=leader, final=result["samples"][-1])


def console_event(main, when=4100, count=4, logical_tick=None, warmup=1000, clock_offset=0):
    """Match one witnessed death wave to the frame that completed its tick.

    Without a profile the log proves dispatch but carries no DropWeapon
    acknowledgements. A split tick may extend across several frames. Never
    charge it entirely to its last frame or treat a missing clock as zero.
    """
    folder = Path(main)
    require(not (folder/"actor_profile.bin").exists(), "use the profile audit for a traced run")
    log = (folder/"console.log").read_bytes()
    require(not bench.ERROR.search(log), "engine or script failure in console")
    text = log.decode("latin1").replace("\r\n", "\n")
    owners, evidence = tick_owners(text, when, "actor_benchmark", count, logical_tick)
    logical = owners[0]["tick"]
    damage = damage_evidence(text, count, when - logical, warmup, clock_offset)
    lo, hi = damage["window"]
    records, errors = read_log(log, "actor_benchmark")
    require(not errors and len(records) == 1 and lo <= when < hi, "missing or ambiguous clock window")
    record = records[0]
    steps = record["ticks"]
    require([t[0] for t in steps if lo <= t[0] < hi] == list(range(lo, hi, 50)) and
            all(t[2] == 50 for t in steps if lo <= t[0] < hi), "incomplete benchmark tick sequence")
    pos = next(i for i, t in enumerate(steps) if t[0] == when)
    require(steps[pos][1] == evidence["total_us"], "event tick mismatch")
    frame_index = next((i for i, end in enumerate(record["tick_ends"]) if end > pos), None)
    require(frame_index is not None, "no closing frame for event tick")
    stamp, wall, number = record["frames"][frame_index]
    require(lo <= stamp < hi, "event frame outside measured interval")
    work = completed_steps(record, lo, hi, limit=len(record["frames"]))
    matches = [f for f in work["worst"] if f["frame"] == number]
    require(len(matches) == 1, "ambiguous frame identity")
    frame = matches[0]
    if "unmatched" not in frame:
        require(sum(t["time_ms"] == when for t in frame["ticks"]) == 1,
                "event not contained in matched frame")

    def clock(value):
        if value is None:
            return None
        return dict(cpu_100ns=value[0] if value[0] >= 0 else None,
                    cycles=value[1] if value[1] >= 0 else None)

    return dict(schema="actor-death-console-v1", map="actor_benchmark", damage=damage,
                console_sha256=hashlib.sha256(log).hexdigest(),
                frame=number, frame_ms=wall*.001, frame_work=frame, host_tick=when,
                logical_tick=logical, server=evidence, tick_ms=steps[pos][1]*.001, owners=owners,
                tick_thread=clock(record["thread_ticks"][pos]),
                frame_thread=clock(record["thread_frames"][frame_index]),
                ack_status="not_instrumented")


def select(profile, when):
    # Profile performs the normal footer, frame, exclusive-time and edge checks.
    # Check histogram counts too without summarizing every interval a second time.
    sites = profile.sites
    require(all(type(profile.info.get(key)) is bool for key in ("hot", "memory")), "invalid profile flags")
    require(all(re.fullmatch(r"[A-Za-z0-9_]+", name) and kind in ("scope", "query", "work")
                for _, name, kind in sites) and len({s[1] for s in sites}) == len(sites),
            "ambiguous or invalid site table")
    calls = Counter()
    for block in profile.frames:
        for i, row in block.rows.items():
            if i < len(sites) and sites[i][2] == "scope":
                calls[i] += row[1]
    require(calls == Counter({i: sum(h.values()) for i, h in profile.hist.items()}),
            "sealed function histogram count differs from trace")
    steps = [t for t in profile.steps if t.time == when]
    require(len(steps) == 1 and when not in profile.tail, "missing or duplicate mature tick")
    step = steps[0]
    frame = next(f for f in profile.frames if f.frame == step.frame)
    pieces = [[2 if closed else 3, k, qpc] for k, entries in profile.slices.items()
              for host, closed, qpc in entries if host == when]
    require(len(pieces) == step.pieces and sum(row[2] for row in pieces) == step.ticks and
            pieces[-1][:2] == [2, frame.frame], "incomplete mature tick")
    require(sum(s[2] for s in profile.slices[frame.frame]) <= frame.ticks, "slices exceed frame")
    for i, row in step.rows.items():
        require(row[1] and row[3] <= row[2] <= row[4] and row[3] <= row[5] <= row[4],
                "inconsistent scope maximum")
        require(row[4] <= row[1] * row[2] and row[5] <= row[1] * row[3], "scope exceeds sample maxima")
        if i < len(sites) and sites[i][2] != "scope":
            require(not row[4], "counter includes time")
        if i >= len(sites):
            require(row[5] == row[4] and row[3] == row[2], "actor includes nested time")
    require(sum(x[5] for i, x in step.rows.items() if i >= len(sites)) <= step.ticks,
            "actor charges exceed tick")
    return step, frame, pieces


def acknowledge(kinds, metrics, functions, count, strict):
    if not any(k in kinds for k in ACK):
        require(not strict, "missing drop ack probes")
        return "not_instrumented"
    require(all(kinds.get(k) == "work" for k in ACK), "incomplete drop ack probes")
    values = []
    for key in ACK:
        row = metrics.get(key)
        if row:
            require(row["calls"] == row["units"] and not row["repeated"], "invalid ack work count")
        values.append(row["units"] if row else 0)
    vm, session, item, none = values
    require(vm == session == item + none, "ack chain does not balance")
    if strict:
        require(vm == item == count and none == 0, "missing retained weapons")
        for key in CHAIN:
            require(functions.get(key, {}).get("calls") == count, "unexpected dispatch count " + key)
    require(vm or not any(k in functions for k in CHAIN[:3]), "unacknowledged drop invocation")
    return "balanced" if vm else "no_dispatch"


def audit(main, where="actor_benchmark", when=4100, count=4, strict=False, logical_tick=None,
          warmup=1000, clock_offset=0):
    root = Path(main)
    trace = root / "actor_profile.bin"
    log = (root / "console.log").read_bytes()
    require(not bench.ERROR.search(log), "engine or script failure in console")
    text = log.decode("latin1").replace("\r\n", "\n")
    owners, evidence = tick_owners(text, when, where, count, logical_tick)
    logical = owners[0]["tick"]
    require(0 <= logical <= when, "invalid relation between logical and host clocks")
    before = trace.stat()
    profile = Profile(trace)
    trace_hash = bench.digest(trace)
    after = trace.stat()
    require((before.st_mtime_ns, before.st_size) == (after.st_mtime_ns, after.st_size), "trace changed")
    step, frame, pieces = select(profile, when)
    sites, hz = profile.sites, profile.hz
    unit = 1000 / hz

    def ms(ticks):
        return round(ticks * unit, 6)

    require(step.ticks * unit * 1000 <= evidence["total_us"] + .001,
            "profile work exceeds enclosing server tick")
    kinds = {name: kind for _, name, kind in sites}
    functions, metrics, active = {}, {}, {}
    for i, row in step.rows.items():
        if i >= len(sites):
            continue
        _, name, kind = sites[i]
        if kind == "scope":
            active[name] = row
            if relevant(name):
                functions[name] = dict(calls=row[1], total_ms=ms(row[4]), self_ms=ms(row[5]),
                                       max_self_ms=ms(row[3]), copied=row[10], cleared=row[11],
                                       compared=row[12], allocated=row[13])
        elif relevant(name) or name.startswith(("refresh_", "guard_", "program_", "entity_cert", "gs_stmt")) or \
                name in ("gs_local_next", "face_native_steps", "session_dev_values"):
            metrics[name] = dict(calls=row[1], units=row[14], repeated=row[15])

    for name, kind in kinds.items():
        if relevant(name) and kind != "scope" and name not in metrics:
            metrics[name] = dict(calls=0, units=0, repeated=0)
    status = acknowledge(kinds, metrics, functions, count, strict)
    damage = None
    if strict and where == "actor_benchmark":
        damage = damage_evidence(text, count, when - logical, warmup, clock_offset)
        lo, hi = damage["window"]
        require(all(lo <= s.time < hi for s in profile.steps), "profile outside measurement window")

    executors = {"run_task_results", "run_task_stack"}.intersection(active)
    require(len(executors) == 1 and "SV_Tick" in active, "missing or mixed VM or server scope")
    executor = executors.pop()
    run = active[executor]
    alt, label = max((x[3], k) for k, x in active.items() if k != executor)
    bound = 0
    for owner in owners:
        row = step.rows.get(len(sites) + owner["owner"])
        require(row, "missing owner slot")
        require(row[3] <= max(alt, run[3]), "owner exceeds all measured scopes")
        proven = row[3] > alt
        if proven:
            bound += row[3]
        owner.update(calls=row[1], all_self_ms=ms(row[5]), max_self_ms=ms(row[3]),
                     proven_site=executor if proven else None)
    require(bound <= run[5] and sum(bool(x["proven_site"]) for x in owners) <= run[1],
            "attributed excess")

    parents = {}
    if profile.info.get("sealed_edges"):
        for (src, dst), (calls, dur) in profile.edges.items():
            name = sites[dst][1]
            if relevant(name):
                parents.setdefault(name, {})[sites[src][1]] = dict(calls=calls, inclusive_ms=ms(dur))
    parts = [dict(time=host, kind=2 if closed else 3, ticks=qpc, ticks_ms=ms(qpc))
             for host, closed, qpc in profile.slices[frame.frame]]
    return dict(schema="actor-death-audit-v1", map=where, strict=strict, damage=damage, executor_scope=executor,
                trace_sha256=trace_hash, console_sha256=hashlib.sha256(log).hexdigest(),
                hot=profile.info["hot"], memory=profile.info["memory"], mode=profile.mode, hz=hz,
                frame=frame.frame, frame_ms=ms(frame.ticks), frame_parts=parts, host_tick=when,
                logical_tick=logical, tick_log_line=evidence["line"], server=evidence,
                tick_slices=pieces, tick_ms=ms(step.ticks), owners=owners, functions=functions, metrics=metrics,
                run_death_lower_ms=ms(bound), run_death_lower_pct=round(100 * bound / run[5], 4) if run[5] else 0,
                next_maxself=dict(site=label, ms=ms(alt)), ack_status=status,
                entire_recording_parents=parents)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("main", type=Path, help="directory with actor_profile.bin and console.log")
    parser.add_argument("--map", default="actor_benchmark")
    parser.add_argument("--tick", type=int, default=4100, help="completed server time in ms")
    parser.add_argument("--logical-tick", type=int, help="expected VM time in ms, read from MAIN by default")
    parser.add_argument("--count", type=int, default=4, help="number of distinct death MAIN owners")
    parser.add_argument("--strict", action="store_true",
                        help="require one retained item and acknowledgement per death, "
                             "validate fixed damage case on the benchmark")
    parser.add_argument("--warmup", type=int, default=1000, help="strict benchmark warmup in ms")
    parser.add_argument("--clock-offset", type=int, default=0, help="strict benchmark server offset in ms")
    parser.add_argument("--console-only", action="store_true",
                        help="inspect untraced benchmark damage with tick and closing frame clocks")
    parser.add_argument("--out", type=Path, required=True, help="new JSON report")
    args = parser.parse_args()
    if args.console_only:
        if args.map != "actor_benchmark" or args.strict:
            parser.error("--console-only requires an untraced benchmark without --strict")
        facts = console_event(args.main, args.tick, args.count, args.logical_tick, args.warmup, args.clock_offset)
    else:
        facts = audit(args.main, args.map, args.tick, args.count, args.strict,
                      args.logical_tick, args.warmup, args.clock_offset)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(facts, f, indent=2, allow_nan=False)
        f.write("\n")
    print("frame", facts["frame"], "ms", facts["frame_ms"], "tick ms", facts["tick_ms"],
          "ack", facts["ack_status"])
    if not args.console_only:
        print("actor", facts["executor_scope"], "lower bound ms", facts["run_death_lower_ms"])


if __name__ == "__main__":
    main()

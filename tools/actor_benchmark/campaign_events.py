#!/usr/bin/env python3
"""Compare the ordered, observable events from two local campaign profiles.

A match describes only these logged events. The binary recordings, profile,
game files and actual console output remain in the local working directories.
"""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re

import campaign_input
import sound_backend
from bench import engine_failure
from campaign_log import TICK, DEPLOY
from report import require


# UI route-driver output is absent on replay. Durations do not belong to
# simulation state. Preserve the order of the selected events across groups.
PREFIXES = (
    "GSC R77", "GSC R97", "GSC R203", "Campaign", "Actor catalog",
    "map face", "377 locomotion resource", "E0595 SCENE", "vehicle path",
    "Foley private", "464 owned MAIN", "395 MAIN cleanup", "sound completion",
    "map MAIN cleanup", "378 client arrived", "voice start",
    "Training standing node", "voice/body",
)
PREFIX = tuple("[" + key + "]" for key in PREFIXES)
MODE = re.compile(r"\[AB route\] (game|client) mode=([12]) map=(\S+) seed=(\d+) step=25")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check_tape(mode, directory, recording):
    if mode == 2:
        tape = (Path(directory) / "ab-input.bin").read_bytes()
        require(digest(tape) == recording["streams"]["client"]["sha256"], "replay input mismatch")


def step(text, name, line):
    tick = TICK.fullmatch(text)
    require(tick and tick[1] == name and tick[4] == "50", f"invalid tick at line {line}")
    n, due, split, segments = map(int, tick.group(5, 6, 7, 12))
    total, publish = map(float, tick.group(8, 9))
    require(0 < n <= due and split in (0, 1) and segments > 0 and bool(split) == (segments > 1)
            and total > 0 and publish <= total+.001, f"invalid tick counters at line {line}")
    # Discard durations and optional thread clocks. Preserve v1 state bytes.
    row = text.split(" total_us=", 1)[0] + f" idle_n={tick[11]} segments={tick[12]} partial_calls={tick[14]}"
    return int(tick[3]), int(tick[2]), row


def observe(raw, directory, recording, until, *, channels=False, require_god=False):
    require(raw.endswith(b"\n"), "truncated console")
    error = engine_failure(raw)
    require(error is None, f"campaign stopped at {error}")
    require(until > 0 and until % 50 == 0, "expected a positive 50 ms server boundary")
    name, seed = recording["map"], recording["seed"]
    rows = raw.decode("latin1").splitlines()
    require([s for s in rows if s.startswith("[ActorReplay]")] == [f"[ActorReplay] seed={seed}"],
            "one matching seed marker required")
    require(sum(s.startswith("[GSC R77] started at game time ") for s in rows) == 1,
            "one successful campaign start required")
    markers, events = {}, []
    god = [s for s in rows if s in ("godmode ON", "godmode OFF")]
    if require_god:
        require(god == ["godmode ON"], "requires one confirmed god activation")
    swaps = []
    pending = active = shutdown = 0
    first = previous = None
    for line, text in enumerate(rows, 1):
        if text.startswith("[AB route]"):
            match = MODE.fullmatch(text)
            require(match and match[3] == name and int(match[4]) == seed, f"route mismatch at line {line}")
            require(match[1] not in markers, f"repeated {match[1]} marker")
            markers[match[1]] = int(match[2])
        elif text == "----- Server Shutdown -----":
            require(previous == until and not shutdown, "unexpected server shutdown")
            shutdown = line
        elif text.startswith("[GSC_TICK]"):
            require(not shutdown, "tick after shutdown")
            now, running, normalized = step(text, name, line)
            if pending:
                swaps.extend([now] * pending)
                pending = 0
            if first is None:
                first = now
            else:
                require(now == previous + 50, f"gap or repeated tick at line {line}")
            previous = now
            active += running
            events.append(("GSC_TICK", normalized, line))
        elif text.startswith(PREFIX):
            require(not shutdown, "event after shutdown")
            events.append((text[1:text.index("]")], text, line))
        elif "SWAP PARACHUTES" in text:
            require(not shutdown, "event after shutdown")
            if DEPLOY.fullmatch(text):
                pending += 1
            events.append(("SWAP PARACHUTES", text, line))

    require(set(markers) == {"game", "client"} and markers["game"] == markers["client"],
            "one matching GAME and client route marker required")
    require(active and shutdown and previous == until, "missing active ticks or incomplete run")
    require(recording["streams"]["server"]["last"] == until, "server stream ends outside the window")
    check_tape(markers["game"], directory, recording)
    metadata = dict(mode=markers["game"], console_sha256=digest(raw), first=first, last=previous,
                    active_ticks=active, stack=any(s.startswith("[GSC] experimental stack VM selected")
                                                   for s in rows))
    if channels:
        require(not pending, "deployment without a closing tick")
        require(recording["streams"]["client"]["last"] == until, "client stream ends outside the window")
        metadata["audio"] = sound_backend.evidence(rows)
        metadata.update(swap_next_tick_ms=swaps, god_on=god.count("godmode ON"), god_off=god.count("godmode OFF"))
    return events, metadata


def fingerprint(events):
    stream = hashlib.sha256()
    for _, row, _ in events:
        stream.update((row + "\n").encode("latin1"))
    return dict(count=len(events), sha256=stream.hexdigest())


def outcome(left, right):
    result = dict(before=fingerprint(left), after=fingerprint(right))
    if not left and not right:
        result["status"] = "NO_OBSERVATIONS"
        return result
    for i, (a, b) in enumerate(zip_longest(left, right), 1):
        if not a or not b or a[:2] != b[:2]:
            result.update(status="DIVERGED", first_row=i, before_channel=a[0] if a else None,
                          after_channel=b[0] if b else None, before_line=a[2] if a else None,
                          after_line=b[2] if b else None)
            return result
    result["status"] = "MATCHED"
    return result


def group(events):
    rows = {k: [] for k in (*PREFIXES, "SWAP PARACHUTES", "GSC_TICK")}
    for event in events:
        rows[event[0]].append(event)
    rows["ordered"] = events
    return rows


def detailed(left, right, recording, first, second):
    a, b = group(left), group(right)
    channels = {k: outcome(a[k], b[k]) for k in a}
    different = [k for k, v in channels.items() if v["status"] == "DIVERGED"]
    return dict(schema="actor-campaign-channels-v1", recording=recording, before=first, after=second,
                audio_relation=sound_backend.relation(first["audio"], second["audio"]),
                channels=channels, differences=different, status="DIVERGED" if different else "MATCHED_EVENTS")


def compare(before, after, before_log, after_log, until, *, channels=False, require_god=False):
    recording = campaign_input.compare(before, after)
    logs = Path(before_log), Path(after_log)
    if channels:
        require(not Path(before).samefile(after) and not logs[0].samefile(logs[1]), "one run used twice")
    left, first = observe(logs[0].read_bytes(), before, recording, until,
                          channels=channels, require_god=require_god)
    right, second = observe(logs[1].read_bytes(), after, recording, until,
                            channels=channels, require_god=require_god)
    if channels:
        require(campaign_input.compare(before, after) == recording and
                all(digest(log.read_bytes()) == info["console_sha256"]
                    for log, info in zip(logs, (first, second), strict=True)), "recording changed during comparison")
        for directory, run in ((before, first), (after, second)):
            check_tape(run["mode"], directory, recording)
        require((first["god_on"], first["god_off"]) == (second["god_on"], second["god_off"]),
                "different god toggle counts")
        return detailed(left, right, recording, first, second)
    for i, (a, b) in enumerate(zip_longest(left, right), 1):
        if not a or not b or a[:2] != b[:2]:
            def label(event):
                return f"{event[0]} at line {event[2]}" if event else "end of log"
            raise ValueError(f"event {i} mismatch, {label(a)} vs {label(b)}")
    sha = digest("".join(row + "\n" for _, row, _ in left).encode("latin1"))
    return dict(schema="actor-campaign-events-v1", status="MATCHED_EVENTS",
                recording=recording, before=first, after=second, timeline_sha256=sha,
                counts=dict(Counter(key for key, _, _ in left)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--logs", type=Path, nargs=2, required=True, metavar=("BEFORE", "AFTER"))
    parser.add_argument("--until", type=int, required=True, help="expected final server time, in ms")
    parser.add_argument("--flow-ms", type=int, nargs=2, metavar=("START", "STOP"),
                        help="also compare actor_profile.bin next to each log on [START, STOP)")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--channels", action="store_true", help="report all groups even on divergence")
    parser.add_argument("--require-god", action="store_true", help="require exactly one god activation in each run")
    args = parser.parse_args()
    try:
        if args.flow_ms:
            require(args.channels, "--flow-ms requires --channels")
            require(args.flow_ms[1] <= args.until + 50, "flow interval extends beyond the replay")
        result = compare(args.first, args.second, *args.logs, args.until,
                         channels=args.channels, require_god=args.require_god)
        if args.flow_ms:
            import route_flow
            profiles = [log.with_name("actor_profile.bin") for log in args.logs]
            flow = route_flow.compare(*profiles, *args.flow_ms)
            result["flow"] = flow
            if flow["status"] == "DIVERGED":
                result["differences"].append("flow")
                result["status"] = "DIVERGED"
            for log, name in zip(args.logs, ("before", "after"), strict=True):
                require(digest(log.read_bytes()) == result[name]["console_sha256"],
                        "console changed during flow comparison")
        data = json.dumps(result, indent=2, sort_keys=True)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                f.write(data + "\n")
        print(data)
        return int(result["status"] == "DIVERGED")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())

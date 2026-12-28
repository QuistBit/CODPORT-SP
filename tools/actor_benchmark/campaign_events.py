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
from bench import engine_failure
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
TICK = re.compile(
    r"(\[GSC_TICK\] map=(\S+) active=([01]) time=(\d+) step=50 n=\d+ due=\d+ split=\d+)"
    r" total_us=\d+(?:\.\d+)? publish_us=\d+(?:\.\d+)? idle_us=\d+(?:\.\d+)?"
    r" (idle_n=\d+ segments=\d+) max_segment_us=\d+(?:\.\d+)? (partial_calls=\d+)"
)
MODE = re.compile(r"\[AB route\] (game|client) mode=([12]) map=(\S+) seed=(\d+) step=25")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def observe(raw, directory, recording, until):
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
    active = shutdown = 0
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
            tick = TICK.fullmatch(text)
            require(tick and tick[2] == name and not shutdown, f"invalid tick at line {line}")
            now = int(tick[4])
            if first is None:
                first = now
            else:
                require(now == previous + 50, f"gap or repeated tick at line {line}")
            previous = now
            active += int(tick[3])
            events.append(("GSC_TICK", f"{tick[1]} {tick[5]} {tick[6]}", line))
        elif text.startswith(PREFIX):
            require(not shutdown, "event after shutdown")
            events.append((text[1:text.index("]")], text, line))
        elif "SWAP PARACHUTES" in text:
            require(not shutdown, "event after shutdown")
            events.append(("SWAP PARACHUTES", text, line))

    require(set(markers) == {"game", "client"} and markers["game"] == markers["client"],
            "one matching GAME and client route marker required")
    require(active and shutdown and previous == until, "missing active ticks or incomplete run")
    require(recording["streams"]["server"]["last"] == until, "server stream ends outside the window")
    if markers["game"] == 2:
        tape = (Path(directory) / "ab-input.bin").read_bytes()
        require(digest(tape) == recording["streams"]["client"]["sha256"], "replay input mismatch")
    return events, dict(mode=markers["game"], console_sha256=digest(raw), first=first, last=previous,
                        active_ticks=active, stack=any(s.startswith("[GSC] experimental stack VM selected")
                                                     for s in rows))


def compare(before, after, before_log, after_log, until):
    recording = campaign_input.compare(before, after)
    left, first = observe(Path(before_log).read_bytes(), before, recording, until)
    right, second = observe(Path(after_log).read_bytes(), after, recording, until)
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
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        result = compare(args.first, args.second, *args.logs, args.until)
        data = json.dumps(result, indent=2, sort_keys=True)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                f.write(data + "\n")
        print(data)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

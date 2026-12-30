#!/usr/bin/env python3
"""Correlate one damage burst across GAME, CGAME and mixer receipts.

Read a fresh Actor Benchmark console. Every launch is a separate process.
The script notification is a simulation deadline. It does not show that the
hardware played a particular PCM sample or that the stream drained.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from report import require
from sound_backend import evidence


START = re.compile(r"\[voice start\] owner=(\d+) tick=(\d+) seq=(\d+) alias=\S+ channel=(\d+)")
NOTICE = re.compile(r"\[sound completion\] owner=(\d+) tick=(\d+) seq=(\d+) event=(.+) woken=(\d+)")
CANCEL = re.compile(r"(?:\[stream auto\]|\[R227 GAME\]) cancelled owner=(\d+) gen(?:eration)?=(\d+) "
                    r"seq=(\d+) waiting=([01])(?: notify=([01]) tick=(\d+))?")
DETAIL = re.compile(r"\[R227 (ENGINE|CGAME)\] owner=(\d+) gen=(\d+) seq=(\d+) ch=(\d+) reason=([\w-]+)(.*)")
TAG = re.compile(r" (\w+)=(-?\d+)")
FATAL = "[R227] sound completion failed:"


def audit(raw, tick, count):
    require(tick >= 0 and tick % 50 == 0 and 1 <= count <= 32, "invalid burst")
    require(raw.endswith(b"\n"), "truncated last line")
    lines = raw.decode("latin1").splitlines()
    begins = [n for n, s in enumerate(lines, 1) if s.startswith("[ActorBench] begin ")]
    ends = [n for n, s in enumerate(lines, 1) if s.startswith("[ActorBench] end ")]
    require(len(begins) == 1 and len(ends) <= 1 and (not ends or begins[0] < ends[0]),
            "one benchmark load required")
    audio = evidence(lines)
    owners, errors, items = set(), [], {}
    for number, line in enumerate(lines, 1):
        if line.startswith(FATAL):
            errors.append(number)
        if line.startswith("[voice start] "):
            m = START.fullmatch(line)
            require(m, f"malformed voice start on line {number}")
            owner, when, seq, channel = map(int, m.groups())
            if when != tick:
                continue
            require(number > begins[0] and (not ends or number < ends[0]) and
                    owner not in owners and seq not in items and seq > 0 and channel in (0, 3),
                    "repeated or invalid voice start")
            owners.add(owner)
            items[seq] = dict(owner=owner, sequence=seq, channel=channel, start_line=number)
    require(len(items) == count, "incomplete voice burst")
    for number, line in enumerate(lines, 1):
        notice, cancel, detail = NOTICE.fullmatch(line), CANCEL.fullmatch(line), DETAIL.fullmatch(line)
        if notice:
            owner, when, seq, event, woken = notice.groups()
            kind, generation = "notify", None
            value = dict(tick=int(when), woken=int(woken), event=event)
        elif cancel:
            owner, generation, seq, waiting, notify, when = cancel.groups()
            kind = "cancel"
            value = dict(waiting=int(waiting), tick=int(when) if when else None,
                         notify=int(notify) if notify else None)
        elif detail:
            stage, owner, generation, seq, channel, reason, tail = detail.groups()
            fields = TAG.findall(tail)
            require(len(fields) == len(dict(fields)) and not TAG.sub("", tail) and
                    not {"line", "reason"}.intersection(dict(fields)), "malformed detail")
            kind = stage.lower()
            value = dict(reason=reason, **{k: int(v) for k, v in fields})
        else:
            require(not line.startswith(("[R227 ENGINE] ", "[R227 CGAME] ", "[R227 GAME] cancelled ",
                                        "[stream auto] cancelled ", "[sound completion] ")),
                    f"unrecognized receipt on line {number}")
            continue
        row = items.get(int(seq))
        if row is None:
            continue
        require(int(owner) == row["owner"] and number > row["start_line"] and kind not in row,
                f"stale or repeated receipt on line {number}")
        if generation is not None:
            gen = int(generation)
            require(gen > 0 and row.setdefault("generation", gen) == gen, "mixed generations")
        if detail:
            require(int(channel) == row["channel"], "channel changed")
        if notice:
            require(int(when) >= tick and int(when) % 50 == 0 and event == "animscript facesound",
                    "unexpected notification")
        if cancel:
            require((when is None or int(when) >= tick) and (notify is None) == (row["channel"] == 0), "wrong cancellation owner")
        row[kind] = dict(value, line=number)
    admitted = blocked = notified = awakened = failures = 0
    for row in items.values():
        engine = row.get("engine", {})
        if engine.get("reason") == "capacity":
            require(all(k in engine for k in ("voices", "ambient", "loops", "legacy")) and
                    min(engine[k] for k in ("voices", "ambient", "loops", "legacy")) >= 0 and
                    engine.get("free") == 0 and engine.get("slot") == 0 and
                    engine.get("duration") == -1 and engine.get("slots", 0) > 0 and
                    sum(engine[k] for k in ("voices", "ambient", "loops", "legacy")) == engine["slots"],
                    "capacity without full occupancy")
            blocked += 1
        if engine.get("reason") == "play":
            require(engine.get("duration", -1) > 0 and engine.get("slot", 0) > 0,
                    "invalid play receipt")
            admitted += 1
        if "cancel" in row:
            require("notify" not in row or not row["cancel"]["waiting"], "cancelled waiter completed")
        if "notify" in row:
            notified += 1
            awakened += row["notify"]["woken"]
        if "cancel" in row or "cgame" in row:
            failures += 1
    return dict(schema="actor-voice-burst-v1", console_sha256=hashlib.sha256(raw).hexdigest(),
                device=audio["state"] == "DIRECTSOUND_READY", audio_evidence=audio,
                tick=tick, count=count, benchmark_end=bool(ends), errors=errors,
                play_receipts=admitted, capacity_refusals=blocked, cancelled_or_refused=failures,
                notifications=notified, woken=awakened, records=list(items.values()))


def expect(result, mode, engine=False):
    require(result["audio_evidence"]["state"] in ("DIRECTSOUND_READY", "PCM_READY", "PCM_MIXING"),
            "no confirmed sound backend")
    if mode == "capacity":
        require(len(result["errors"]) == 1 and result["capacity_refusals"] and
                result["capacity_refusals"] == result["cancelled_or_refused"] and
                result["capacity_refusals"] + result["play_receipts"] == result["count"],
                "incomplete capacity diagnosis")
        for r in result["records"]:
            if r.get("engine", {}).get("reason") == "capacity":
                cg, game = r.get("cgame", {}), r.get("cancel", {})
                require(cg.get("reason") == "stream-play" and cg.get("value") == -1 and
                        game.get("waiting") == 1 and (r["channel"] == 0 or game.get("notify") == 1) and
                        r["engine"]["line"] < cg["line"] <
                        game["line"] < result["errors"][0], "broken rejection chain")
    elif mode == "notified":
        require(result["benchmark_end"] and not result["errors"] and
                result["notifications"] == result["count"] and not result["cancelled_or_refused"] and not result["capacity_refusals"] and
                all(x.get("engine", {}).get("reason", "play") == "play" for x in result["records"]) and
                all(x["notify"]["woken"] == 1 for x in result["records"]),
                "missing or failed pain waiter")
        if engine:
            require(result["play_receipts"] == result["count"], "missing play receipt")
    else:
        raise ValueError("unknown expectation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("console", type=Path)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--tick", type=int, default=2600)
    parser.add_argument("--expect", choices=("capacity", "notified"))
    parser.add_argument("--engine", action="store_true", help="require actual mixer admission with --expect notified")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.engine and args.expect != "notified":
        parser.error("--engine requires --expect notified")
    result = audit(args.console.read_bytes(), args.tick, args.count)
    if args.expect:
        expect(result, args.expect, args.engine)
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, sort_keys=True))


if __name__ == "__main__":
    main()

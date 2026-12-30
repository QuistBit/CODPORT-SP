#!/usr/bin/env python3
"""Read buffered ACTOR_FRAME v1 observations from a Windows SP console.log.

Owner-thread walls, nested service costs and asynchronous swap returns
have different clocks and denominators. Never add nested or GL time to
the main-thread wall. Report each map, session and configuration apart.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

TAG = b"[ACTOR_FRAME] "
LAYOUT = {
    "epoch": "epoch", "frame": "frame", "t": "start end",
    "delta": "raw effective", "residual": "carry_in carry_out",
    "config": "cap smoothing smp log_mode offer",
    "us": "wall server client cap_poll steps publish slice barrier",
    "input": "events thinks think",
    "log": "writes write flush poll recorder",
    "swap": "swaps swap swap_max intervals interval interval_max failed lost",
    "bad": "bad",
}
LIMIT = 2 ** 32 - 1
SETTINGS = ("cap", "smoothing", "smp", "log_mode")
MAIN = ("server", "client", "cap_poll", "events", "other")
SUBSET = ("steps", "publish", "slice", "barrier", "think", "write", "flush", "poll")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def numbers(text):
    parts = text.split(",")
    require(all(re.fullmatch(r"-?\d{1,10}", p) for p in parts), "invalid number")
    values = list(map(int, parts))
    require(all(-2147483648 <= x <= LIMIT for x in values), "number out of range")
    return values


def decode(raw):
    require(raw.startswith(TAG) and len(raw) < 1024, "unexpected record")
    fields = raw[len(TAG):].decode("ascii").split()
    require(len(fields) == len(LAYOUT) + 3, "missing or extra field")
    data = {}
    for pair in fields:
        k, sep, v = pair.partition("=")
        require(sep and k not in data, "invalid field")
        data[k] = v
    require(set(data) == set(LAYOUT) | {"map", "v", "due"} and data["v"] == "1",
            "unknown field or version")
    require(re.fullmatch(r"[a-zA-Z0-9_./-]{1,63}", data["map"]), "unexpected map")
    r = {"map": data["map"]}
    for key, names in LAYOUT.items():
        values = numbers(data[key])
        require(len(values) == len(names.split()), key + " length")
        if key != "config":
            require(all(0 <= v < LIMIT for v in values), "invalid clock or counter")
        r.update(zip(names.split(), values))
    r["n"], *r["due"] = numbers(data["due"])
    require(0 <= r["n"] < LIMIT and len(r["due"]) == min(8, r["n"]) and
            all(0 <= v < LIMIT for v in r["due"]), "invalid steps")
    require(r["epoch"] and not r["bad"] and r["start"] <= r["end"], "bad clock")
    require(r["smp"] in (0, 1) and r["offer"] >= 0, "invalid configuration")
    r["other"] = r["wall"] - sum(r[k] for k in MAIN[:-1])
    require(r["other"] >= 0, "overlapping frame phases")
    require(r["server"] >= r["steps"] + r["publish"], "steps outside server")
    diff = r["steps"] - sum(r["due"])
    require(diff >= 0 and (r["n"] > 8 or diff < max(1, r["n"])), "step sum mismatch")
    require(r["swaps"] >= r["intervals"] and r["swap"] >= r["swap_max"] and
            r["interval"] >= r["interval_max"], "invalid swap totals")
    require((r["swaps"] or not r["swap"]) and (r["intervals"] or not r["interval"]),
            "swap time without a sample")
    return r


def distribution(values):
    seq = sorted(values)
    if not seq:
        return None
    n = len(seq)
    s = dict(n=n, mean=round(sum(seq) / n / 1000, 6), maximum=seq[-1] / 1000)
    for k, p in (("p50", 500), ("p95", 950), ("p99", 990), ("p99.9", 999)):
        s[k] = seq[(p*n-1)//1000] / 1000
    return s


def adjacent(a, b):
    return b["frame"] == a["frame"] + 1 and b["start"] == a["end"]


def longest(rows, predicate):
    run = maximum = 0
    previous = None
    for r in rows:
        if previous is not None and not adjacent(previous, r):
            run = 0
        run = run + 1 if predicate(r) else 0
        maximum = max(maximum, run)
        previous = r
    return maximum


def cohort(rows):
    if not rows:
        return None
    wall = sum(r["wall"] for r in rows)
    # Step service and publication are nested in server. Split server in
    # three here so that every microsecond in the wall has just one owner.
    exclusive = {k:sum(r[k] for r in rows) for k in ("steps", "publish", *MAIN[1:])}
    exclusive["remaining_server"] = sum(r["server"] for r in rows) - exclusive["steps"] - exclusive["publish"]
    require(min(exclusive.values()) >= 0 and sum(exclusive.values()) == wall, "bad cohort accounting")
    steps = sum(r["n"] for r in rows)
    return dict(frames=len(rows), steps=steps,
                wall_ms=distribution(r["wall"] for r in rows),
                step_mean_ms=round(exclusive["steps"]/steps/1000, 6) if steps else None,
                exclusive_ms={k:v/1000 for k,v in exclusive.items()},
                wall_percent={k:round(v*100/wall, 4) for k,v in exclusive.items()} if wall else None,
                nested_log_ms={k:sum(r[k] for r in rows)/1000 for k in ("write", "flush", "poll")},
                prior_recorder_ms=sum(r["recorder"] for r in rows)/1000)


def catchup(rows):
    """Describe the entry to a run separately from its steady state.

    One slow client frame can cause several steps on the following frame.
    Only pair immediate neighbours on both clocks. Do not infer causation
    from adjacent frames or include asynchronous swap times in their wall.
    """
    starts, previous, sustained = [], [], []
    buckets = {}
    for r in rows:
        buckets.setdefault(str(r["n"]) if r["n"] <= 8 else "9+", []).append(r)
    for a,b in zip(rows, rows[1:]):
        if not adjacent(a,b) or b["n"] < 2:
            continue
        if a["n"] < 2:
            starts.append(b)
            previous.append(a)
        else:
            sustained.append(b)
    return dict(before=cohort(previous), entering=cohort(starts), continuing=cohort(sustained),
                slow_200ms=cohort([r for r in rows if r["wall"] >= 200000]),
                by_steps={n:cohort(buckets[n]) for n in sorted(buckets)})


def summarize(rows, epoch, settings):
    def total(k):
        return sum(r[k] for r in rows)
    first, last = rows[0], rows[-1]
    samples = [v for r in rows for v in r["due"]]
    missing = total("n") - len(samples)
    holes = sum(b["frame"] != a["frame"]+1 or b["start"] != a["end"]
                for a, b in zip(rows, rows[1:]))
    swaps = dict(returns=total("swaps"), failed=total("failed"), dropped=total("lost"),
                 intervals=total("intervals"), elapsed_ms=total("interval") / 1000,
                 max_interval_ms=max(r["interval_max"] for r in rows) / 1000,
                 max_call_ms=max(r["swap_max"] for r in rows) / 1000,
                 call_total_ms=total("swap") / 1000, return_hz=None)
    if not holes and not swaps["failed"] and not swaps["dropped"] and total("interval"):
        swaps["return_hz"] = round(total("intervals")*1000000 / total("interval"), 3)
    worst = sorted(rows, key=lambda x: -x["wall"])[:10]
    return dict(map=first["map"], epoch=epoch, settings=dict(zip(SETTINGS, settings)),
                simulation_ms=[first["start"], last["end"]],
                frame_ids=[first["frame"], last["frame"]], frames=len(rows), gaps=holes,
                due_steps=total("n"), steps_per_frame=dict(sorted(Counter(r["n"] for r in rows).items())),
                catchup_profile=catchup(rows),
                catchup_frames=sum(r["n"] > 1 for r in rows),
                longest_catchup=longest(rows, lambda r:r["n"] > 1),
                longest_four_or_more=longest(rows, lambda r:r["n"] >= 4),
                frames_200ms_or_more=sum(r["wall"] >= 200000 for r in rows),
                frames_with_raw_above_200=sum(r["raw"] > 200 for r in rows),
                raw_ms=total("raw"), effective_ms=total("effective"),
                completed_commands=total("thinks"), log_writes=total("writes"),
                wall_ms=distribution(r["wall"] for r in rows),
                main_phases_ms={k:distribution(r[k] for r in rows) for k in MAIN},
                nested_ms_per_frame={k:distribution(r[k] for r in rows) for k in SUBSET},
                step_ms=distribution(samples) if not missing else None,
                omitted_step_details=missing, total_step_ms=total("steps") / 1000,
                over_50ms_steps=sum(v > 50000 for v in samples) if not missing else None,
                recorder_prior_writes_ms=total("recorder") / 1000,
                swaps=swaps,
                heaviest_frames=[{k:r[k] for k in
                    ("frame","start","end","raw","effective","n","due","wall",*MAIN,
                     *SUBSET,"swaps","swap_max","interval_max")} for r in worst])


def report(data, platform, name=None, start=None, stop=None):
    """Select by end-of-frame server time. Do not copy arbitrary log text."""
    runs, group, invalid = [], [], []
    current = None
    renderer = build = resolution = None
    tagged = 0

    def close():
        if group:
            run = summarize(group, current[1], current[2])
            run.update(build=current[3], renderer=current[4], resolution=current[5])
            runs.append(run)
            group.clear()

    for line, raw in enumerate(data.split(b"\n"), 1):
        if raw.startswith(b"[CODPORT] WolfSP engine "):
            close()
            m = re.search(rb"\bE\d{4}\b", raw)
            build = m.group().decode("ascii") if m else None
            renderer = resolution = None
        if raw.startswith(b"GL_RENDERER:"):
            renderer = next((x for x in ("llvmpipe","softpipe","gdi generic","zink","adreno",
                                         "radeon","nvidia","intel") if x.encode() in raw.lower()), "other")
        if raw.startswith(b"MODE:"):
            m = re.search(rb"(\d{1,5}) x (\d{1,5})", raw)
            resolution = list(map(int, m.groups())) if m else None
        if not raw.startswith(TAG):
            continue
        tagged += 1
        try:
            r = decode(raw.rstrip(b"\r"))
        except (ValueError, UnicodeError):
            invalid.append(line)
            close()
            continue
        key = (r["map"], r["epoch"], tuple(r[k] for k in SETTINGS), build, renderer, resolution)
        if current != key or (group and r["frame"] <= group[-1]["frame"]):
            close()
            current = key
        if ((name is None or name == r["map"]) and (start is None or r["end"] >= start)
                and (stop is None or r["end"] < stop)):
            group.append(r)
    close()
    gaps = sum(r["gaps"] for r in runs)
    status = "EMPTY" if not runs else "PARTIAL" if invalid or gaps or any(
        r["omitted_step_details"] or r["swaps"]["failed"] or r["swaps"]["dropped"] for r in runs
    ) else "RECORDED"
    return dict(schema=1, platform=platform, status=status, sha256=hashlib.sha256(data).hexdigest(),
                records=tagged, invalid_records=len(invalid), invalid_lines=invalid[:20],
                units="ms except heaviest_frames costs in us, clock fields start/end/raw/effective in ms",
                runs=runs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--platform", required=True,
                        choices=("windows-x86","droiddeck-fex","steam-deck","other"))
    parser.add_argument("--map")
    parser.add_argument("--from-ms", type=int)
    parser.add_argument("--until-ms", type=int)
    parser.add_argument("--out", type=Path, help="new JSON report, defaults to stdout")
    args = parser.parse_args()
    if args.from_ms is not None and args.until_ms is not None and args.until_ms <= args.from_ms:
        parser.error("empty interval")
    result = report(args.log.read_bytes(), args.platform, args.map, args.from_ms, args.until_ms)
    body = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.out:
        with args.out.open("x", encoding="utf8") as f:
            f.write(body)
    else:
        sys.stdout.write(body)
    if result["status"] != "RECORDED":
        print("No complete sequence for this selection. Inspect the JSON status and records.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

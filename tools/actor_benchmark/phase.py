#!/usr/bin/env python3
"""Compare one phase of a recurring server tick pattern with all remaining ticks."""
import argparse
import json
from pathlib import Path
from report import Profile, require


def breakdown(profile, period, offset, start=0, stop=0):
    require(period > 50 and period % 50 == 0 and 0 <= offset < period, "invalid phase grid")
    require(start >= 0 and (not stop or start < stop), "invalid time bounds")
    ticks = [s for s in profile.steps if start <= s.time and (not stop or s.time < stop)]
    require(ticks and all(b.time - a.time == 50 for a, b in zip(ticks, ticks[1:])),
            "expected contiguous completed 50 ms server ticks")
    # Keep whole periods, so each phase has the same number of observations.
    # A busy tick in the first or last partial period must not skew a comparison.
    initial = len(ticks)
    # Anchor the first round at the first sample. Discard only an incomplete
    # tail, including when a complete capture starts on a nonzero phase.
    ticks = ticks[:initial - initial % (period // 50)]
    parts = {}
    for step in ticks:
        parts.setdefault(step.time % period, []).append(step)
    require(len(parts) == period // 50 and offset in parts, "incomplete period or missing phase")
    selected = profile.summarize(parts[offset])
    others = profile.summarize([s for s in ticks if s.time % period != offset])
    total = sum(s.ticks for s in ticks)
    series = []
    for phase, items in sorted(parts.items()):
        s = profile.summarize(items)
        series.append(dict(offset=phase, fraction=sum(v.ticks for v in items)/total,
                           wall_ms=s["wall_ms"], thread_cpu_ms=s["thread_cpu_ms"],
                           over_2_ms=s["over_2_ms"], over_60hz=s["over_60hz"],
                           groups=s["groups"]))
    ranking = []
    a, b = [{d["name"]: d for d in x["functions"]} for x in (selected, others)]
    for name in sorted(a.keys() | b.keys()):
        row = dict(name=name, group=(a.get(name) or b[name])["group"])
        for tag, functions, window in (("selected", a, selected), ("other", b, others)):
            data = functions.get(name, {})
            for value in ("calls", "self_ms", "copied", "cleared", "compared", "allocated"):
                if value in ("calls", "self_ms") or profile.info["memory"]:
                    row[tag + "_" + value + "_per_tick"] = data.get(value, 0) / window["wall_ms"]["n"]
        row["excess_self_ms"] = row["selected_self_ms_per_tick"] - row["other_self_ms_per_tick"]
        ranking.append(row)
    ranking.sort(key=lambda x: -x["excess_self_ms"])
    return dict(schema="actor-phase-v1", period_ms=period, selected_offset_ms=offset,
                first=ticks[0].time, last=ticks[-1].time, n=len(ticks), trimmed=initial-len(ticks), mode=profile.mode,
                hot=profile.info["hot"], phases=series, selected_ms=selected["wall_ms"],
                other_ms=others["wall_ms"], functions=ranking)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--period", type=int, required=True, help="simulation period in milliseconds")
    parser.add_argument("--offset", type=int, required=True, help="selected server time modulo the period")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, default=0)
    args = parser.parse_args()
    result = breakdown(Profile(args.profile), args.period, args.offset, args.start, args.stop)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    for item in result["phases"]:
        print("offset=%3d n=%5d mean=%8.3f ms share=%5.1f%%" %
              (item["offset"], item["wall_ms"]["n"], item["wall_ms"]["mean"], item["fraction"]*100))
    for fn in result["functions"][:10]:
        print("%+8.3f ms  %s" % (fn["excess_self_ms"], fn["name"]))


if __name__ == "__main__":
    main()

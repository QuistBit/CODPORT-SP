#!/usr/bin/env python3
"""Attribute frame stalls to work charged in that particular frame and to individual ticks."""
from collections import Counter, defaultdict
import argparse
import json
from pathlib import Path

from record import fingerprint
from report import Profile, require, stats


def longest(frames, hz, rate):
    """Longest run by count, then by elapsed time. Missing frame IDs break the run."""
    peak = run = (0, 0)
    first = start = last = prior = None
    for s in frames:
        if prior is not None and prior + 1 != s.frame:
            run = (0, 0)
        if s.ticks * rate > hz:
            if not run[0]:
                start = s.frame
            run = run[0] + 1, run[1] + s.ticks
            if run > peak:
                peak, first, last = run, start, s.frame
        else:
            run = (0, 0)
        prior = s.frame
    return dict(n=peak[0], wall_ms=peak[1]*1000/hz, first_frame=first, last_frame=last)


def stalls(profile, start=0, stop=0, limit=10):
    require(0 <= start and (stop == 0 or stop > start) and 1 <= limit <= 100, "invalid window or limit")
    scale = 1000 / profile.hz

    def inside(s):
        return start <= s.time and (stop == 0 or s.time < stop)

    frames = [s for s in profile.frames if inside(s)]
    steps = [s for s in profile.steps if inside(s)]
    require(frames, "no complete frame within the selected window")
    require(not any(s.foreign for s in frames), "trace includes scopes from another thread")

    def detail(s):
        functions = []
        groups = Counter()
        actors = []
        for i, row in s.rows.items():
            if i >= len(profile.sites):
                actors.append(dict(slot=i-len(profile.sites), calls=row[1], self_ms=row[5]*scale))
                continue
            group, name, kind = profile.sites[i]
            if kind != "scope":
                continue
            groups[group] += row[5]
            functions.append(dict(name=name, group=group, calls=row[1], self_ms=row[5]*scale))
        residue = s.ticks - sum(groups.values())
        require(residue >= 0, "negative unscoped cost")
        groups["Unscoped"] += residue

        def top(items, count):
            return sorted(items, key=lambda x: -x["self_ms"])[:count]

        return dict(frame=s.frame, simulation_ms=s.time, wall_ms=s.ticks*scale, cpu_ms=s.cpu*.0001,
                    groups_ms={g:t*scale for g,t in groups.most_common()},
                    functions=top(functions, 10), actor_scopes=top(actors, 5))

    # Slice durations are measured independently of function timers. They
    # cover non-overlapping work inside the frame, including entry/exit cost.
    by_count = defaultdict(list)
    for s in frames:
        charges = profile.slices.get(s.frame, [])
        due = sum(completed for _,completed,_ in charges)
        cost = sum(wall for _,_,wall in charges)
        require(cost <= s.ticks and due == (s.rows[1][1] if 1 in s.rows else 0)
                and len(charges)-due == (s.rows[2][1] if 2 in s.rows else 0),
                f"slice totals inconsistent with frame {s.frame}")
        by_count[due].append((s, cost))

    def breakdown(rows):
        return dict(wall_ms=stats((s.ticks for s,_ in rows), scale),
                    charged_server_ms=stats((cost for _,cost in rows), scale),
                    outside_slices_ms=stats((s.ticks-cost for s,cost in rows), scale))

    def frame_detail(s):
        charges = profile.slices.get(s.frame, [])
        cost = sum(wall for _,_,wall in charges)
        return dict(**detail(s), charged_server_ms=cost*scale,
                    outside_slices_ms=(s.ticks-cost)*scale,
                    slices=[dict(target_ms=t, completed=c, wall_ms=w*scale) for t,c,w in charges])

    def worst(series):
        return sorted(series, key=lambda s:-s.ticks)[:limit]

    return dict(schema="actor-stalls-v1", simulation_window=[start, stop],
                frames=len(frames), completed_ticks=len(steps),
                slices_with_uncommitted_target=sum(t in profile.tail for s in frames
                                                    for t,_,_ in profile.slices.get(s.frame, [])),
                by_completed_ticks={str(k):breakdown(v) for k,v in sorted(by_count.items())},
                longest_over_budget={str(r):longest(frames, profile.hz, r) for r in (90, 60, 20, 10)},
                worst_frames=[frame_detail(s) for s in worst(frames)],
                worst_ticks=[dict(**detail(s), parts=s.pieces) for s in worst(steps)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, default=0)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    try:
        sha = fingerprint(args.profile)
        data = stalls(Profile(args.profile), args.start, args.stop, args.limit)
        require(fingerprint(args.profile) == sha, "trace changed during analysis")
        data["trace_sha256"] = sha
        encoded = json.dumps(data, indent=2, allow_nan=False)
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                f.write(encoded + "\n")
        else:
            print(encoded)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

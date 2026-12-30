#!/usr/bin/env python3
"""Verify the optional --hot draw sidecar against sealed Actor profile frames."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from report import Profile, require

PASSES = {"wire", "dlight", "fog", "generic", "multi", "vertex", "lightmap"}


def verified(profile, events):
    require(profile.info.get("hot"), "requires an --actor-hot profile")
    sites = [i for i, site in enumerate(profile.sites)
             if tuple(site) == ("Renderer", "R_DrawElements", "scope")]
    require(len(sites) == 1, "expected exactly one measured draw site")
    frames = {f.frame: f for f in profile.frames}
    threshold = (profile.hz + 499) // 500
    require(len(events) >= 2 and events[0] == dict(kind="begin", version=1, hz=profile.hz,
                                                 threshold=threshold), "missing or incompatible draw header")
    require(events[-1] == dict(kind="end", dropped=0, unmapped=0, omitted=0),
            "incomplete draws or attribution overflow")
    by_frame = defaultdict(list)
    previous = (-1, 0)
    for d in events[1:-1]:
        require(d["kind"] == "draw" and not d["omitted"] and d["pass"] in PASSES,
                "invalid draw or incomplete batch")
        f = frames.get(d["frame"])
        require(f is not None and d["time_ms"] == f.time, "unsealed draw or game time mismatch")
        row = f.rows.get(sites[0])
        key = (f.frame, d["ordinal"])
        require(key > previous and row and 1 <= d["ordinal"] <= row[1], "unordered or invalid draw index")
        previous = key
        require(0 <= d["ticks"] <= row[2] and d["peak"] == int(d["ticks"] >= threshold),
                "draw duration differs from measured range")
        contributors = d["batch_actors"]
        require(len(contributors) <= 16 and all(
            0 <= a["entity"] < 2048 and a["model"] and a["indexes"] > 0 and
            0 <= a["part"] < 8 and a["lod"] >= 0 for a in contributors), "invalid actor source")
        changed = any(a["prior_handle"] >= 0 and
                      (a["handle"], a["lod"]) != (a["prior_handle"], a["prior_lod"])
                      for a in contributors)
        require(d["change"] == int(changed) and (d["peak"] or changed), "unexplained draw event")
        assigned = sum(a["indexes"] for a in contributors)
        require(assigned <= d["batch_indexes"] and (d["subset"] or d["indexes"] == d["batch_indexes"]),
                "actor inputs exceed the drawn batch")
        coverage = ("batch_only" if d["subset"] else "no_actor_source" if not assigned else
                    "actor_and_other" if assigned != d["batch_indexes"] else "actor")
        # A draw is charged once even if multiple actor models supplied geometry.
        by_frame[f.frame].append(dict(d, coverage=coverage, ms=1000*d["ticks"]/profile.hz))
    for f in profile.frames:
        row = f.rows.get(sites[0])
        if not row:
            continue
        times = [d["ticks"] for d in by_frame.get(f.frame, ())]
        require(sum(times) <= row[4] and
                (row[2] < threshold or max(times, default=0) == row[2]),
                f"missing maximum or excess ticks in frame {f.frame}")
    return [d for group in by_frame.values() for d in group]


def summary(profile, rows, start=0, until=None, limit=10):
    data = [d for d in verified(profile, rows)
            if start <= d["time_ms"] and (until is None or d["time_ms"] < until)]
    peaks = sorted((d for d in data if d["peak"]), key=lambda d: -d["ticks"])
    per_material = defaultdict(list)
    for d in peaks:
        per_material[(d["material"], d["stage"], d["pass"])].append(d["ticks"])
    top = sorted(per_material, key=lambda k: -sum(per_material[k]))
    peak_frames = {p["frame"] for p in peaks[:limit]}
    return dict(schema="actor-draw-v1", threshold_ms=1000*rows[0]["threshold"]/profile.hz,
                foreign_frames=sum(f.foreign > 0 for f in profile.frames),
                peaks=len(peaks), changes=sum(d["change"] for d in data),
                peak_materials=[dict(material=k[0], stage=k[1], iterator=k[2],
                                     peak_calls=len(per_material[k]),
                                     peak_ms=1000*sum(per_material[k])/profile.hz) for k in top[:limit]],
                heaviest=peaks[:limit],
                same_frame_changes=[d for d in data if d["change"] and
                                    d["frame"] in peak_frames])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path, help="actor_profile.bin or .bin.gz")
    parser.add_argument("--draws", type=Path, help="defaults to actor_draw.jsonl in the same folder")
    parser.add_argument("--from-ms", type=int, default=0)
    parser.add_argument("--until-ms", type=int)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    sidecar = args.draws or args.profile.with_name("actor_draw.jsonl")
    try:
        require(args.limit > 0, "positive limit required")
        records = [json.loads(line) for line in sidecar.read_text(encoding="ascii").splitlines()]
        result = summary(Profile(args.profile), records, args.from_ms, args.until_ms, args.limit)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

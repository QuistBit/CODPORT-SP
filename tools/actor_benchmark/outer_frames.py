#!/usr/bin/env python3
"""Read a contiguous, guarded interval of com_speeds 1 console records.

The caller supplies the scene, hardware and comparison boundaries.  These
are coarse counters from an outer loop.  None of them counts server ticks.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

LABELS = ("frame", "all", "sv", "ev", "cl", "gm", "rf", "bk")
FORMAT = re.compile(rb"[ \t]+".join(key.encode("ascii") + rb":[ \t]*(-?\d{1,12})"
                                    for key in LABELS), re.I)
CANDIDATE = re.compile(rb"frame[ \t]*:", re.I)


def summary(xs):
    a = sorted(xs)
    count = len(a)
    out = dict(mean=sum(a) / count, min=a[0], max=a[-1], negative=sum(v < 0 for v in a))
    for key, q in zip(("p50", "p95", "p99", "p999"), (500, 950, 990, 999)):
        out[key] = a[(q * count - 1) // 1000]
    return out


def window(lines, first, last):
    """Both bounds are 1-based inclusive line numbers. Require two neighbor frames."""
    if not 1 <= first <= last:
        raise ValueError("invalid line range")
    previous = None
    samples = []
    digest = hashlib.sha256()
    for i, raw in enumerate(lines, 1):
        line = raw.strip()
        if not CANDIDATE.match(line):
            continue
        match = FORMAT.fullmatch(line)
        if not match or not raw.endswith(b"\n"):
            if i < first:
                previous = None
                continue
            raise ValueError(f"incomplete timing record at line {i}")
        values = tuple(map(int, match.groups()))
        # sv and cl are signed residuals. Keep the signs visible to the reader.
        valid = all(values[k] >= 0 for k in (0, 1, 3, 5, 6, 7))
        if i < first:
            previous = values[0] if valid else None
            continue
        if not valid:
            raise ValueError(f"unusable clock interval at line {i}")
        if previous is None or previous + 1 != values[0]:
            raise ValueError(f"no continuous preceding frame at line {i}")
        previous = values[0]
        if i > last:
            if not samples or samples[0][0] != first or samples[-1][0] != last:
                raise ValueError("both boundaries must point to a complete frame")
            return dict(schema="actor-outer-v1", source="com_speeds 1", lines=[first, last],
                        frames=[samples[0][1][0], samples[-1][1][0]], n=len(samples),
                        unit="integer milliseconds in the outer loop",
                        records_sha256=digest.hexdigest(),
                        fields={key: summary([row[k] for _, row in samples])
                                for k, key in enumerate(LABELS) if k})
        samples.append((i, values))
        digest.update(line + b"\n")
    raise ValueError("no following complete frame after the measured window")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--first-line", type=int, required=True)
    parser.add_argument("--last-line", type=int, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        with args.log.open("rb") as stream:
            report = window(stream, args.first_line, args.last_line)
        output = json.dumps(report, indent=2, allow_nan=False)
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                f.write(output + "\n")
        print(output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

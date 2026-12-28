#!/usr/bin/env python3
"""Read the Actor benchmark's sealed x86 profile and optional SP engine log."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
import json
from pathlib import Path
import re
from struct import Struct

PREAMBLE = Struct("<4IQ")
HEADER = Struct("<8I3Q")
ROW = Struct("<4I12Q")
SAMPLE = Struct("<3I")
EDGE = Struct("<2I2Q")
KEYS = ("site", "calls", "maximum", "maxself", "total", "self", "cycles", "own_cycles",
        "cpu", "own_cpu", "copied", "cleared", "compared", "allocated", "units", "repeated")
QUANTILES = (("p50", 500), ("p95", 950), ("p99", 990), ("p999", 999))


def require(value, message):
    if not value:
        raise ValueError(message)


def stats(values, scale=1):
    a = sorted(values)
    if not a:
        return None
    d = {"n": len(a), "mean": sum(a) * scale / len(a), "max": a[-1] * scale,
         "sum": sum(a) * scale}
    d.update({k: a[(len(a) * p - 1) // 1000] * scale for k, p in QUANTILES})
    return d


def bucket_bounds(index, bins):
    if index < 256:
        return index, index
    shift, fine = divmod(index - 256, 128)
    return (128 + fine) << (shift + 1), None if index == bins - 1 else ((129 + fine) << (shift + 1)) - 1


def quantiles(hist, count, bins, scale):
    require(sum(hist.values()) == count, "sealed function histogram count differs from trace")
    answer, cumulative = {}, 0
    for b in sorted(hist):
        cumulative += hist[b]
        for k, p in QUANTILES:
            if k not in answer and cumulative * 1000 >= count * p:
                lo, hi = bucket_bounds(b, bins)
                answer[k] = [lo * scale, None if hi is None else hi * scale]
    return answer


def merge(rows, items):
    for site, data in items.items():
        dest = rows.setdefault(site, [site] + [0] * (len(KEYS) - 1))
        for i in range(1, len(KEYS)):
            if i in (2, 3):
                dest[i] = max(dest[i], data[i])
            else:
                dest[i] += data[i]


@dataclass
class Sample:
    frame: int
    time: int
    ticks: int
    cycles: int
    cpu: int
    rows: dict
    peak: int = 0
    foreign: int = 0
    pieces: int = 1

    def add(self, seq, wall, cycles, cpu, rows):
        self.frame = seq
        self.ticks += wall
        self.cycles += cycles
        self.cpu += cpu
        self.pieces += 1
        merge(self.rows, rows)


class Profile:
    def __init__(self, path):
        self.hist = defaultdict(Counter)
        self.edges = {}
        self.frames, self.steps, self.tail = [], [], {}
        # The merged step can span multiple displayed frames. Keep the
        # original charge on each frame even when its step never matures.
        self.slices = defaultdict(list)
        path = Path(path)
        with (gzip.open if path.suffix == ".gz" else open)(path, "rb") as f:
            self.read(f)

    def read(self, f):
        def read(n):
            data = f.read(n)
            require(n == len(data), "truncated profile, missing footer or incomplete frame")
            return data
        magic, self.mode, meta, self.bins, self.hz = PREAMBLE.unpack(read(PREAMBLE.size))
        require(magic == 0x31504241 and self.mode in (1, 2, 3) and self.hz and
                0 < meta < (1 << 20) and self.bins == 3584, "invalid ABP1 header")
        self.info = json.loads(read(meta))
        self.sites = self.info["sites"]
        n = len(self.sites)
        require(self.info["version"] == 1 and 3 <= n <= 2048, "wrong site table")
        require([r[1] for r in self.sites[:3]] == ["Com_Frame", "SV_Tick", "SV_EarlyWork"], "bad roots")
        seq = None
        while True:
            kind, frame, time, size, flags, foreign, peak, aux, wall, cycles, cpu = HEADER.unpack(read(HEADER.size))
            require(not flags, f"profile instrumentation fault {flags} at frame {frame}")
            if kind == 4:
                require(seq is None, "unfinished frame")
                break
            if seq is None:
                seq = frame
            require(seq == frame and kind in (1, 2, 3) and size <= n + 2048, "bad record order")
            rows = {r[0]: r for r in ROW.iter_unpack(read(ROW.size * size))}
            require(len(rows) == size and max(rows, default=-1) < n + 2048, "corrupt rows")
            own = sum(r[5] for i, r in rows.items() if i < n)
            require(kind - 1 in rows and wall > 0 and rows[kind - 1][4] == own <= wall,
                    f"unbalanced exclusive time in frame {frame} type {kind}")
            if kind == 1:
                require(not self.frames or self.frames[-1].frame < seq, "repeated frame")
                self.frames.append(Sample(frame, time, wall, cycles, cpu, rows, peak, foreign))
                seq = None
            else:
                self.slices[frame].append((time, kind == 2, wall))
                if time in self.tail:
                    self.tail[time].add(frame, wall, cycles, cpu, rows)
                else:
                    self.tail[time] = Sample(frame, time, wall, cycles, cpu, rows)
                if kind == 2:
                    self.steps.append(self.tail.pop(time))
        require(size <= self.bins * n and aux <= n*n, "corrupt trailer")
        for site, b, count in SAMPLE.iter_unpack(read(size * SAMPLE.size)):
            require(site < n and b < self.bins and count, "bad histogram")
            self.hist[site][b] += count
        for parent, child, count, ticks in EDGE.iter_unpack(read(aux * EDGE.size)):
            require(parent < n and child < n, "bad call edge")
            require(count and (parent, child) not in self.edges, "empty or duplicate call edge")
            self.edges[(parent, child)] = (count, ticks)
        counts = Counter()
        for block in self.frames:
            for i, row in block.rows.items():
                if i < n and self.sites[i][2] == "scope":
                    counts[i] += row[1]
        parents = Counter()
        for (p, c), (calls, ticks) in self.edges.items():
            parents[c] += calls
        parents[0] += len(self.frames)
        if counts != parents:
            if self.info.get("sealed_edges"):
                raise ValueError("call edges include unsealed work or miss calls")
            self.edges.clear()  # Legacy trial captures included the discarded quit frame here.
        require(read(8) == b"ABP1END\n" and not f.read(1), "missing seal or trailing data")

    def summarize(self, series, full=False):
        if not series:
            return None
        n = len(series)
        unit = 1000 / self.hz
        total = sum(v.ticks for v in series)
        rows = {}
        for v in series:
            merge(rows, v.rows)
        groups, functions, counters, entities = Counter(), [], [], []
        for i, row in rows.items():
            r = dict(zip(KEYS, row))
            count = r["calls"]
            if i >= len(self.sites):
                entities.append(dict(slot=i-len(self.sites), calls=count, self_ms=r["self"]*unit,
                                     mean_self_ms=r["self"]*unit/n, max_scope_ms=r["maxself"]*unit))
                continue
            group, name, kind = self.sites[i]
            if kind != "scope":
                counters.append(dict(name=name, group=group, kind=kind, calls=count, units=r["units"],
                                     repeated=r["repeated"], per_sample=(count if kind == "query" else r["units"])/n))
                continue
            groups[group] += r["self"]
            counts = stats(v.rows[i][1] if i in v.rows else 0 for v in series)
            timing = stats([v.rows[i][5] if i in v.rows else 0 for v in series], unit)
            fn = dict(name=name, group=group, calls=count, calls_per_sample=counts, self_ms_per_sample=timing,
                      sum_ms=r["total"]*unit, self_ms=r["self"]*unit, fraction=r["self"]/total,
                      mean_us=r["total"]*unit*1000/count, max_us=r["maximum"]*unit*1000,
                      max_self_us=r["maxself"]*unit*1000,
                      cycles=r["cycles"] if self.mode>=2 else None,
                      own_cycles=r["own_cycles"] if self.mode>=2 else None,
                      cpu_ms=r["cpu"]*0.0001 if self.mode>=3 else None,
                      own_cpu_ms=r["own_cpu"]*0.0001 if self.mode>=3 else None)
            if self.info["memory"]:
                fn.update({k:r[k] for k in ("copied", "cleared", "compared", "allocated")})
            if full:
                fn["call_us_bounds"] = quantiles(self.hist[i], count, self.bins, unit*1000)
            functions.append(fn)
        overhead = total - sum(groups.values())
        require(overhead >= 0, "nested costs counted twice")
        groups["Unscoped"] += overhead
        return dict(wall_ms=stats([v.ticks for v in series],unit),
                    thread_cpu_ms=stats([v.cpu for v in series],0.0001),
                    thread_cycles=stats([v.cycles for v in series]),
                    over_2_ms=sum(v.ticks*unit>2 for v in series),
                    over_60hz=sum(v.ticks*unit>1000/60 for v in series),
                    over_90hz=sum(v.ticks*unit>1000/90 for v in series),
                    first=series[0].time,last=series[-1].time,parts=sum(v.pieces for v in series),
                    foreign_scopes=sum(v.foreign for v in series),max_depth=max(v.peak for v in series),
                    groups={k:dict(sum_ms=t*unit,mean_ms=t*unit/n,fraction=t/total) for k,t in groups.most_common()},
                    functions=sorted(functions,key=lambda t:-t["self_ms"]),
                    metrics=sorted(counters,key=lambda t:(t["group"],t["name"])),
                    entities=sorted(entities,key=lambda t:-t["self_ms"]))

    def report(self, start=0, stop=0):
        def chosen(s):
            return start <= s.time and (not stop or s.time < stop)
        frames = [s for s in self.frames if chosen(s)]
        steps = [s for s in self.steps if chosen(s)]
        require(frames, "no complete frames in interval")
        full = len(frames) == len(self.frames)
        edges = [dict(parent=self.sites[p][1], child=self.sites[c][1], calls=a, sum_ms=b*1000/self.hz)
                 for (p,c),(a,b) in self.edges.items()] if full else []
        return dict(schema="actor-profile-v1", mode=self.mode, hz=self.hz, memory=self.info["memory"],
                    hot=self.info["hot"], intervals=[start,stop], uncommitted_steps=sorted(self.tail),
                    frames=self.summarize(frames,full), ticks=self.summarize(steps),
                    call_edges=sorted(edges,key=lambda t:-t["sum_ms"]))


def print_summary(result):
    for name in ("ticks", "frames"):
        part = result.get(name)
        if part is None:
            continue
        d = part["wall_ms"]
        print(name, d["n"], " ".join(f"{k}={d[k]:.3f}" for k in ("mean","p50","p95","p99","p999","max")))
        print("  self ms per sample", " ".join(f"{k}={r['mean_ms']:.3f}" for k,r in part["groups"].items()))
        for fn in part["functions"][:10]:
            print(f"  {fn['name']:42} {fn['self_ms_per_sample']['mean']:8.3f} ms  {fn['calls_per_sample']['mean']:9.2f} calls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--start", type=int, default=0, help="first included simulation time in ms")
    parser.add_argument("--stop", type=int, default=0, help="first excluded simulation time in ms")
    args = parser.parse_args()
    result = Profile(args.profile).report(args.start, args.stop)
    if args.out:
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print_summary(result)

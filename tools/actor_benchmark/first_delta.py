"""Verify a short Actor Benchmark ab_trace window and locate the first differing tick."""
import argparse
from pathlib import Path
import re
import struct
import sys

SEED = 2166136261
GROUPS = ("core", "origin", "angles", "bank0", "bank1")
FIELDS = ("slot", "index", "health", "alive", "enemyPlusOne", "native", "goal",
          "selectionLow", "models", "origin.x", "origin.y", "origin.z",
          "angles.x", "angles.y", "angles.z")
PLAYER = ("commandTime", "cmd.serverTime", "lastCmdTime",
          "buttons", "wbuttons", "cmd.weapon", "forward", "right", "up",
          "cmd.pitch", "cmd.yaw", "cmd.roll", "pm_type", "pm_flags", "ground",
          "viewheight", "weapon", "weaponstate", "health", "eFlags",
          "origin.x", "origin.y", "origin.z", "velocity.x", "velocity.y", "velocity.z",
          "viewangles.x", "viewangles.y", "viewangles.z", "linked.x", "linked.y", "linked.z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fold(h, values):
    for x in values:
        h = ((h ^ x) * 16777619) & 0xffffffff
    return h


def words(s, low, high=None):
    n, rem = divmod(len(s), 8)
    require(not rem and low <= n <= (low if high is None else high)
            and re.fullmatch("[0-9a-f]+", s), "invalid hex word stream")
    return tuple(int(s[i:i+8], 16) for i in range(0, len(s), 8))


def actor(s):
    raw = words(s, 16, 118)
    fields, version = raw[:15], raw[15]
    if not version:
        require(len(raw) == 16, "payload without wire")
        return fields, 0, ()
    require(len(raw) >= 20, "missing sparse mask")
    bits = sum(raw[16+i] << (32*i) for i in range(4))
    payload = raw[20:]
    require(bits >> 98 == 0 and bits.bit_count() == len(payload) and all(payload),
            "invalid sparse payload")
    it = iter(payload)
    return fields, version, tuple(next(it) if bits & 1 << i else 0 for i in range(98))


def verify(text):
    """Check order, population, complete sparse words and both kinds of signature."""
    starts = re.findall(r"^\[ActorBench\] begin time=(\d+) seed=(\d+)\r?$", text, re.M)
    require(len(starts) == 1, "expected one benchmark begin")
    epoch, seed = map(int, starts[0])
    samples = {}
    for ms, count, h in re.findall(
            r"^\[ActorBench\] sample ms=(\d+) steps=\d+ actors=(\d+) .* state=([0-9a-f]{8})\r?$", text, re.M):
        require(int(ms) not in samples, "duplicate benchmark sample")
        samples[int(ms)] = int(count), int(h, 16)
    lines = [line.split()[1:] for line in text.splitlines() if line.startswith("[ABTrace]")]
    require(lines and len(lines[0]) == 5 and lines[0][0] == "begin",
            "expected one ab_trace window, e.g. +set ab_trace 1050-2000")
    _, lo, hi, prior, sync = lines[0]
    lo, hi, sync = int(lo), int(hi), int(sync)
    require(0 <= lo <= hi <= 600000 and hi-lo <= 2000 and not (lo % 50 or hi % 50),
            "invalid trace range")
    h, = words(prior, 1)
    if lo == 0:
        require(h == SEED, "invalid initial state")
    elif lo-50 in samples:
        require(h == samples[lo-50][1], "prior benchmark sample mismatch")
    groups = [SEED]*5
    ticks, rows, expected = {}, [], lo
    for line in lines[1:]:
        require(len(line) in (3, 7) and expected <= hi and int(line[1]) == expected,
                f"unexpected record at elapsed {expected}")
        if line[0] == "a":
            require(len(line) == 3 and len(rows) < 32, "invalid actor row")
            f, v, bank = actor(line[2])
            require(f[1] < 32 and (not rows or f[1] > rows[-1][0][1]) and
                    all(f[0] != prev[0][0] for prev in rows), "duplicate or out-of-order actor")
            rows.append((f, v, bank))
            payload = struct.pack("<98I", *bank) if bank else b""
            h = fold(fold(h, f), payload)
            chunks = f[:9], f[9:12], f[12:], payload[:240], payload[240:]
            groups = [fold(g, chunk) for g, chunk in zip(groups, chunks)]
            continue
        require(line[0] == "s" and len(line) == 7, "unexpected trace record")
        _, _, tick, count, state, signatures, ps = line
        n = len(rows)
        require(int(tick) == epoch + expected and int(count) == n,
                f"tick or population mismatch at elapsed {expected}")
        h = fold(h, (n,))
        groups = [fold(g, (n,)) for g in groups]
        require(words(state, 1) == (h,) and words(signatures, 5) == tuple(groups),
                f"signature mismatch at elapsed {expected}")
        if expected in samples:
            require(samples[expected] == (n, h), f"benchmark sample mismatch at elapsed {expected}")
        ticks[expected] = (rows, () if ps == "-" else words(ps, 32), groups, h)
        rows = []
        expected += 50
    require(not rows and expected == hi+50, "incomplete trace window")
    return dict(epoch=epoch, seed=seed, lo=lo, hi=hi, prior=prior, sync=sync, ticks=ticks)


def show(x, floating=False):
    v = struct.unpack("<f" if floating else "<i", struct.pack("<I", x))[0]
    return f"{v}({x:08x})"


def difference(a, b):
    """Compare raw inputs independently of signatures, with player context kept separate."""
    for key in ("epoch", "seed", "lo", "hi"):
        require(a[key] == b[key], f"{key} mismatch")
    found = {}
    if a["prior"] != b["prior"]:
        found["prior"] = f"history already differs before elapsed {a['lo']}"
    if a["sync"] != b["sync"]:
        found["sync"] = f"g_syncronousClients {a['sync']} -> {b['sync']}"
    for ms in a["ticks"]:
        x, p, left, _ = a["ticks"][ms]
        y, q, right, _ = b["ticks"][ms]
        prefix = f"elapsed={ms} GAME={a['epoch']+ms}"
        if len(p) != len(q):
            found.setdefault("player", f"{prefix} client presence")
        else:
            for i, (u, v) in enumerate(zip(p, q)):
                if u != v:
                    key = "timing" if i < 3 else "input" if i < 12 else "player"
                    found.setdefault(key, f"{prefix} {PLAYER[i]} {show(u, i >= 20)} -> {show(v, i >= 20)}")
        if "actor" in found or x == y:
            continue
        changed = ",".join(g for g, u, v in zip(GROUPS, left, right) if u != v) or "metadata"
        if len(x) != len(y):
            detail = f"population {len(x)} -> {len(y)}"
        else:
            (f, version, bank), (g, other, target) = next((r, s) for r, s in zip(x, y) if r != s)
            if f != g:
                i = next(i for i in range(15) if f[i] != g[i])
                detail = f"{FIELDS[i]} {show(f[i], i >= 9)} -> {show(g[i], i >= 9)}"
            elif version != other:
                detail = f"wire {version} -> {other}"
            else:
                i = next(i for i in range(98) if bank[i] != target[i])
                name = f"bank[{i}]"
                if version == 29:
                    name = f"weight[{i}]" if i < 60 else f"phase[{i-60}]"
                detail = f"{name} {show(bank[i], True)} -> {show(target[i], True)}"
            detail = f"slot={f[0]} index={f[1]} {detail}"
        found["actor"] = f"{prefix} groups={changed} {detail}"
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path, nargs="?")
    args = parser.parse_args()
    traces = []
    try:
        for path in (args.left, args.right):
            if path is None:
                continue
            t = verify(path.read_bytes().decode("latin1"))
            traces.append(t)
            print(f"{path} checked {len(t['ticks'])} ticks, epoch={t['epoch']} seed={t['seed']} "
                  f"elapsed={t['lo']}-{t['hi']} sync={t['sync']}")
        if len(traces) == 2:
            found = difference(*traces)
            for key, message in found.items():
                print(key, message)
            if "prior" in found or "actor" in found:
                return 1
            print("actor fields and measured bank agree throughout the selected interval")
        return 0
    except (OSError, ValueError) as err:
        print(str(err), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

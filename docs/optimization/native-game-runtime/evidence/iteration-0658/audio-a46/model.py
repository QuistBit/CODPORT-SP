"""Synthetic bounds on already accepted owner counters, no invented game records."""
from pathlib import Path
import json
import sys
import verify46 as v


def fixture(d, variant, initial):
    game = d["measurements"]["game"]
    lines = [f"[A46] B 0 1 {variant}\n"]
    h = v.mix(2166136261, 1, variant)
    total = calls = 0
    for lane in (1, 2, 4):
        for i, s in enumerate(v.SLOTS[:7]):
            owner = str(s)
            update, weight = (sum(w["owners"][owner][k] for w in game["windows"]) for k in (15, 16))
            count = {1: weight-update, 2: 0 if initial else update, 4: update if initial else 0}[lane]
            if not count:
                continue
            n = 0 if lane == 4 else 3*count
            b = n*(32 if variant else 66496)
            x = [16*lane+2*i+1, game["owners"][owner], count, n, 66496*n, n, b, n, 0, n, b,
                 0 if n else count, count if n else 0]
            total += count
            calls += n
            h = v.mix(h, *x)
            lines.append("[A46] R "+" ".join(map(str, x))+"\n")
    lines.append(f"[A46] E {len(lines)-1} 0 0 {total} {total} {calls} 77 {v.mix(h,77)}\n")
    return v.verify([line.encode() for line in lines], d)


if __name__ == "__main__":
    d = json.loads(Path(sys.argv[1]).read_bytes())
    for initial, expected in [(True, 522805824), (False, 533971776)]:
        result = v.compare(*(fixture(d, x, initial) for x in (0, 1)))
        assert result["logical_difference"] == expected
        print("synthetic endpoints", initial, expected)

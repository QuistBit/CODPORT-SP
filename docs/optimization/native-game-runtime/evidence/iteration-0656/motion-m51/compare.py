"""python -B compare.py DIRECTORY_WITH_FULL_JSON. Read only."""
from pathlib import Path
from hashlib import sha256
import json
import sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
pins = {
    35: "7e88f041afd348b3420913e41aa43ab2813f1d53cb887d3fa4f80e72c86defe0",
    38: "d30488e3cafc013190df064f3c5453ece366f3ebcb7d3a7940e78c0f69677fb6",
    40: "5f1182585972a4d2d1666bb6ff4b4cc1b6c8a8db0c6f1cebd24fa8ccb81f8b2a",
}


def source(n):
    raw = (Path(sys.argv[1]) / f"full{n}.json").read_bytes()
    if sha256(raw).hexdigest() != pins[n]:
        raise ValueError(f"Different input {n}")
    return json.loads(raw)


a, b, c = map(source, pins)
assert a["interval"] == b["interval_sha256"] == c["interval"]
assert a["trace"] == c["trace"] and a["input_sha256"] == pins[38]
assert b["accepted"] and b["course"]["course_complete"] and b["course"]["training"]
assert c["valid_input"] and c["retained_only"] and not c["full_profile_proven"]
assert c["A40"]["complete_emission"] and c["A40"]["game_requests_and_span_match"]
assert c["hz"] == b["timing_G"]["hz"] == 10_000_000
owners = b["course"]["owners"]
assert len(owners) == 7 and set(owners) == set(a["arrivals"]) == set(b["audit"])
data = {}
print("slot 6-7 9-10 12-13 | 15 down1 down2 thirdUpdate 16 17 up 21 22 23 24")
for slot, owner in owners.items():
    route = owner["route"]
    t = {int(k): v[1] for k, v in route.items()}
    assert owner["gen"] == 1 and not owner["faults"]
    assert t == {int(k): v for k, v in a["arrivals"][slot].items()}
    assert all(t[x] < t[y] for x, y in zip(sorted(t), sorted(t)[1:]))
    assert len(owner["dive"]) == 9
    for j, k in enumerate((6, 9, 12)):
        events = owner["dive"][3*j:3*j+3]
        assert [x[1] for x in events] == ["start", "gravity on", "landed"]
        left, right = route[str(k)][0], route[str(k + 1)][0]
        assert left < events[0][0] < events[1][0] < events[2][0] < right
    assert all(t[x] % 50 == 0 for x in t)
    assert owner["ladder"] == [route["22"][0] - 1]
    assert route["21"][0] < owner["ladder"][0]
    audit = b["audit"][slot]
    assert [r["leaf"] for r in audit["down"] + audit["up"]] == [229, 273, 276]
    for r in audit["down"] + audit["up"] + audit["update"]:
        x = b["core"][r["core"] - 1]
        assert (x["slot"], x["tick"], x["method"], x["ordinal"], x["result"]) == (
            int(slot), r["tick"], r["method"], r["leaf"], r["verdict"])
    d, e = (r["tick"] for r in audit["down"])
    u = audit["up"][0]["tick"]
    assert [r["tick"] for r in audit["update"]] == [d, d+700, d+2350, u]
    assert all(r["verdict"] == "goal_only_for_phase" for r in audit["down"] + audit["up"])
    assert all(r["verdict"] == "update_prone" for r in audit["update"])
    assert e == d+1450 and t[15] < d < e < d+2350 < t[16] < t[17] < u < t[21]
    assert (t[16]-t[15], t[17]-t[16]) == (10500, 8450)
    data[slot] = dict(t, down=d, third=d+2350, after=d+2400, up=u)
    print(slot, *(f"{t[i]}-{t[i+1]}" for i in (6, 9, 12)), "|", t[15], d, e,
          d+2350, t[16], t[17], u, *(t[i] for i in (21, 22, 23, 24)))

bins = range(29, 55)
windows = {k: {r["bin"]: r for r in v} for k, v in a["windows"].items()}
complete = set()
for n in bins:
    g = windows["game"][n]
    assert g["ticks"] == [n*2000, n*2000+1950] and g["requests"] == g["done"] == 40
    assert set(g["owners"]) == set(owners)
    missing = set(owners) - set(windows["cgame"][n]["owners"])
    if missing:
        print("CGAME missing", n, sorted(missing))
    else:
        complete.add(n)

rows = c["records"]


def contained(stage, start, end):
    return [r for r in rows[stage] if start <= r["first"] <= r["last"] < end]


def touching(stage, start, end):
    return [r for r in rows[stage] if start <= r["last"] and r["first"] < end]


def value(rr, key="sum_ticks"):
    return sum(x[key] for x in rr)


offsets = {"motion": 0, "course": 0, "pose": 0, "game": 50,
           "locomotion_kernel": 50, "sweep": 200, "floor": 200}
print("span maxStart minEnd complete2s motion250 kernel250 sweep250")
for name in list(a["spans"]) + ["6-7", "9-10", "12-13", "21-22", "23-24",
                                 "down-third", "after-16", "after-17", "after-up", "17-up", "up-21"]:
    x, y = (int(k) if k.isdigit() else k for k in name.split("-"))
    start = max(t[x] for t in data.values())
    end = min(t[y] for t in data.values())
    grid = [n for n in bins if start <= 2000*n and 2000*(n+1) <= end]
    if name in a["spans"]:
        check = a["spans"][name]
        assert check["common_ticks"] == ([start, end] if start < end else None)
        assert grid == check["common_bins"]
        assert sorted(set(grid) & complete) == check["eligible_bins"]
    print(name, start, end, grid if start < end else "empty",
          *(len(contained(stage, start, end)) for stage in ("motion", "locomotion_kernel", "sweep")))

for stage, offset in offsets.items():
    rr = touching(stage, 58000, 110000)
    assert all(r["first"] % 250 == offset and r["hz"] == c["hz"] for r in rr)
    assert all(v["first"]-u["first"] == 250 for u, v in zip(rr, rr[1:]))
    assert all(r["last"]-r["first"] == 200 for r in contained(stage, 58000, 110000))
    for n in bins:
        inner = contained(stage, 2000*n, 2000*(n+1))
        ref = c["by_bin"][str(n)]["contained"][stage]
        assert len(inner) == ref["records"] == (7 if offset else 8)
        assert all(value(inner, k) == ref[k] for k in ("calls", "sum_ticks", "failed"))
    print(stage, "offset", offset, "actors", sorted({r["actors"] for r in rr if "actors" in r}))

for stage in ("ladder_trace", "ladder_up", "ladder_down"):
    rr = rows[stage]
    assert all(v["first"]-u["first"] == 250 for u, v in zip(rr, rr[1:]))
    print(stage, "calls bins 48..53", [value(contained(stage,n*2000,n*2000+2000),"calls") for n in range(48,54)])
    print(stage, rr[0]["first"], rr[-1]["last"], len(rr), value(rr, "calls"),
          value(rr), "complete2s", [n for n in bins if len(contained(stage, n*2000, n*2000+2000)) == 8])
assert value(rows["ladder_trace"], "calls") == sum(value(rows[k], "calls") for k in ("ladder_up", "ladder_down"))
print("floor failures retained", value(rows["floor"], "failed"))
for n in bins:
    lo, hi = n*2000, n*2000+2000
    bounds = [value(fn("floor", lo, hi), "failed") for fn in (contained, touching)]
    if bounds[1]:
        print("floor bin", n, *bounds)
print("merged windows, stage, contained records, touching records, calls and QPC ticks bounds")
for lo, hi in [(64000,66000), (76000,86000), (92000,94000)]:
    for stage in ("motion", "locomotion_kernel", "sweep", "floor", "game"):
        inside, outer = contained(stage, lo, hi), touching(stage, lo, hi)
        assert all(r["sum_ticks"] >= 0 for r in outer)
        print(lo, hi, stage, len(inside), len(outer), value(inside,"calls"), value(outer,"calls"),
              value(inside), value(outer))

for stage, offset in offsets.items():
    separate = sum(len(contained(stage,n*2000,n*2000+2000)) for n in range(38,43))
    merged = len(contained(stage,76000,86000))
    assert (separate,merged) == ((35,39) if offset else (40,40))
    print("separate vs merged", stage, separate, merged)
assert not c["aligned"]
assert all(not x["aligned_frame_counts"] for x in c["by_bin"].values())
assert not any(r["failed"] for k,rr in rows.items() if k != "floor" for r in rr)
print("down offsets", sorted({t["down"] % 250 for t in data.values()}))
print("checks passed")

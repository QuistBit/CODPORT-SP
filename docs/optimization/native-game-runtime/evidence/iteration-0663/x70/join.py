"""Read the two retained E0660 Training intervals, no binaries or game needed."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import re
import subprocess

if not __debug__:
    raise RuntimeError("run without -O")

PINS = {
    "baseline": "07e671c96989dd59f3fa1e2dbf8c4f50e754294e28ff62a59ccb11d9dcf83f14",
    "candidate": "517c11b4cdf92a5d9196da9c3611bb53305296be09b4748ace6b67f09d2dccdf",
}
SLOTS = [141, *range(220, 226)]
CLIPS = (229, 273, 276)
LEGS = (254, 255, 281, 282, 283, 284)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def meta(data):
    return dict(bytes=len(data), sha256=sha(data))


def mix(words):
    h = 2166136261
    for word in words:
        h = ((h ^ word) * 16777619) & 0xffffffff
    return h


def number(word):
    return struct.unpack("<f", struct.pack("<I", word))[0]


def capture(raw, tag):
    lines = [b.split(tag)[1].split() for b in raw.splitlines() if tag in b]
    assert lines[0] == [b"B", b"0", b"1"]
    out = {}
    assert len(lines) % 4 == 2
    for p in range(1, len(lines)-1, 4):
        row = []
        for i, t in enumerate(lines[p:p+4]):
            assert t[0] == b"R" and list(map(int, t[1:3])) == [len(out)+1, i]
            assert len(t) == (56 if i == 3 else 58)
            part = [int(x, 16) for x in t[3:]]
            assert not i or part[:7] == row[:7]
            row.extend(part[7:] if i else part)
        key = tuple(row[:3])
        assert key not in out and row[6] > 0 and mix(row[7:]) == row[5]
        out[key] = row
    assert lines[-1][:3] == [b"E", b"0", b"1"]
    assert list(map(int, lines[-1][3:])) == [len(out), 0, mix(x for r in out.values() for x in r)]
    return out


def load(root, side):
    def get(name):
        return (root/side/(name+".json")).read_bytes()

    assert sha(get("ENTRY")) == PINS[side]
    entry = json.loads(get("ENTRY"))
    receipt = entry["private_hashes"]
    trial = "e0660-training-" + side
    assert json.loads(get("PAIR"))["trial"] == trial
    raw = (root.parents[1]/"native-campaign-runtime"/trial/"profile/main/console.log").read_bytes()
    assert meta(raw) == receipt["console.log"] == json.loads(get("INTERVAL"))
    for name in ("38", "link"):
        for prefix in ("read", "full"):
            assert meta(get(prefix+name)) == receipt[prefix+name+".json"]
        ticket = json.loads(get("read"+name))
        assert not ticket["exit_code"] and ticket["output"] == meta(get("full"+name))
        assert ticket["inputs"]["console.log"] == meta(raw)
    assert ticket["inputs"]["full38.json"] == meta(get("full38"))
    f, l = json.loads(get("full38")), json.loads(get("fulllink"))
    assert f["accepted"] and l["accepted"] and l["complete_windows"]
    assert f["interval_sha256"] == l["interval"] == sha(raw)
    assert l["input_sha256"] == sha(get("full38"))
    s, c = capture(raw, b"[A38S]"), capture(raw, b"[A38C]")
    a = f["A38"]
    assert a["epoch"] == [0, 1] and len(s) == a["server"] == 560
    assert len(c) == a["client"] and sum(r[6] for r in c.values()) == a["client_visits"]
    diff = []
    for key, row in c.items():
        prev = s[key]
        assert prev[:5] == row[:5]
        if prev[7:] != row[7:]:
            assert [(i, u, v) for i, (u, v) in enumerate(zip(prev[7:], row[7:]))
                    if u != v] == [(186, 0x80000000, 0)]
            diff.append(dict(slot=key[0], gen=key[1], tick=key[2], indices=[186],
                             raw_hashes=[prev[5], row[5]]))
    assert diff == a["changed_keys"] and not entry["measures"]["duplicates"]
    print(side, sha(raw), len(s), len(c), len(diff), "full_chain", entry["full_chain"])
    return entry["measures"], f, l, s, c


def unpack(row):
    w = row[7:]
    count = int(number(w[180]))
    assert 0 < count <= 60 and count == number(w[180])
    nodes = {int(number(w[120+i])): (w[60+i], w[i]) for i in range(count)}
    assert len(nodes) == count
    for parent in (281, 283):
        assert (parent in nodes) == (parent+1 in nodes)
        if parent in nodes:
            assert nodes[parent+1] == (0, 0x3f800000) and 254 in nodes
            assert 0 < number(nodes[parent][1]) <= 1
    return nodes


def profile():
    rev = "21261380a0a5f9ffd073d6816bad47887ae8cafd"
    path = "src/qcommon/cod1_actor_source_pose_profile14.h"
    text = subprocess.check_output(["git", "show", rev+":"+path]).decode()
    tree = [tuple(map(int, x)) for x in re.findall(r"\{(\d+),(\d+),(-?\d+)\}", text)]
    def items(tag):
        return text.split("c1asp14"+tag+"[C1ASP14_RESOURCES]={")[1].split("}")[0]
    ordinals = list(map(int, re.findall("[0-9]+", items("Source"))))
    names = re.findall('"([^"]+)"', items("Name"))
    assert len(tree) == 2078 and len(names) == len(ordinals) == 263
    for i, ancestry in [(229, [75]), (273, [255, 254]), (276, [255, 254]),
                        (282, [281, 254]), (284, [283, 254])]:
        assert tree[i][2] == ordinals.index(i)
        print(i, names[tree[i][2]], ancestry+[5, 4, 0])
        for parent in ancestry+[5, 4, 0]:
            assert tree[i][0] == parent
            i = parent


def owner(side, slot, m, f, l, s, c, nodes, expected):
    k = str(slot)
    measures, trace, detail = m["owners"][k], l["owners"][k], f["pairs"][k]
    chains = trace["chains"]
    assert not trace["repeated_entries"] and len(chains) == len(measures["commands"]) == 7
    assert [a["method"] for a in chains] == [9, 12, 9, 12, 9, 9, 12]
    assert [a["leaf"] for a in chains] == [282, 229, 282, 273, 282, 282, 276]
    assert [a["site"][2] for a in chains] == [1062, 1186, 1233, 1186, 982, 895, 1186]
    assert [a["runtime_task"] == chains[1]["runtime_task"] for a in chains] == [1, 1, 0, 1, 1, 1, 1]
    ticks = [a["tick"] for a in chains]
    first = ticks[0]
    assert [t-first for t in ticks[:5]] == [0, 0, 700, 1450, 2350] and ticks[5] == ticks[6]
    wake = chains[3]["wake"]
    assert wake["task"] == chains[3]["runtime_task"][2:]
    assert wake["ordinal"] == 229 and wake["slot"] == slot
    assert measures["wake_rows"][1] == [wake["note"], ticks[3], 229, *chains[3]["runtime_task"], ticks[3], slot]
    assert wake["note"] < chains[3]["seq"]
    assert chains[3]["pending"] == dict(begin=0, step=1, resume=0, same_ordinal_drain=0)
    hist = {p["tick"]: p for p in trace["projection_history"]}
    assert len(hist) == len(trace["projection_history"]) == 80
    assert set(hist) == {t for who, gen, t in s if (who, gen) == (slot, 1)}
    for t, p in hist.items():
        key = slot, 1, t
        assert p["config"] == s[key][3] and s[key][6] == 1
        assert sum(v["submissions"] for v in p["views"]) == (c[key][6] if key in c else 0)
        assert all(v["snapshot"] == t for v in p["views"])
        assert {int(n): (b["phase_bits"], b["weight_bits"]) for n, b in p["active"].items()} == {
            n: nodes[key][n] for n in CLIPS if n in nodes[key]}
    assert [t for t, p in hist.items() if len(p["active"]) > 1] == [ticks[3]]
    assert len(detail["updates"]) == 4 and len(detail["transitions"]) == 3
    overlap = ticks[3]
    assert set(hist[overlap]["active"]) == {"229", "273"}
    assert nodes[slot, 1, overlap][229] == (0x3f800000, 0x3f800000)
    assert nodes[slot, 1, overlap][273] == (1031127696, 981668463)
    assert all(nodes[slot, 1, overlap][n][1] == 0x3f800000 for n in (254, 255))
    for t in hist:
        packed = nodes[slot, 1, t]
        if 281 in packed:
            assert 276 in packed and t > ticks[6]
        if 283 in packed:
            assert 273 in packed and t > overlap
    offsets = []
    for n in (283, 281):
        start = overlap if n == 283 else ticks[6]
        offsets.append(min((t-start for t in hist if n in nodes[slot, 1, t]), default="-"))
    others = []
    for v in hist[overlap]["views"]:
        if v["role"] == 2:
            other = slot, 1, v["other"]
            assert other in c and v["other"] > overlap
            others = [v["other"]-overlap, int(283 in nodes[other])]
    rows = []
    for a, cmd in zip(chains, measures["commands"]):
        t, n, seq = a["tick"], a["leaf"], a["seq"]
        assert (a["slot"], a["gen"], a["publish"]) == (slot, 1, t)
        assert t == a["logical"]+950 and a["frame"]*50 == t-200
        assert cmd == [seq, t, a["frame"], a["logical"], a["method"], n, *a["site"][:3],
                       a["site"][3] >> 8, a["bucket"], a["core"], a["core_path"], a["verdict"]]
        key = slot, 1, t
        if n == 282:
            u, = [v for v in detail["updates"] if v["seq"] == seq]
            assert all(a[b] == u[b] for b in ("slot", "gen", "tick", "frame", "logical", "site", "core"))
            assert u["task"] == a["runtime_task"] and [v["ordinal"] for v in u["leaves"]] == [282, 284]
            for v in u["leaves"]:
                assert v["leaf_handle"]["status"] == "unverified"
                assert v["effect"] == "held" and not v["reset_target"] and not v["leaf_zero_edge"]
                assert v["clock_matches_commit"] and not v["core_advanced_before_set"]
        else:
            u, = [v for v in detail["transitions"] if v["seq"] == seq]
            assert all(a[b] == u[b] for b in ("method", "tick", "frame", "core", "verdict"))
            assert (u["ordinal"], u["force"], u["hits"], u["route"], u["published"]) == (n, 0, 0, 0, t)
            assert a["verdict"] == "goal_only_for_phase" and u["phase_weight_bits"] == list(nodes[key][n])
            samples = [[z-t, *nodes[slot, 1, z][n]] for z in hist if n in nodes[slot, 1, z]]
            assert [v[0] for v in samples] == list(range(0, len(samples)*50, 50))
            phases = [number(v[1]) for v in samples]
            assert 0 < phases[0] and phases[-1] == 1 and all(x < y for x, y in zip(phases, phases[1:]))
            digest = sha(json.dumps(samples, separators=(",", ":")).encode())
            assert expected["normalized"][str(n)] == dict(samples=len(samples), relative_phase_weight=digest)
            if key not in c:
                assert (slot, 1, t+50) in c
        roles = ".".join(str(v["role"])+"@"+str(v["frames"][0]) for v in hist.get(t, {}).get("views", []))
        def weight(i):
            if key not in nodes:
                return "NA"
            return format(number(nodes[key][i][1]), ".9g") if i in nodes[key] else "-"
        rows.append([side, slot, 1, *a["runtime_task"], a["logical"], t, a["frame"], seq, a["core"],
                     a["site"][2], a["method"], "282+284" if n == 282 else n, wake["note"] if n == 273 else "",
                     roles or "-", *map(weight, (229, 273, 276, 254, 255, 281, 283)),
                     *(offsets+(others or ["-", "-"]) if n == 273 else ["-"]*4)])
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    profile()
    pres = (args.root/"PRESENTATION.json").read_bytes()
    assert sha(pres) == "83a22776290a7a246559558b69e5c6815df783019d6c61b0bb7d3d783f3b2a01"
    rows = []
    curves = {}
    for side in PINS:
        m, f, l, s, c = load(args.root, side)
        nodes = {key: unpack(row) for key, row in s.items()}
        print({n: sum(n in v for v in nodes.values()) for n in CLIPS + LEGS})
        for slot in SLOTS:
            target, = [o for o in json.loads(pres)[side]["owners"] if (o["slot"], o["gen"]) == (slot, 1)]
            assert curves.setdefault(slot, target["normalized"]) == target["normalized"]
            rows.extend(owner(side, slot, m, f, l, s, c, nodes, target))
    table = "side,slot,gen,task0,task1,task2,task3,logical,game,frame,seq,core,line,method,target,wake229,roles_at_frame,w229,w273,w276,w254,w255,w281,w283,first283_from273,first281_from276,role2_delta,role2_next283\n"
    table += "".join(",".join(map(str, r))+"\n" for r in rows)
    path = Path(__file__).with_name("events.csv")
    if args.record:
        path.write_bytes(table.encode())
    assert path.read_text("utf8") == table
    print(len(rows), "commands", sha(table.encode()))

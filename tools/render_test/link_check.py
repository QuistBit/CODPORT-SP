"""Verify the real tag link, frame update and release for a truck/crate pair."""
import math


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def matrix(row):
    x = list(map(float, row["matrix"].split(",")))
    require(len(x) == 12 and all(map(math.isfinite, x)), "invalid-matrix")
    # Rows are the three rotated unit axes, then the world position.
    for i in range(3):
        for j in range(3):
            dot = sum(x[3*i+k]*x[3*j+k] for k in range(3))
            require(abs(dot-int(i == j)) < .002, "invalid-axis")
    return x


def close(a, b):
    return all(abs(a[i]-b[i]) <= (.0011 if i < 9 else .021) for i in range(12))


def to_world(local, tag):
    return [sum(local[3*i+k]*tag[3*k+j] for k in range(3))+(tag[9+j] if i == 3 else 0)
            for i in range(4) for j in range(3)]


def verify(shot, events, rows):
    """Match the two GAME allocations and independently check the rigid transform."""
    mode = shot.anim[5:]
    release = shot.ms >= 3000
    order = ["attach", "follow"] + (["before", "after", "hold"] if release else [])
    kinds = {"attach": {"tag", "local"}, "follow": {"tag", "expected", "world"},
             "before": {"world"}, "after": {"world"}, "hold": {"tag", "expected", "world"}}
    visits = []
    for e in events:
        if e["stage"] not in ("link", "link_matrix"):
            continue
        require(e["zone"] == "E" and e["mode"] == mode and int(e["time"]) == shot.ms, "mixed-sample")
        phase = e["phase"]
        if e["stage"] == "link":
            require(e.get("ok") == "1", e.get("reason", "failed"))
            require(phase in order and e["page"] == "-1", "unexpected-phase")
            require(int(e["attached"]) == int(phase not in ("after", "hold")), "wrong-state")
            sample = 0 if phase == "attach" else min(shot.ms, 6000 if phase == "hold" else 3000)
            require(int(e["sample"]) == sample, "sample-time")
            visits.append(dict(e, matrices={}))
        else:
            require(visits and all(e[k] == visits[-1][k] for k in ("phase", "tick", "sample")),
                    "orphan-matrix")
            require(e["kind"] not in visits[-1]["matrices"], "duplicate-matrix")
            visits[-1]["matrices"][e["kind"]] = matrix(e)
    require(len(visits) >= len(order) and [v["phase"] for v in visits[:len(order)]] == order and
            all(v["phase"] == order[-1] for v in visits[len(order):]), "missing-transition")
    start = visits[0]
    parent, child = start["parent"], start["child"]
    require(parent != child and min(int(start[k]) for k in ("pgen", "cgen", "parent", "child")) > 0
            and start["tag"] == "tag_driver" and int(start["bone"]) >= 0, "missing-owner")
    previous = int(start["tick"])
    for visit in visits:
        require(all(start[k] == visit[k] for k in ("parent", "child", "pgen", "cgen", "tag", "bone")),
                "stale-owner")
        require(int(visit["tick"]) >= previous, "backwards-tick")
        previous = int(visit["tick"])
        phase, m = visit["phase"], visit["matrices"]
        require(m.keys() == kinds[phase], "missing-matrix")
        if phase in ("follow", "hold"):
            require(close(m["expected"], m["world"]), "pose-mismatch")
        if phase == "follow":
            require(close(to_world(start["matrices"]["local"], m["tag"]), m["world"]),
                    "offset-mismatch")
        if phase in ("before", "after", "hold"):
            require(visits[1]["tick"] != visit["tick"] and
                    visits[1]["matrices"]["world"] == m["world"], "release-mismatch")
    require([r["case"] for r in rows] == ["E/-1/0", "E/-1/1"], "missing-pair")
    for role, e, r in zip(("parent", "child"), (parent, child), rows):
        g = r.get("game") or {}
        bound = role == "child" and not release
        require(g.get("ent") == e and g.get("class") == "script_model" and
                g.get("parent") == (parent if bound else "-1") and
                g.get("tag") == (start["tag"] if bound else "-") and
                g.get("time") == str(shot.ms), "subject-mismatch")
        require(g.get("visible") == "1" and g.get("linked") == "1", "hidden-subject")
        if role == "child":
            origin = list(map(float, g["xyz"].split(",")))
            world = visits[-1]["matrices"]["world"]
            require(len(origin) == 3 and all(abs(origin[i]-world[9+i]) <= .051 for i in range(3)),
                    "wrong-origin")
    return visits


def observe(shot, events, rows, errors):
    try:
        visits = verify(shot, events, rows)
    except (ValueError, KeyError, TypeError) as error:
        reason = "link/" + str(error)
        errors.append(dict(shot=shot.label, reason=reason))
        for row in rows:
            row["flags"].append(reason)
            row["outcome"] = "unavailable"
    else:
        for index, row in enumerate(rows):
            row.update(kind="xmodel", mode="script_model",
                       link_state={"role": ("parent", "child")[index], "visits": visits})

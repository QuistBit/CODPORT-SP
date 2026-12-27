"""Check the real spawnVehicle and seat visit, separately from image review."""
from link_check import close, matrix, require, to_world

TRUCK = "germanfordtruck"
BODY = "xmodel/vehicle_german_truck"
RIDER = "xmodel/character_german_wehrmacta"
DRIVE = "germantruck_driver_drive_loop"


def verify(shot, events, rows):
    """Match the spawned allocation and check local * tag against the seated DObj."""
    require(shot.anim.lower() == "vehicle/" + TRUCK, "unknown-definition")
    history = []
    for e in events:
        if e["stage"] == "vehicle":
            require(e.get("ok") == "1", e.get("reason", "failed"))
            phase = e["phase"]
            require(e["zone"] == "E" and e["page"] == "-1" and
                    e["definition"].lower() == TRUCK and int(e["time"]) == shot.ms, "mixed-sample")
            require(int(e["tick"]) >= 0 and
                    (not history or int(e["tick"]) >= int(history[-1]["tick"])), "backwards-tick")
            if not history:
                require(phase == "spawn" and e["attached"] == "0" and
                        int(e["parent"]) > 0 and int(e["pgen"]) > 0, "missing-spawn")
            else:
                require(phase in ("seat", "ready") and e["attached"] == "1" and
                        e["settled"] == str(int(phase == "ready")), "wrong-phase")
                require(e["parent"] == history[0]["parent"] and e["pgen"] == history[0]["pgen"] and
                        e["child"] != e["parent"] and int(e["child"]) > 0 and int(e["cgen"]) > 0,
                        "stale-owner")
                require(e["tag"] == "tag_driver" and int(e["bone"]) >= 0, "missing-driver-tag")
                if len(history) > 1:
                    require(all(e[k] == history[1][k] for k in ("child", "cgen", "bone")),
                            "stale-driver")
                    require(history[-1]["phase"] != "ready" or phase == "ready", "lost-ground")
            history.append(dict(e, matrices={}))
        elif e["stage"] == "vehicle_matrix":
            require(history and history[-1]["phase"] == "ready" and all(
                    e[k] == history[-1][k] for k in ("zone", "phase", "time", "tick")), "stale-matrix")
            m = history[-1]["matrices"]
            require(e["kind"] not in m, "duplicate-matrix")
            m[e["kind"]] = matrix(e)
    require(history and history[-1]["phase"] == "ready", "not-settled")
    require(history[1]["phase"] == "seat" and int(history[-1]["tick"]) > int(history[0]["tick"]),
            "no-physics-step")
    for record in history:
        if record["phase"] == "ready":
            m = record["matrices"]
            require(m.keys() == {"tag", "local", "world"}, "missing-matrix")
            require(close(to_world(m["local"], m["tag"]), m["world"]), "driver-pose")
    pair = history[-1]
    require([r["case"] for r in rows] == ["E/-1/0", "E/-1/1"], "missing-pair")
    for i, row in enumerate(rows):
        g = row.get("game") or {}
        require(g.get("ent") == pair["child" if i else "parent"] and
                g.get("class") == ("script_model" if i else "script_vehicle") and
                g.get("name", "").lower() == (RIDER if i else BODY) and
                g.get("parent") == (pair["parent"] if i else "-1") and
                g.get("tag") == (pair["tag"] if i else "-") and
                g.get("anim") == (DRIVE if i else "-") and
                g.get("time") == str(shot.ms) and int(g["model"]) > 0, "subject-mismatch")
        require(g.get("visible") == "1" and g.get("linked") == "1", "hidden-subject")
        if i:
            origin = list(map(float, g["xyz"].split(",")))
            world = pair["matrices"]["world"]
            require(len(origin) == 3 and all(abs(origin[j]-world[9+j]) <= .051 for j in range(3)),
                    "wrong-origin")
    return history


def observe(shot, events, rows, errors):
    try:
        history = verify(shot, events, rows)
    except (ValueError, KeyError, TypeError) as error:
        reason = "vehicle/" + str(error)
        errors.append(dict(shot=shot.label, reason=reason))
        for row in rows:
            row["flags"].append(reason)
            row["outcome"] = "unavailable"
    else:
        for index, row in enumerate(rows):
            row.update(kind="xmodel", mode="rig" if index else "vehicle",
                       vehicle_role="driver" if index else "body", vehicle_visits=history)

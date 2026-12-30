#!/usr/bin/env python3
"""Read local SP script presentation diagnostics. No visual grades are inferred."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

if __package__:
    from . import runtime_log as runtime
else:
    import runtime_log as runtime


INTEGER = re.compile(r"-?[0-9]{1,10}")
PAIR = re.compile(r"[0-9]{1,10}\.[0-9]{1,10}")
NAME = re.compile(runtime.NAME)
POSITION = re.compile(r"-?[0-9]{1,12}\.[0-9]{3}(?:,-?[0-9]{1,12}\.[0-9]{3}){2}")
LEVELS = re.compile(r"-|-?[0-9]{1,3}(?:,-?[0-9]{1,3}){0,7}")
SUBMITTED = {"model", "pose", "vehicle-body"}
CLIENT = SUBMITTED | {"hidden", "model-index", "no-handle", "pose-read", "pose-parts",
                      "pose-registration", "pose-sample", "pose-matrices", "pose-submit"}
SNAPSHOT = {"plain", "invalid-pose", "pose"}
PREFIX = "[script_render] "
RENDER = "[render_test] stage=renderer "


def number(row, field, low=0, high=2147483647):
    text = row[field]
    if not INTEGER.fullmatch(text) or not low <= int(text) <= high:
        raise ValueError(field)
    return int(text)


def words(line):
    row = {}
    for value in line.split():
        key, sep, text = value.partition("=")
        if not sep or key in row or not text:
            raise ValueError(key)
        row[key] = text
    return row


def asset(name):
    if name != "-" and not (NAME.fullmatch(name) and runtime.valid(name)):
        raise ValueError("name")
    return name.lower()


def identity(row):
    density = number(row, "density", 678, 679)
    gen = number(row, "gen", high=4294967295)
    epoch, lease = row["epoch"], row["lease"]
    for field in (epoch, lease):
        if not PAIR.fullmatch(field) or any(int(v) > 4294967295 for v in field.split(".")):
            raise ValueError("stamp")
    path = asset(row["path"])
    if path != "-" and not path.startswith("xmodel/"):
        raise ValueError("path")
    return density, number(row, "model", -2147483648), path, gen, epoch, lease


def script(row, stage):
    route = row["route"]
    if route not in (SNAPSHOT if stage == "snapshot" else CLIENT):
        raise ValueError("route")
    item = {
        "tick": number(row, "tick"), "route": route, "hidden": number(row, "hidden", 0, 1),
        "parts": number(row, "parts", 0, 8), "nodes": number(row, "nodes", 0, 32),
        "clip": asset(row["clip"]),
    }
    for field in ("xyz", "angles"):
        if not POSITION.fullmatch(row[field]):
            raise ValueError(field)
        item[field] = [float(v) for v in row[field].split(",")]
    if stage == "snapshot":
        item.update(sequence=number(row, "seq"), index=number(row, "index", 0, 1023),
                    clusters=number(row, "clusters", -1, 1024))
    else:
        item.update(handle=number(row, "handle"), submitted=number(row, "submitted", 0, 1))
        if bool(item["submitted"]) != (route in SUBMITTED):
            raise ValueError("submission")
    return item


def report(lines):
    session, level, skipped, unrelated = 0, "", 0, 0
    peak = {}
    objects = {}
    latest = {}
    for lineno, raw in enumerate(lines, 1):
        line = runtime.CHANGE.sub("", raw.rstrip("\r\n"))
        if line == runtime.START or "\0" in line or runtime.END.match(line):
            session += 1
            level = ""
            latest.clear()
            continue
        name = runtime.SERVER.fullmatch(line) or runtime.BSP.fullmatch(line) or runtime.TICK.match(line)
        if name:
            current = name[1].lower()
            if level and current != level:
                session += 1
                latest.clear()
            level = current
            continue
        if not line.startswith((PREFIX, RENDER)):
            continue
        try:
            render = line.startswith(RENDER)
            row = words(line[len("[render_test] ") if render else len(PREFIX):])
            stage = row["stage"]
            serial = number(row, "serial", 1, 999999)
            tick = number(row, "tick")
            batch = session, level, serial
            if stage == "packet" and not render:
                count = number(row, "entities", 0, 1024)
                high = number(row, "peak", count, 1024)
                seq = number(row, "seq")
                size = number(row, "bytes", 0, 16777216)
                slot = peak.setdefault(batch, {"session": session, "map": level, "serial": serial,
                                              "peak": 0, "max_reported_bytes": 0, "reports": 0})
                slot["reports"] += 1
                if high > slot["peak"]:
                    slot.update(peak=high, first_peak_tick=tick, first_peak_sequence=seq)
                slot["max_reported_bytes"] = max(slot["max_reported_bytes"], size)
                continue
            ent = number(row, "ent", 1, 1022)
            owner = batch + (ent,)
            if render:
                # The renderer reports no generation or epoch. Retain the
                # association separately, limited by handle, order and time.
                prior = latest.get(owner)
                handle = number(row, "handle", 1)
                if not prior or prior[1] != handle or abs(tick - prior[2]) > 200:
                    unrelated += 1
                    continue
                route = row["route"]
                if not re.fullmatch(r"[a-z0-9_-]{1,42}", route) or not LEVELS.fullmatch(row["levels"]):
                    raise ValueError("renderer")
                prior[0]["renderer_candidates"].append({
                    "tick": tick, "line": lineno, "handle": handle, "route": route,
                    "levels": row["levels"], "lod": number(row, "lod", -1),
                    "material": number(row, "material", -1), "default": number(row, "default", -1, 1),
                    "shader": asset(row["shader"]),
                })
                continue
            if stage not in ("snapshot", "client"):
                raise ValueError("stage")
            if stage == "client":
                latest.pop(owner, None)
            item = script(row, stage)
            density, model, path, gen, epoch, lease = ident = identity(row)
            if item["route"] == "pose" and (not item["nodes"] or not item["parts"] or
                                           not gen or epoch == "0.0" or lease == "0.0"):
                raise ValueError("pose")
            if stage == "snapshot" and owner in latest and latest[owner][3] != ident:
                latest.pop(owner)
            record = objects.setdefault(owner + ident, {
                "session": session, "map": level, "serial": serial, "entity": ent, "model": model,
                "kind": "script_vehicle" if density == 679 else "script_model",
                "path": path, "generation": gen, "epoch": epoch, "lease": lease,
                "snapshot": [], "client": [], "renderer_candidates": [], "status": "NOT_TESTED",
            })
            item["line"] = lineno
            record[stage].append(item)
            if stage == "client" and item["submitted"] and item["handle"]:
                latest[owner] = record, item["handle"], tick, ident
        except (ValueError, KeyError):
            skipped += 1
            latest.clear()
    stats = Counter()
    for obj in objects.values():
        for key in ("snapshot", "client", "renderer_candidates"):
            stats[key] += len(obj[key])
        warnings = obj["observations"] = []
        if not obj["snapshot"]:
            warnings.append("snapshot-unobserved")
        if not obj["client"]:
            warnings.append("client-unobserved")
        if any(s["clusters"] == 0 for s in obj["snapshot"]):
            warnings.append("outside-clusters")
        if any(s["index"] >= 256 for s in obj["snapshot"]):
            warnings.append("outside-first-256")
        if any(not s["submitted"] for s in obj["client"]):
            warnings.append("client-not-submitted")
        if obj["client"] and not obj["renderer_candidates"]:
            warnings.append("renderer-unmatched")
        if any(s["default"] == 1 for s in obj["renderer_candidates"]):
            warnings.append("default-shader")
        stats.update(warnings)
    return {
        "schema": "codport-script-render-v1", "packets": list(peak.values()),
        "rejected_lines": skipped, "unassociated_renderer_lines": unrelated,
        "counts": dict(stats), "objects": list(objects.values()),
        "scope": "Throttled observations. Renderer candidates share an entity and handle within 200 ms. "
                 "They lack generation data. Unmarked script models may also lack generations. "
                 "A missing record cannot prove absence. No pixel or original-game comparison.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.suffix.lower() != ".json":
        parser.error("--out must name a new JSON file")
    with args.log.open("rb") as stream:
        result = report(runtime.log_lines(stream))
    if not result["packets"] and not result["objects"]:
        parser.error("no SP script trace found, set rt_trace 3 and a positive rt_serial before spmap")
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")
    print("objects", len(result["objects"]), "rejected", result["rejected_lines"], result["counts"])


if __name__ == "__main__":
    main()

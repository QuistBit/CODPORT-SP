"""Capture live render_test interactions and check native state independently of visual review."""
import argparse
import os
from pathlib import Path
import sys
import zipfile

import catalog
import inventory
import fx_clock_trace
from evidence import events, measure, digest
import run

MODES = {
    "pickup": (1, "D", "weapon", "kar98k",
               ("d_world", "d_hint", "d_player", "d_taken", "d_ammo", "d_ammoafter")),
    "clock": (2, "G", "fx", "explosions/pathfinder_explosion",
              ("g_hold1", "g_hold2", "g_resume", "g_time1", "g_time2", "g_time3")),
}


def subjects(cases, mode, names):
    _, zone, kind, default, _ = MODES[mode]
    lookup = {}
    for entry in cases.values():
        if entry.zone == zone and entry.kind == kind and not entry.name.startswith("mp/"):
            lookup.setdefault(entry.name.lower(), []).append(entry)
    seen = set()
    for name in names or [default]:
        rows = lookup.get(name.lower(), [])
        if len(rows) != 1 or name.lower() in seen or not catalog.safe(name):
            raise ValueError(f"expected a unique SP {kind} name from the installed catalog: {name}")
        seen.add(name.lower())
        yield rows[0]


def weapon_rules(game):
    """The same mounted SP definitions as the catalog. No archive extraction."""
    rules = {}
    for path in inventory.pack_paths(game, None):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                key = inventory.path_key(info.orig_filename)
                if not key.startswith("weapons/sp/") or key.count("/") != 2 or info.is_dir():
                    continue
                if not 0 < info.file_size < 8202:
                    raise ValueError(f"unexpected weapon definition size for {key}")
                fields = archive.read(info).decode("latin1").strip().split("\\")
                if fields[0] != "WEAPONFILE":
                    raise ValueError(f"invalid weapon definition {key}")
                data = dict(zip(fields[1::2], fields[2::2]))
                name = key.split("/")[-1]
                rules.pop(name, None)
                if not {"handModel", "gunModel"} <= data.keys():
                    continue
                rules[name] = dict(slot=data.get("weaponSlot"), classname=data.get("radiantName", ""),
                                   clip=int(data["clipSize"]), reserve=int(data["maxAmmo"]),
                                   clip_only=data.get("clipOnly") == "1",
                                   shared=int(data.get("sharedAmmoCap") or 0))
    return rules


def verify_rules(entry, rule):
    # This range starts empty and has exactly one weapon family. A shared
    # cap therefore has no hidden contribution from another owned slot.
    world, _, _, taken, ammo, after = entry["shots"]
    issues = entry["errors"]
    for shot in (world, ammo):
        stamped = shot.get("landing")
        if stamped and stamped["class"] != rule["classname"]:
            issues.append("wrong-class:"+shot["label"])
    if rule["slot"] != "grenade" and (taken["held"] != taken["wp"] or taken["select"] != taken["wp"]):
        issues.append("selected-other-weapon")
    limit = rule["clip"] if rule["clip_only"] else rule["reserve"]
    if rule["shared"]:
        limit = min(limit, rule["shared"])
    maximum = limit if rule["clip_only"] else rule["clip"] + limit
    if "landing" in ammo:
        supply = int(ammo["landing"]["clip"]) + int(ammo["landing"]["reserve"])
        initial = ammo["clip"] + ammo["reserve"]
        if initial > maximum or after.get("received") != min(maximum-initial, supply):
            issues.append("ammo-limit")
        if initial == maximum and "second-item-retained-check-capacity" in entry["warnings"]:
            entry["warnings"].remove("second-item-retained-check-capacity")
            after["retained_at_capacity"] = True
    if rule["clip_only"] and (taken["reserve"] or after["reserve"]):
        issues.append("unexpected-reserve")
    entry["rule"] = rule
    entry["complete"] = not issues


def check_clock(row, log, shots, errors):
    first, second, resumed, a, b, replay = shots
    if ([s["fx"] for s in shots] != [1, 1, 0, 2, 2, 2] or
            [s["fixed"] for s in shots] != [1, 1, 0, 1, 1, 1] or
            any(s["camera"] != 1 or s["serial"] != first["serial"] for s in shots)):
        errors.append("clock-or-view-changed")
    if (second["tick"]-first["tick"] < 850 or second["time"] != first["time"] or
            first["image"]["sha256"] != second["image"]["sha256"]):
        errors.append("live-hold-drift")
    if resumed["time"] <= second["time"]:
        errors.append("live-clock-not-resumed")
    if (a["time"], b["time"], replay["time"]) != (100, 850, 100):
        errors.append("seek-time")
    if a["image"]["sha256"] != replay["image"]["sha256"]:
        errors.append("seek-drift")
    lo = resumed["line"]
    for s in (a, b, replay):
        receipts = [e for e in log if lo < e["line"] < s["line"] and
                    e["stage"] == "efx-clock" and e.get("serial") == str(s["serial"]) and
                    e.get("name") == row.name and e.get("age") == str(s["time"]) and
                    e.get("page") == str(row.page) and e.get("slot") == str(row.slot)]
        if len(receipts) != 1:
            errors.append("missing-efx-clock:"+s["label"])
        else:
            s["live"] = int(receipts[0]["live"])
        lo = s["line"]


def check_pickup(row, log, shots, errors):
    world, hint, player, taken, ammo, after = shots
    wp = world["wp"]
    if not wp or any(s["wp"] != wp for s in shots) or world["owned"]:
        errors.append("weapon-identity")
    if [s["camera"] for s in shots] != [5, 5, 0, 0, 5, 0]:
        errors.append("wrong-view")
    if (not taken["owned"] or not after["owned"] or
            (taken["held"], taken["select"]) != (after["held"], after["select"])):
        errors.append("pickup-selection")
    if world["ent"] < 0 or any(s["ent"] != world["ent"] or
                               s["serial"] != world["serial"] for s in (hint, player)):
        errors.append("first-item-changed")
    if not hint["hint"] or player["hint"] != hint["hint"] or hint["hint"] != hint["cursor"]:
        errors.append("weapon-hint")
    first = taken["clip"] + taken["reserve"]
    if first <= 0 or ammo["clip"] + ammo["reserve"] != first:
        errors.append("initial-ammunition")
    for start, target, finish in ((world, player, taken), (ammo, ammo, after)):
        label = start["label"]
        if not (start["seen"] and start["submitted"] and start["ent"] >= 0):
            errors.append("unobserved-item:"+label)
        low = taken["line"] if start is ammo else 0
        source = [e for e in log if low < e["line"] < start["line"] and
                  e["stage"] == "game" and e.get("name") == row.name and e.get("zone") == row.zone
                  and e.get("page") == str(row.page) and e.get("slot") == str(row.slot)
                  and e.get("ent") == str(start["ent"])]
        flight = [e for e in source if e.get("trajectory") == "6"]
        ground = [e for e in source if e.get("trajectory") == "0" and e.get("ground") == "1022"]
        if not flight or not ground or flight[-1]["line"] > ground[-1]["line"]:
            errors.append("incomplete-flight:"+label)
            continue
        item = ground[-1]
        start["landing"] = {k: item[k] for k in ("class", "model", "item", "xyz", "angles",
                                                "trajectory", "ground", "clip", "reserve")}
        if target["hint"] and str(target["value"]) != item["item"]:
            errors.append("wrong-hint-item:"+label)
        retired = [e for e in log if target["line"] < e["line"] < finish["line"] and
                   e["stage"] == "retired" and e.get("name") == row.name and
                   e.get("ent") == str(start["ent"]) and e.get("zone") == row.zone and
                   e.get("page") == str(row.page) and e.get("slot") == str(row.slot)]
        units = int(item["clip"]) + int(item["reserve"])
        delta = finish["clip"] + finish["reserve"] - start["clip"] - start["reserve"]
        finish["received"] = delta
        if start is ammo and not target["hint"] and not delta and not retired:
            # E.g. a one-round clip-only weapon already at capacity. This
            # observation alone cannot distinguish full ammo from a lost hint.
            if finish["ent"] != start["ent"]:
                errors.append("unaccounted-retirement:"+label)
            continue
        if not (0 < delta <= units) or (start is world and delta != units):
            errors.append("ammunition-conservation:"+label)
        if len(retired) != 1 or finish["ent"] >= 0 or finish["serial"] == start["serial"]:
            errors.append("retirement:"+label)
        if start is ammo and (not ammo["hint"] or ammo["hint"] == hint["hint"] or
                              ammo["cursor"] != ammo["hint"]):
            errors.append("ammunition-hint")


def inspect(home, row, mode, size, tga=False):
    code, _, _, _, labels = MODES[mode]
    log = list(events((home/"console.log").read_text("latin1")))
    start = [e for e in log if e["stage"] == "probe-start"]
    stop = [e for e in log if e["stage"] == "probe-end"]
    poses = [e for e in log if e["stage"] == "probe"]
    captures = [e for e in log if e["stage"] == "capture"]
    errors, warnings, shots = [], [], []
    if (len(start) != 1 or len(stop) != 1 or
            any(e.get("name") != row.name or e.get("mode") != str(code) for e in start+stop) or
            stop[0].get("reason") != "complete" or
            stop[0].get("captured") != str(len(labels)) or stop[0].get("expected") != str(len(labels)) or
            [e.get("shot") for e in poses] != list(labels) or len(captures) != len(labels)):
        reason = stop[-1].get("reason") if stop else "no-probe-end"
        raise ValueError(f"incomplete {mode} capture ({reason})")
    # Each explicit selection owns one GAME plan until the next request.
    # No old page or short-lived duplicate spawn may satisfy the check.
    selected = [e for e in log if start[0]["line"] < e["line"] < stop[0]["line"] and
                e["stage"] == "plan" and e.get("zone") == row.zone and
                e.get("page") == str(row.page) and e.get("slot") == str(row.slot) and
                e.get("solo") == "1" and e.get("rows") == "1"]
    bounds = [(start[0]["line"], poses[0]["line"])]
    if mode == "pickup":
        bounds.append((captures[3]["line"], poses[4]["line"]))
    if len(selected) != len(bounds) or not all(lo < e["line"] < hi
                                               for (lo, hi), e in zip(bounds, selected)):
        errors.append("missing-or-duplicate-selection")
    prev, tick = start[0]["line"], -1
    fields = ("serial tick time camera ent seen submitted wp owned clip reserve held select "
              "hint value cursor fx fixed").split()
    for label, p, c in zip(labels, poses, captures):
        path = "screenshots/"+label+(".tga" if tga else ".jpg")
        image = measure(home/path)
        shot = {k: int(p[k]) for k in fields}
        if (not prev < p["line"] < c["line"] < stop[0]["line"] or c.get("path") != path or
                (int(c["w"]), int(c["h"])) != tuple(size) or
                (image["width"], image["height"]) != tuple(size) or shot["tick"] <= tick):
            errors.append("capture-order-or-size:"+label)
        if image.get("flat"):
            warnings.append("flat-frame:"+label)
        shot.update(label=label, line=p["line"], path=path, image=image)
        shots.append(shot)
        prev, tick = c["line"], shot["tick"]
    if mode == "pickup":
        check_pickup(row, log, shots, errors)
        if shots[5].get("received") == 0:
            warnings.append("second-item-retained-check-capacity")
    else:
        check_clock(row, log, shots, errors)
        for i, j in ((1, 2), (3, 4)):
            if shots[i]["image"]["sha256"] == shots[j]["image"]["sha256"]:
                warnings.append("unchanged-image:"+labels[j])
    return dict(case=row.key, name=row.name, mode=mode, shots=shots,
                complete=not errors, errors=errors, warnings=warnings, status="NOT_TESTED")


def execute(args):
    port, game, out = (getattr(args, k).resolve() for k in ("port", "game", "out"))
    if out.exists() or out in (game, port) or any(
            out.is_relative_to((p/"main").resolve()) for p in (game, port)):
        raise ValueError("use a new output directory outside Main")
    if args.timeout <= 0:
        raise ValueError("a positive timeout is required")
    if args.software and not (port/"opengl32.dll").is_file():
        raise ValueError("--software needs the tester's opengl32.dll in --port")
    shader = getattr(args, "fx_trace", None)
    height = getattr(args, "fx_height", None)
    if height is not None and shader is None:
        raise ValueError("--fx-height requires --fx-trace")
    rules = weapon_rules(game) if args.mode == "pickup" else {}
    if args.handheld and not rules:
        raise ValueError("--handheld requires the pickup mode and installed SP weapons")
    rows = list(subjects(catalog.read_catalog(port/"main"), args.mode,
                         sorted(rules) if args.handheld else args.name))
    if args.mode == "pickup" and any(r.name.lower() not in rules for r in rows):
        raise ValueError("use a handheld SP weapon with a gun and hand model")
    sizes = run.MATRIX if args.aspects else [args.resolution]
    inputs = run.identify(port)
    original = run.assets(game, args.hash_pk3)
    args.port, args.game = port, game
    args.native_view = args.mode == "pickup"
    args.world = args.inline = args.static = args.drop = args.fog = False
    args.hud, args.settle = 1, None
    tests = []
    for size in sizes:
        for i, row in enumerate(rows):
            folder = out/f"{size[0]}x{size[1]}"/f"{i:04}"
            cmd = run.command(args, folder, size, scenario=(MODES[args.mode][0], row.name))
            if shader is not None:
                cmd = fx_clock_trace.enable(cmd, args.mode, shader, height)
            tests.append((row, size, folder, cmd))
    print(f"{len(tests)} local processes, {len(tests)*6} frames", flush=True)
    if args.dry_run:
        return 0
    if os.name != "nt":
        raise RuntimeError("live checks require the Windows x86 port")
    out.mkdir(parents=True)
    manifest = dict(schema="render_test_scenario_v1", mode=args.mode, port=inputs,
                    archives=original, subjects=[r.name for r in rows], resolutions=sizes,
                    tga=args.tga, software=args.software, results=[])
    if shader is not None:
        manifest.update(fx_trace=shader, fx_height=height)
    if args.software:
        manifest["driver"] = digest((port/"opengl32.dll").read_bytes())
    run.store(out/"scenarios.json", manifest)
    try:
        for row, size, folder, cmd in tests:
            home = folder/"main"
            home.mkdir(parents=True)
            with (home/"wolfconfig.cfg").open("xb") as f:
                f.write(b"// isolated render_test live scenario\r\n")
            run.store(folder/"launch.json", dict(command=cmd, resolution=size, name=row.name))
            meta = run.run_child(args, folder, cmd, args.timeout)
            try:
                entry = inspect(home, row, args.mode, size, args.tga)
                if shader is not None:
                    trace = fx_clock_trace.collect((home/"console.log").read_text("latin1"),
                                                   row, entry["shots"], shader, height)
                    entry["fx_trace"] = trace
                    entry["errors"].extend(trace["errors"])
                    entry["warnings"].extend(trace["warnings"])
                    entry["complete"] = not entry["errors"]
                if args.mode == "pickup":
                    verify_rules(entry, rules[row.name.lower()])
            except (OSError, KeyError, ValueError) as exc:
                entry = dict(case=row.key, name=row.name, mode=args.mode, complete=False, shots=[],
                             errors=[str(exc)], warnings=[], status="NOT_TESTED")
            if meta["exit_code"] or meta["timed_out"]:
                entry["errors"].append("process-failed")
                entry["complete"] = False
            if (home/"save").exists() and any((home/"save").rglob("*.svg")):
                entry["errors"].append("unexpected-save")
                entry["complete"] = False
            run.store(folder/"evidence.json", entry)
            result = dict(path=folder.relative_to(out).as_posix(), name=row.name,
                          complete=entry["complete"], errors=entry["errors"],
                          warnings=entry["warnings"], status=entry["status"])
            manifest["results"].append(result)
            run.store(out/"scenarios.json", manifest)
            print(result, flush=True)
            if meta["timed_out"] or meta["exit_code"]:
                break
    finally:
        if original != run.assets(game, args.hash_pk3) or inputs != run.identify(port):
            raise RuntimeError("the installed files changed during the checks")
    return int(len(manifest["results"]) != len(tests) or
               not all(e["complete"] for e in manifest["results"]))


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=MODES)
    for name in ("game", "port", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    which = p.add_mutually_exclusive_group()
    which.add_argument("--handheld", action="store_true", help="all installed SP handheld weapons")
    which.add_argument("--name", nargs="+", help="installed SP names, one process per entry")
    screen = p.add_mutually_exclusive_group()
    screen.add_argument("--resolution", type=run.resolution, default=(960, 540))
    screen.add_argument("--aspects", action="store_true")
    p.add_argument("--fx-trace", metavar="MATERIAL", help="trace matching draws during a clock scenario")
    p.add_argument("--fx-height", type=int, help="override and verify the traced emitter height")
    p.add_argument("--timeout", type=int, default=120)
    for option in ("tga", "software", "visible", "hash-pk3", "dry-run"):
        p.add_argument("--"+option, action="store_true")
    return p


if __name__ == "__main__":
    try:
        sys.exit(execute(parser().parse_args()))
    except (OSError, KeyError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))

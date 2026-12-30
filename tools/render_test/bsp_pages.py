"""Opt-in probes of installed SP BSPs. No map data leaves the engine's VFS."""
from copy import copy
from itertools import groupby
import math
import re
import struct
from zipfile import BadZipFile, ZipFile

from plans import segments, selection

MARKER = "render_test.bspcase"


def model_range(args):
    bounds = getattr(args, "inline_range", None)
    if bounds is not None and (not args.inline or not 1 <= bounds[0] <= bounds[1] < 510):
        raise ValueError("use --inline-range FIRST LAST with --inline and indices 1..509")
    return bounds


def requested(args):
    model_range(args)
    return args.world or args.inline


def subject(shot, pages):
    shot.validate(pages)
    if shot.page < 0 or shot.slot < 0 or not shot.solo or shot.anim != "-" or not shot.camera:
        raise ValueError("use a single indexed BSP slot, solo=1, fixed camera and no animation")
    row = pages[shot.zone, shot.page][shot.slot]
    if (row.zone, row.kind, row.mode) == ("I", "bsp", "world"):
        path = row.name
    elif (row.zone, row.kind, row.mode) in (("A", "inline", "inline"), ("B", "inline", "script_brushmodel")):
        path, _, token = row.name.partition("#")
        if not re.fullmatch(r"\*[1-9][0-9]{0,2}", token) or int(token[1:]) >= 510:
            raise ValueError(f"invalid inline model {row.name}")
    else:
        raise ValueError(f"{row.key} is not a world or inline brush")
    if not re.fullmatch(r"maps/[a-z0-9_]{1,48}\.bsp", path) or path == "maps/render_test.bsp":
        raise ValueError(f"unavailable SP map {path}")
    return path


def select(pages, args):
    bounds = model_range(args)
    opts = copy(args)
    default = "AB" if opts.inline else "I"
    opts.zone = opts.zone or default
    if (opts.static or opts.drop or opts.anim != "-" or
            any(z not in default for z in opts.zone)):
        raise ValueError("select the matching BSP zone without static, animation or drop modes")
    opts.each = True
    opts.all = opts.page is None
    opts.kind = opts.kind or ("inline" if opts.inline else "bsp")
    shots = []
    for shot in selection(pages, opts):
        if not opts.plan and shot.page >= 0 and shot.slot >= 0:
            row = pages[shot.zone, shot.page][shot.slot]
            if row.name.startswith("maps/mp/"):
                continue
        path = subject(shot, pages)
        if shot.zone not in opts.zone:
            raise ValueError(f"wrong BSP mode or zone at {shot.key}")
        if opts.map and path != f"maps/{opts.map.lower()}.bsp":
            if opts.plan:
                raise ValueError("the supplied plan uses a different level")
            continue
        if bounds:
            token = pages[shot.zone, shot.page][shot.slot].name.rsplit("#*", 1)[1]
            if not bounds[0] <= int(token) <= bounds[1]:
                if opts.plan:
                    raise ValueError("the supplied plan uses an index outside --inline-range")
                continue
        shots.append(shot)
    if not shots:
        raise ValueError("no SP BSP cases selected")
    if not opts.plan:
        shots.sort(key=lambda s: subject(s, pages))
    return shots


def split(shots, pages, limit, page_limit):
    # A running CM world resolves *n only against its own BSP.
    for _, group in groupby(shots, key=lambda s: subject(s, pages)):
        yield from segments(group, limit, page_limit)


def sources(game, chunks, pages):
    """Use only the central directory. CM checks the loaded bytes independently."""
    paths = [subject(group[0], pages) for group in chunks]
    wanted = set(paths)
    found = {}
    files = [p for p in (game/"Main").iterdir()
             if p.is_file() and p.suffix.lower() == ".pk3" and not p.name.lower().startswith("mp_")]
    def order(p):
        key = p.name.lower()
        return "zz"+key[2:] if key.startswith("sp_") else key
    for p in sorted(files, key=order):
        try:
            with ZipFile(p) as pak:
                for info in pak.infolist():
                    name = info.filename.lower().replace("\\", "/")
                    if name in wanted:
                        found[name] = dict(path=name, archive=p.name, crc=f"{info.CRC:08x}",
                                           size=info.file_size)
        except BadZipFile as exc:
            raise ValueError(f"cannot read the PK3 directory for {p.name}") from exc
    missing = wanted.difference(found)
    if missing:
        raise ValueError(f"SP BSP missing from installed archives: {sorted(missing)}")
    return [found[p] for p in paths]


def marker(source):
    return f"#render_test_bsp_v1\n{source['path']} {source['crc']}\n".encode("ascii")


def current(home, source, record):
    path = home / MARKER
    if source != record.get("bsp"):
        return False
    if source is None:
        return not path.exists()
    return path.is_file() and path.read_bytes() == marker(source)


def arguments(source):
    return ["+sprtmap", source["path"][5:-4], source["crc"]]


def admission(events, source, errors):
    loaded = [e for e in events if e["stage"] == "bsp_open"]
    if (len(loaded) != 1 or loaded[0].get("map") != source["path"]
            or loaded[0].get("bytes") != str(source["size"]) or loaded[0].get("crc") != source["crc"]):
        errors.append(dict(reason="installed-bsp-mismatch"))


def vector_match(a, b, delta=0.025):
    try:
        x, y = a.split(","), b.split(",")
        return len(x) == len(y) == 3 and all(abs(float(i)-float(j)) < delta for i, j in zip(x, y))
    except (AttributeError, ValueError):
        return False


def float32(value):
    return struct.unpack("<f", struct.pack("<f", value))[0]


def brush_axes(angles):
    """Match the float basis used by GAME for a local-space BSP vertex."""
    f = float32
    factor = f(f(math.pi)*2/360)
    p, y, r = (f(f(value)*factor) for value in angles)
    sp, sy, sr = (f(math.sin(v)) for v in (p, y, r))
    cp, cy, cr = (f(math.cos(v)) for v in (p, y, r))
    return ((f(cp*cy), f(cp*sy), -sp),
            (f(f(f(sr*sp)*cy)-f(cr*sy)), f(f(f(sr*sp)*sy)+f(cr*cy)), f(sr*cp)),
            (f(f(f(cr*sp)*cy)+f(sr*sy)), f(f(f(cr*sp)*sy)-f(sr*cy)), f(cr*cp)))


def brush_pose(shot, plan, game):
    """Derive the requested pose from the BSP pivot, independently of CGAME."""
    def xyz(record, field):
        values = [float(v) for v in record[field].split(",")]
        if len(values) != 3 or not all(math.isfinite(v) for v in values):
            raise ValueError(f"invalid {field}")
        return values

    def close(a, b, delta):
        return all(abs(x-y) <= delta for x, y in zip(a, b))

    if (game.get("time") != str(shot.ms) or game.get("visible") != "1" or
            game.get("linked") != "1" or not str(game.get("source", "")).isdigit() or
            int(game["source"]) < 1):
        raise ValueError("invalid brush state")
    origin, angles = xyz(plan, "origin"), xyz(plan, "angles")
    source = angles[:]
    authored = plan.get("authored")
    # Older captures use the source pivot exclusively. Never interpret a
    # truncated new trace as a valid old one.
    if authored is not None or "pivot" in game or "mid" in game:
        if authored not in ("0", "1") or (authored == "0" and any(origin)):
            raise ValueError("invalid source pivot")
        expected = "center" if shot.zone == "B" and authored == "0" else "source"
        if game.get("pivot") != expected:
            raise ValueError("wrong brush pivot")
        mid = xyz(game, "mid")
        if any(abs(x) > 1000000 for x in mid):
            raise ValueError("invalid local bounds")
    if shot.zone == "B":
        # RT_BspBrush uses float seconds and a float sinf argument. Retain
        # that rounding even near the maximum supported time of 24 hours.
        seconds = float32(float32(0.001)*float32(shot.ms))
        origin[0] = float32(origin[0]+float32(90*float32(math.sin(seconds))))
        angles[1] = float32(angles[1]+float32(25*seconds))
        if authored == "0":
            # The translated geometric center must stay fixed when the
            # sample rotates. Never rotate world-space geometry about zero.
            for length, old, new in zip(mid, brush_axes(source), brush_axes(angles)):
                for j in range(3):
                    delta = float32(old[j]-new[j])
                    origin[j] = float32(origin[j]+float32(float32(length)*delta))
    live = xyz(game, "angles")
    # The source log rounds to .01 units. One further rounding in a large
    # float yaw can cross a bin boundary, so allow one float ulp there.
    if (not close(xyz(game, "xyz"), origin, 0.025) or
            any(abs(a-b) > 0.012+abs(b)*2**-23 for a, b in zip(live, angles))):
        raise ValueError("unexpected brush transform")
    pitch, yaw = map(math.radians, live[:2])
    forward = [math.cos(pitch)*math.cos(yaw), math.cos(pitch)*math.sin(yaw), -math.sin(pitch)]
    if not close(xyz(game, "forward"), forward, 0.001+abs(yaw)*2**-23):
        raise ValueError("unexpected brush orientation")
    return dict(origin=origin, angles=angles, forward=forward)


def brush_index(text):
    return int(text) if isinstance(text, str) and re.fullmatch(r"[0-9]{1,10}", text) else -1


def brush_source(event):
    """Distinguish a raw BSP material index from a registered renderer handle."""
    index = brush_index(event.get("surface"))
    count = brush_index(event.get("surfaceCount"))
    soup = brush_index(event.get("soup"))
    material = brush_index(event.get("bspMaterial"))
    name = event.get("bspName", "")
    if (not 0 <= index < count <= 0x7fffffff or not index <= soup <= 0x7fffffff or
            not 0 <= material <= 65535 or not isinstance(name, str) or
            not name or name in ("-", "<default>") or name.strip() != name or len(name) >= 64 or
            not all(isinstance(event.get(k), str) and re.fullmatch(r"[0-9a-fA-F]{8}", event[k])
                    for k in ("flags", "contents"))):
        return None
    flags = int(event["flags"], 16)
    if event["stage"] == "brush_skip":
        reason = "nodraw" if flags & 0x80 else "skip" if flags & 0x200 else "sky-skip" if flags & 4 else ""
        if (not reason or event.get("material") != "-1" or event.get("shader") != "-" or
                event.get("default") != "-1" or event.get("reason") != reason):
            return None
    elif flags & 0x280 or event.get("reason") != "queued" or event.get("default") not in ("0", "1"):
        return None
    return count, soup-index


def brush_observation(shot, entry, source, section, serial, errors, case_evidence, placement, view):
    result = case_evidence(shot, shot.slot, entry, section)
    result.update(bsp_plan=placement, bsp_view=view, route="inline")
    model = entry.name.split("#")[1]
    game = result.get("game") or {}
    client = result.get("client") or {}
    snapshot = result.get("snapshot") or {}
    if (game.get("name") != model or game.get("model") != model[1:] or
            client.get("name", entry.name) != entry.name or client.get("serial", serial) != serial or
            game.get("source") != placement.get("source") or
            game.get("class") != placement.get("class") or
            game.get("pose") != ("move" if shot.zone == "B" else "source")):
        errors.append(dict(shot=shot.label, reason="brush-binding"))
        result["flags"].append("brush-binding")
        result["outcome"] = "unavailable"
        return result
    try:
        result["expected_pose"] = brush_pose(shot, placement, game)
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as error:
        errors.append(dict(shot=shot.label, reason="brush-pose", detail=str(error)))
        result["flags"].append("brush-pose")
        result["outcome"] = "unavailable"
        return result
    if view.get("cluster") == "-1" or view.get("cell") == "-1":
        result["flags"].append("camera-outside-bsp")
    samples = [e for e in section if e["stage"] in ("brush_draw", "brush_skip")
               and e.get("serial") == serial and e.get("map") == source["path"] and e.get("model") == model
               and e.get("ent") == game.get("ent") and e.get("handle") == client.get("handle")
               and e["line"] > placement["line"] and e["line"] > snapshot.get("line", 0)
               and vector_match(game.get("xyz"), e.get("xyz"), 0.125)
               and vector_match(game.get("forward"), e.get("forward"))]
    if (snapshot.get("model") != model[1:] or client.get("received") != "1" or
            client.get("submitted") != "1" or client.get("route") != "brush"):
        result["flags"].append("brush-submission-unobserved")
        result["outcome"] = "unavailable"
        return result

    # Legacy captures contain only registered draw material/shader pairs.
    # A default shader remains a real finding, including on a mixed brush.
    draws = [e for e in samples if e["stage"] == "brush_draw"]
    skips = [e for e in samples if e["stage"] == "brush_skip"]
    if (any(e.get("default") == "1" or e.get("shader") == "<default>" for e in draws)
            and "renderer/default-shader" not in result["flags"]):
        result["flags"].append("renderer/default-shader")
    if any(brush_index(e.get("surface")) < 0 or brush_index(e.get("material")) < 0 or
           not e.get("shader") or e["shader"] == "-" for e in draws):
        result["flags"].append("brush-material-invalid")
        result["outcome"] = "unavailable"
        return result
    raw = {"soup", "bspMaterial", "surfaceCount", "bspName", "flags", "contents"}
    marked = [e for e in samples if e["stage"] == "brush_skip" or not raw.isdisjoint(e)]
    if marked and client.get("name") != entry.name:
        result["flags"].append("brush-binding")
        result["outcome"] = "unavailable"
        return result
    reported = {(e.get("material"), e.get("shader"), e.get("default"))
                for e in result.get("renderer_samples", [])
                if e.get("route") == "brush" and e.get("serial") == serial
                and e["line"] > placement["line"] and e["line"] > snapshot.get("line", 0)
                and vector_match(game.get("xyz"), e.get("xyz"), 0.125)
                and vector_match(game.get("forward"), e.get("forward"))}
    if marked and any((e["material"], e["shader"], e.get("default")) not in reported for e in draws):
        result["flags"].append("brush-material-mismatch")
        result["outcome"] = "unavailable"
        return result
    ranges = {brush_source(e) for e in marked}
    skipped = {brush_index(e.get("surface")) for e in skips}
    drawn = {brush_index(e.get("surface")) for e in draws}
    sources = {(e.get("surface"), e.get("bspMaterial"), e.get("bspName"), e.get("flags"),
                e.get("contents")) for e in marked}
    # Repeated reports for one surface are valid. A BSP material index must
    # still identify exactly one (name, flags, contents) tuple across surfaces.
    conflicting = len({v[1:] for v in sources}) != len({v[1] for v in sources})
    if marked and (len(marked) != len(samples) or None in ranges or len(ranges) != 1 or
                   skipped & drawn or conflicting or len(sources) != len(skipped | drawn)):
        result["flags"].append("brush-source-invalid")
        result["outcome"] = "unavailable"
        return result
    if marked:
        result["bsp_materials"] = sorted({(e["bspMaterial"], e["bspName"]) for e in marked})
    if skips:
        result["brush_skips"] = skips
        result["flags"].extend(sorted({"brush-" + e["reason"] for e in skips}))
    if draws:
        result.update(brush_surfaces=draws, renderer=draws[-1], outcome="attention", status="PARTIAL",
                      materials=sorted({(d["material"], d["shader"]) for d in draws}))
        result["flags"].append("brush-sampled-pose")
    else:
        route = result.get("renderer") or {}
        # A culled mixed brush may have some skipped surfaces and no draws.
        # Only a complete, matching set explains the whole missing geometry.
        total = next(iter(ranges))[0] if skips else 0
        if (not skips or len(skipped) != total or
                route.get("route") != "brush-skip" or route.get("material") != "-1" or
                route.get("shader") != "-" or route.get("default") != "-1" or
                route.get("serial") != serial or route["line"] <= max(placement["line"], snapshot.get("line", 0)) or
                not vector_match(game.get("xyz"), route.get("xyz"), 0.125) or
                not vector_match(game.get("forward"), route.get("forward")) or result.get("materials")):
            result["flags"].append("brush-submission-unobserved")
        result.update(outcome="unavailable", status="NOT_TESTED")
    if placement.get("clear") != "1":
        result["flags"].append("camera-path-obstructed")
    if game.get("class") == "trigger_use":
        result["flags"].append("trigger-surface-probe")
    return result


def observation(shot, pages, source, section, serial, errors, case_evidence):
    entry = pages[shot.zone, shot.page][shot.slot]
    plans = [e for e in section if e["stage"] == "bsp_plan" and e.get("zone") == shot.zone
             and e.get("page") == str(shot.page) and e.get("slot") == str(shot.slot)]
    views = [e for e in section if e["stage"] == "bsp_draw" and e.get("serial") == serial
             and e.get("map") == source["path"]]
    result = dict(case=entry.key, status="NOT_TESTED", name=entry.name, kind=entry.kind,
                  mode=entry.mode, route="bsp", flags=[], outcome="unavailable")
    if (subject(shot, pages) != source["path"] or len(plans) != 1
            or plans[0].get("name") != entry.name or plans[0].get("serial") != serial
            or not views or views[-1]["line"] <= plans[0]["line"]
            or not vector_match(plans[0].get("eye"), views[-1].get("eye"))):
        errors.append(dict(shot=shot.label, reason="bsp-binding"))
        result["flags"].append("unobserved")
        return result
    if entry.kind == "inline":
        return brush_observation(shot, entry, source, section, serial, errors, case_evidence,
                                 plans[0], views[-1])
    result.update(bsp_plan=plans[0], bsp_view=views[-1])
    if int(views[-1].get("surfaces", "0")) <= 0:
        result["flags"].append("unobserved")
        return result
    result.update(status="PARTIAL", outcome="attention", flags=["world-sampled-view"])
    return result

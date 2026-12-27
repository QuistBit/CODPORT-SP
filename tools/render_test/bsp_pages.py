"""Opt-in probes of installed SP BSPs. No map data leaves the engine's VFS."""
from copy import copy
from itertools import groupby
import re
from zipfile import BadZipFile, ZipFile

from plans import segments, selection

MARKER = "render_test.bspcase"


def requested(args):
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


def brush_observation(shot, entry, source, section, serial, errors, case_evidence, placement, view):
    result = case_evidence(shot, shot.slot, entry, section)
    result.update(bsp_plan=placement, bsp_view=view, route="inline")
    model = entry.name.split("#")[1]
    game = result.get("game") or {}
    client = result.get("client") or {}
    snapshot = result.get("snapshot") or {}
    if (game.get("name") != model or game.get("model") != model[1:] or
            game.get("source") != placement.get("source") or
            game.get("class") != placement.get("class") or
            game.get("pose") != ("move" if shot.zone == "B" else "source")):
        errors.append(dict(shot=shot.label, reason="brush-binding"))
        result["flags"].append("brush-binding")
        return result
    draws = [e for e in section if e["stage"] == "brush_draw" and e.get("serial") == serial
             and e.get("map") == source["path"] and e.get("model") == model
             and e.get("ent") == game.get("ent") and e.get("handle") == client.get("handle")
             and e["line"] > placement["line"] and e["line"] > snapshot.get("line", 0)
             and vector_match(game.get("xyz"), e.get("xyz"), 0.125)
             and vector_match(game.get("forward"), e.get("forward"))]
    if (snapshot.get("model") != model[1:] or client.get("received") != "1" or
            client.get("submitted") != "1" or client.get("route") != "brush" or not draws):
        result["flags"].append("brush-submission-unobserved")
        result["outcome"] = "unavailable"
        return result
    result.update(brush_surfaces=draws, renderer=draws[-1], outcome="attention", status="PARTIAL",
                  materials=sorted({(d["material"], d["shader"]) for d in draws}))
    result["flags"].append("brush-sampled-pose")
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

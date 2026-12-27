"""Opt-in probes of installed SP BSPs. No map data leaves the engine's VFS."""
from copy import copy
from itertools import groupby
import re
from zipfile import BadZipFile, ZipFile

from plans import segments, selection

MARKER = "render_test.bspcase"


def requested(args):
    return args.world


def subject(shot, pages):
    shot.validate(pages)
    if shot.page < 0 or shot.slot < 0 or not shot.solo or shot.anim != "-" or not shot.camera:
        raise ValueError("use a single indexed BSP slot, solo=1, fixed camera and no animation")
    row = pages[shot.zone, shot.page][shot.slot]
    if (row.zone, row.kind, row.mode) != ("I", "bsp", "world"):
        raise ValueError(f"{row.key} is not a BSP world")
    path = row.name
    if not re.fullmatch(r"maps/[a-z0-9_]{1,48}\.bsp", path) or path == "maps/render_test.bsp":
        raise ValueError(f"unavailable SP map {path}")
    return path


def select(pages, args):
    opts = copy(args)
    default = "I"
    opts.zone = opts.zone or default
    if (opts.static or opts.drop or opts.anim != "-" or
            any(z not in default for z in opts.zone)):
        raise ValueError("select the matching BSP zone without static, animation or drop modes")
    opts.each = True
    opts.all = opts.page is None
    opts.kind = opts.kind or "bsp"
    shots = []
    for shot in selection(pages, opts):
        if not opts.plan and shot.page >= 0 and shot.slot >= 0:
            row = pages[shot.zone, shot.page][shot.slot]
            if row.name.startswith("maps/mp/"):
                continue
        subject(shot, pages)
        shots.append(shot)
    if not shots:
        raise ValueError("no SP BSP cases selected")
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
            or not plans[0].get("eye") or plans[0]["eye"] != views[-1].get("eye")):
        errors.append(dict(shot=shot.label, reason="bsp-binding"))
        result["flags"].append("unobserved")
        return result
    result.update(bsp_plan=plans[0], bsp_view=views[-1])
    if int(views[-1].get("surfaces", "0")) <= 0:
        result["flags"].append("unobserved")
        return result
    result.update(status="PARTIAL", outcome="attention", flags=["world-sampled-view"])
    return result

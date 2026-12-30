"""Private, generated range maps for the regular misc_model loader.

Only catalog names are referenced. No installed map, model or texture data is
read or copied here. Each process owns a fresh fs_homepath/main directory.
"""
from copy import copy
from functools import lru_cache
import hashlib
from io import BytesIO
from itertools import groupby
import re
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo
import zlib

from build_map import Range
from catalog import safe
from plans import segments, selection

ARCHIVE = "rt_static.pk3"
BSP = "maps/render_test.bsp"
MODES = {"A": "static", "I": "lod"}


def static_selection(pages, args):
    opts = copy(args)
    if opts.drop or opts.anim != "-" or (opts.kind and opts.kind != "xmodel"):
        raise ValueError("--static captures XModels without --drop or --anim")
    opts.zone = opts.zone or "A"
    if any(z not in MODES for z in opts.zone):
        raise ValueError("--static supports zones A and I only")
    if opts.page is None:
        opts.all = True
    candidates = {(z, n): rows for (z, n), rows in pages.items()
                  if z in MODES and rows and
                  all(r.kind == "xmodel" and r.mode == MODES[z] for r in rows)}
    if opts.slot >= 0 and not opts.plan and opts.page is None:
        candidates = {k: rows for k, rows in candidates.items() if opts.slot < len(rows)}
    shots = selection(candidates, opts)
    for s in shots:
        placements(s, candidates)
    return shots


def static_segments(shots, limit, page_limit):
    # Times, camera angles and distances may vary. A new layout needs a new world.
    for _, group in groupby(shots, key=lambda s: s.key):
        yield from segments(group, limit, page_limit)


def placements(shot, pages):
    shot.validate(pages)
    if (shot.zone not in MODES or shot.page < 0 or shot.anim != "-" or shot.solo != 1):
        raise ValueError("use indexed A or I XModels with solo=1 and no animation")
    z = ord(shot.zone) - ord("A")
    cx, cy = 2048 * (z // 3 - 1), 2048 * (1 - z % 3)
    result = []
    for i, row in enumerate(pages[shot.zone, shot.page]):
        if shot.slot >= 0 and i != shot.slot:
            continue
        if ((row.zone, row.page, row.slot) != (shot.zone, shot.page, i) or i >= 8 or
                row.kind != "xmodel" or row.mode != MODES[shot.zone] or
                not safe(row.name, 56) or not re.fullmatch(r"[a-zA-Z0-9_./() -]+", row.name) or
                row.name != row.name.strip() or any(p in ("", ".") for p in row.name.split("/"))):
            raise ValueError(f"invalid static XModel {row.key}")
        # Match RT_Define for a single centered slot or a full display pad.
        x = cx + ((i // 4) * 540 - 115 if shot.slot < 0 else 0)
        y = cy + ((3 - 2 * (i % 4)) * 88 if shot.slot < 0 else 0)
        result.append((row, x, y))
    if not result:
        raise ValueError("empty static layout")
    return result


@lru_cache(maxsize=1)
def _world_parts():
    return tuple(map(bytes, Range().world(include_demo=False).parts))


def page_bsp(plan, pages):
    if not plan or any(s.key != plan[0].key for s in plan):
        raise ValueError("one static layout per process")
    for s in plan:
        rows = placements(s, pages)
    world = Range()
    world.parts = list(_world_parts())
    entities = bytearray(world.parts[29][:-1])
    for row, x, y in rows:
        tag = f"{row.zone}{row.page:04d}:{row.slot}"
        entities.extend((
            '{\n"classname" "misc_model"\n'
            f'"_rt_static" "{tag}"\n"model" "xmodel/{row.name}"\n'
            f'"origin" "{x} {y} 0"\n"angle" "145"\n'
            '}\n'
        ).encode("ascii"))
    world.parts[29] = entities + b"\0"
    return world.serialize()


def pack(data):
    buf = BytesIO()
    with ZipFile(buf, "w", allowZip64=False) as archive:
        info = ZipInfo(BSP, (1980, 1, 1, 0, 0, 0))
        info.create_system = 0
        archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


def install(home, packet, expected):
    # Home is searched before base and cd paths. One local PK3 overrides
    # only the range BSP. The base range and all installation files stay put.
    with (home/ARCHIVE).open("xb") as target:
        target.write(packet)
    checksum = hashlib.sha256(packet).hexdigest()
    if not current(home, expected, checksum):
        raise ValueError("private range archive failed verification")
    return checksum


def current(home, expected, checksum):
    path = home / ARCHIVE
    if expected is None:
        return checksum is None and not path.exists()
    try:
        if not checksum or not 1 <= path.stat().st_size <= 2 * 1024 * 1024:
            return False
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != checksum:
            return False
        with ZipFile(BytesIO(data)) as archive:
            if archive.namelist() != [BSP]:
                return False
            item = archive.getinfo(BSP)
            if (item.compress_type != ZIP_DEFLATED or item.flag_bits or
                    not 0 < item.compress_size < item.file_size <= 2 * 1024 * 1024):
                return False
            return hashlib.sha256(archive.read(item)).hexdigest() == expected
    except (OSError, EOFError, BadZipFile, RuntimeError, ValueError, zlib.error):
        return False


def observations(shot, pages, loads, section, serial, errors):
    """Match world registration, GAME intent and actual front-end submissions."""
    layout = placements(shot, pages)
    result = []
    if len(loads) != len(layout):
        errors.append(dict(shot=shot.label, reason="static-bsp-not-selected"))
    for source, (entry, x, y) in enumerate(layout, 2):  # worldspawn and player start come first
        rec = dict(case=entry.key, status="NOT_TESTED", name=entry.name, kind=entry.kind,
                   mode=entry.mode, route="misc_model", flags=[], outcome="unavailable")
        result.append(rec)
        key = dict(zone=entry.zone, page=str(entry.page), slot=str(entry.slot))

        def belongs(event):
            return all(event.get(k) == v for k, v in key.items())

        lane = [e for e in section if belongs(e)]
        rows = [e for e in loads if belongs(e)]
        intent = [e for e in lane if e["stage"] == "static_plan"]
        expected = dict(name=entry.name, xyz=f"{x},{y},0", yaw="145")
        if (len(rows) != 1 or not intent or rows[0].get("source") != str(source)
                or rows[0].get("lod") != "0"
                or any(evt.get(k) != v for evt in rows + intent for k, v in expected.items())
                or any(e["stage"] in ("game", "client", "binding") for e in lane)):
            errors.append(dict(shot=shot.label, case=entry.key, reason="static-identity"))
            rec["flags"].append("static-identity")
            continue
        row = rows[0]
        rec.update(static_load=row, static_plan=intent[0])
        if row.get("reason"):
            rec["flags"].append("static-load/" + row["reason"])
            continue
        count = int(row.get("surfaces", "0"))
        if not 1 <= count <= 64:
            errors.append(dict(shot=shot.label, case=entry.key, reason="static-surface-count"))
            rec["flags"].append("static-surface-count")
            continue
        if row.get("defaults") != "0":
            rec["flags"].append("static-default-shader")
        # A visible surface may subsequently be culled or vice versa.
        # Keep the last front-end decision for each surface of this shot.
        last = {}
        for e in lane:
            if (e["stage"] != "static_draw" or not serial or e.get("serial") != serial
                    or e["line"] <= intent[0]["line"]):
                continue
            index = int(e.get("surface", "-1"))
            if (e.get("source") != str(source) or e.get("lod") != "0" or
                    not 0 <= index < count or e.get("route") not in ("submitted", "culled", "not-visited")
                    or not e.get("shader") or not e.get("material", "").isdigit()):
                errors.append(dict(shot=shot.label, case=entry.key, reason="static-surface-identity"))
                rec["flags"].append("static-surface-identity")
                continue
            last[index] = e
        draws = [e for e in last.values() if e["route"] == "submitted"]
        rec["static_surfaces"] = list(last.values())
        if len(last) < count:
            rec["flags"].append("static-surfaces-unobserved")
        if any(e["route"] == "not-visited" for e in last.values()):
            rec["flags"].append("static-not-visited")
        if any(e["route"] == "culled" for e in last.values()):
            rec["flags"].append("static-culled")
        if draws:
            rec.update(status="PARTIAL", outcome="attention", renderer=draws[-1],
                       materials=sorted({(d["material"], d["shader"]) for d in draws}))
            rec["flags"].append("static-lod0-only")
        else:
            rec["flags"].append("unobserved")
    return result

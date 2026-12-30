"""Stable six-field scene manifest. It contains names, never console commands."""
import collections
import itertools
import re


ZONES = {
    "static": "A", "inline": "A",
    "script_model": "B", "script_brushmodel": "B",
    "character": "C", "weapon": "D", "vehicle": "E",
    "attached": "F", "anim": "F", "material": "G", "effect": "G",
    "hud": "H", "lod": "I", "world": "I",
}
MODES = tuple(ZONES)
ALLOWED = {
    "xmodel": {"static", "script_model", "character", "weapon", "vehicle", "attached", "lod"},
    "xanim": {"anim"}, "shader": {"material", "hud"}, "image": {"material", "hud"},
    "weapon": {"weapon"}, "vehicle": {"vehicle"}, "fx": {"effect"}, "bsp": {"world"},
    "inline": {"inline", "script_brushmodel"}, "ui": {"hud"},
}
KINDS = tuple(ALLOWED)
# Surface known failures first if those exact resources exist in the user's data.
# This changes ordering only. No fallback resources are supplied.
FIRST = {
    "static": ("crate_misc1", "barrel_black1", "parachute_flat_a"),
    "script_model": ("parachute_animrig", "vehicle_german_truck", "c47", "vehicle_tank_t34"),
    "character": ("character_foley", "character_airborne", "character_german_tankcrew"),
    "vehicle": ("vehicle_german_truck", "c47", "vehicle_plane_stuka", "vehicle_tank_t34",
                "vehicle_tank_tiger", "parachute_animrig", "parachute_flat_a",
                "vehicle_halftrack_non_static", "germanfordtruck", "t34"),
    "weapon": ("weapon_m1garand", "viewmodel_m1garand", "health_medium", "mg42_bipod", "m1garand"),
    "anim": ("parachute_idlea", "parachute_jumpa", "parachute_hita"),
    "material": ("gfx/effects/whitesmoke", "gfx/effects/dark_smoke", "gfx/effects/medium_smoke"),
    "effect": ("smoke/blacksmoke2", "smoke/ash_smoke", "smoke/aftermath1"),
    "hud": ("gfx/hud/hud@compassface", "gfx/hud/hud@compassback",
            "gfx/hud/hud@compasshighlight", "gfx/hud/hud@compass_arrow",
            "gfx/reticle/center_cross", "gfx/reticle/hud@center_dot"),
    "world": ("maps/pathfinder.bsp",),
}
# Validate complete fields even when a registration originated outside the archives.
NAME = re.compile(r"[A-Za-z0-9_#@+.*()'/ -]{1,127}\Z")


def is_hud(name):
    return name.startswith(("ui/", "ui_mp/", "fonts/", "gfx/hud/", "gfx/reticle/",
                            "gfx/icons/", "gfx/2d/", "levelshots/", "gfx/mp_menus/"))


def model_class(name, uses):
    if re.search(r"parachute|animrig_chute", name):
        return "parachute"
    if re.search(r"^c47$|^condor|^stuka|^glider|^vehicle_plane|^static_vehicle_plane|^horsaglider", name):
        return "aircraft"
    if re.search(r"^(static_)?vehicle_(tank|halftrack)", name):
        return "armour"
    if re.search(r"^(static_)?vehicle_.*truck", name):
        return "truck"
    if name.startswith(("vehicle_", "static_vehicle_")) or "script_vehicle" in uses:
        return "vehicle"
    if name.startswith(("character_", "body_", "head_", "basehead")) or "character" in uses:
        return "character"
    if name.startswith(("equipment_", "gear_", "helmet_")):
        return "equipment"
    if name.startswith(("weapon_", "viewmodel_", "turret_", "static_turret_", "ammo_", "health")):
        return "weapon" if not name.startswith("viewmodel_") else "viewmodel"
    if any(x in name for x in ("tree", "grass", "bush", "shrub", "foliage", "plant", "hedge")):
        return "vegetation"
    if any(x in name for x in ("crate", "barrel", "sandbag", "box", "chair", "table", "bench")):
        return "prop"
    return "scenery"


def material_class(name):
    for part in ("compass", "reticle", "smoke", "dust", "fire", "spark", "water",
                 "glass", "fog", "explosion", "decal"):
        if part in name:
            return part
    return "hud" if is_hud(name) else "material"


def describe(key, a):
    """Distinguish possible exercises from actual observed uses."""
    kind = a["kind"]
    uses = set(a.get("uses", ()))
    modes = set(a.get("runtime_modes", ()))
    name = a.get("name", key)
    cls = kind
    if kind == "xmodel":
        name = key.split("/", 1)[-1]
        cls = model_class(name, uses)
        modes.update(("script_model", "lod"))
        if "misc_model" in uses or cls in {"prop", "vegetation", "scenery", "parachute"}:
            modes.add("static")
        if cls in {"truck", "armour", "vehicle", "aircraft", "parachute"} or "script_vehicle" in uses:
            modes.add("vehicle")
        if cls in {"character", "equipment"}:
            modes.add("character")
        if cls in {"weapon", "viewmodel"} or "weapon" in uses:
            modes.add("weapon")
        if cls == "equipment" or "attached" in uses:
            modes.add("attached")
    elif kind == "xanim":
        name = key.split("/", 1)[-1]
        cls = next((v for v in ("facial", "parachute", "death", "reload", "fire", "jump",
                                "crawl", "walk", "run", "prone", "crouch", "stand", "idle")
                    if v in name), "animation")
        modes.add("anim")
    elif kind in ("image", "shader"):
        cls = material_class(name)
        modes.add("hud" if is_hud(name) or "hud" in uses else "material")
    elif kind == "weapon":
        name = key.split("/", 1)[-1]
        if name.startswith("sp/"):
            name = name[3:]
        modes.add("weapon")
    elif kind == "vehicle":
        name = key.split("/", 1)[-1]
        modes.add("vehicle")
    elif kind == "fx":
        name = key.split("/", 1)[-1]
        if name.endswith(".efx"):
            name = name[:-4]
        cls = material_class(name)
        if cls == "material":
            cls = name.partition("/")[0]
        modes.add("effect")
    elif kind == "bsp":
        modes.add("world")
    elif kind == "inline":
        if a.get("soups", 0):
            modes.add("inline")
            if "script_brushmodel" in uses:
                modes.add("script_brushmodel")
        else:
            cls = "collision_only"
    elif kind == "ui":
        modes.add("hud")
    a["class"] = cls
    if kind not in KINDS or a.get("status") == "MISSING":
        modes.clear()
    if modes and (not NAME.fullmatch(name) or ".." in name or name.strip() != name):
        a["scene_skip"] = "unsafe_engine_name"
        modes.clear()
    if modes:
        a["name"] = name
        a["modes"] = sorted(modes)
    return name, modes


def order(item):
    zone, mode, kind, group, name, key = item
    # Group strictly by execution mode, resource type and (for inlines) source BSP.
    modes = list(MODES)
    kinds = list(KINDS)
    if mode == "hud":
        kinds = ["image", "shader", "ui"] + kinds
    elif mode == "effect":
        kinds = ["fx"] + kinds
    elif mode == "material":
        kinds = ["shader", "image"] + kinds
    priorities = FIRST.get(mode, ())
    base = name.rsplit(".", 1)[0] if kind == "image" else name
    rank = priorities.index(base) if base in priorities else len(priorities)
    return zone, modes.index(mode), kinds.index(kind), group, rank, name, key


def build(assets):
    plan = []
    for key, asset in sorted(assets.items()):
        name, modes = describe(key, asset)
        if not modes:
            continue
        kind = asset["kind"]
        group = key.split("#", 1)[0] if kind == "inline" else ""
        for mode in modes:
            plan.append((ZONES[mode], mode, kind, group, name, key))
    return sorted(plan, key=order)


def export(assets, plan, page_size, out):
    counts = collections.Counter()
    with (out / "render_test.tsv").open("wb") as stream, (out / "render_test.idx").open("wb") as index:
        stream.write(b"#render_test_v1\n")
        for (zone, mode, kind, group), chunk in itertools.groupby(plan, key=lambda row: row[:4]):
            rows = list(chunk)
            for n in range(0, len(rows), page_size):
                page = counts[zone]
                counts[zone] += 1
                offset = stream.tell()
                for slot, (_, _, _, _, name, key) in enumerate(rows[n:n + page_size]):
                    row = f"{zone}\t{page}\t{slot}\t{kind}\t{mode}\t{name}\n"
                    stream.write(row.encode("ascii"))
                    assets[key].setdefault("scenes", []).append([zone, page, slot, mode])
                index.write(f"{zone} {page} {offset} {stream.tell() - offset}\n".encode("ascii"))
    return dict(counts)

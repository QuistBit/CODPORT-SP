"""Resolve render_test page coordinates into local model and clip names.

Usage: python -B tools/render_test/inventory_links.py out/inventory.json.gz
The adjacent render_test.links.json records sources, alternative vehicles and
the basis of each decision. suggested_rig requires every track name to bind,
but is not evidence that the game selected that combination or poses correctly.
"""
import argparse
import collections
import gzip
import json
from pathlib import Path
import re


HEADER = "#render_test_links_v2\n"
SAFE = re.compile(r"[a-z0-9_][a-z0-9_./-]*")


def safe(name):
    return bool(SAFE.fullmatch(name) and all(t not in ("", ".", "..") for t in name.split("/")))


def valid(asset):
    return bool(asset and asset.get("archive") and not asset.get("read_error")
                and asset.get("status") != "MISSING")


def refs(asset, field):
    return sorted({dst for role, dst, _ in asset.get("refs", ()) if role == field})


def resolve(report):
    if report.get("schema") != "render_inventory_v1":
        raise ValueError("unrecognized inventory")
    assets = report["assets"]
    bones, roots = {}, {}
    candidates = collections.defaultdict(set)
    for key, asset in sorted(assets.items()):
        if not valid(asset) or asset["kind"] != "xmodel" or not safe(asset["name"]):
            continue
        if key != "xmodel/" + asset["name"] or not asset.get("lods") or asset["lods"][0]["slot"]:
            continue
        lod = asset["lods"][0]["name"]
        parts = assets.get("xmodelparts/" + lod)
        if not valid(parts) or not valid(assets.get("xmodelsurfs/" + lod)):
            continue
        names = parts.get("bones", ())
        if not names or not 1 <= parts.get("roots", 0) <= len(names):
            continue
        if len(set(names)) != len(names) or (not all(names) and names != [""]):
            continue
        roots[key] = names[:parts["roots"]]
        bones[key] = frozenset(names)
        for name in names:
            candidates[name].add(key)

    def name(key):
        return assets[key]["name"]

    def joined(body, child, tag=None):
        if body not in bones or child not in bones or body == child:
            return None
        if tag:
            # The mount is resolved on the parent. Some WeaponDefs use
            # tag_origin for the root of the attached gun.
            if tag not in bones[body] or tuple(roots[child]) not in ((tag,), ("tag_origin",)):
                return None
        elif not set(roots[child]) <= bones[body]:
            return None
        return name(body) + "|" + name(child) + ("@" + tag if tag else "")

    placements = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    weapons, hands, pairs = {}, collections.defaultdict(list), collections.defaultdict(list)
    for key, obj in sorted(assets.items()):
        if not valid(obj):
            continue
        if obj["kind"] == "bsp":
            for ent in obj.get("entities", ()):
                v, m = ent.get("vehicle"), ent.get("model")
                if v and m in bones:
                    placements[v][m][key] += len(ent["indices"])
        elif obj["kind"] == "weapon":
            models = {field: [k for k in refs(obj, field) if k in bones]
                      for field in ("worldmodel", "gunmodel", "handmodel")}
            weapons[key] = models
            for hand in models["handmodel"]:
                for gun in models["gunmodel"]:
                    rig = joined(hand, gun, "tag_weapon")
                    if not rig:
                        continue
                    for role, clip, _ in obj.get("refs", ()):
                        if role.endswith("anim") and clip.startswith("xanim/"):
                            hands[clip].append((key, role, rig, bones[hand] | bones[gun]))
        elif obj["kind"] == "gsc" and key.startswith("character/"):
            bodies = refs(obj, "setmodel")
            if len(bodies) != 1:
                continue
            body = bodies[0]
            for head in refs(obj, "attach"):
                if not head.startswith(("xmodel/head_", "xmodel/basehead")):
                    continue
                rig = joined(body, head)
                if rig:
                    pairs[body].append((key, rig, head))

    # Group equal signatures. Do not equate root-motion-only clips with a
    # matching empty skeleton. Unsupported rows retain their slot and clip.
    signatures = {}
    def suggest(required):
        if required in signatures:
            return signatures[required]
        options = {}
        for body, choices in pairs.items():
            for source, rig, head in choices:
                supplied = bones[body] | bones[head]
                if required <= supplied and ("bip01 pelvis" in required or required & (bones[head] - bones[body])):
                    options[rig] = (len(supplied), source)
        if not options:
            possible = sorted((candidates[x] for x in required), key=len)
            for model in set.intersection(*possible):
                options[name(model)] = (len(bones[model]), model)
        if options:
            choice = min(options, key=lambda x: (options[x][0], x))
            result = ("suggested_rig", choice, {"basis": "bone_names", "source": options[choice][1],
                                                "compatible": len(options)})
        else:
            result = ("unsupported", "-", {"basis": "unmatched_tracks"})
        signatures[required] = result
        return result

    def choose(key, obj):
        kind = obj["kind"]
        if not valid(obj):
            return "unsupported", "-", {"basis": "missing_asset"}
        if kind == "weapon":
            models = weapons[key]
            for role in ("worldmodel", "gunmodel"):
                if len(models[role]) == 1:
                    return "weapon", name(models[role][0]), {"basis": role, "models": models}
            return "unsupported", "-", {"basis": "no_primary_model", "models": models}
        if kind == "vehicle":
            choices = placements.get(key, {})
            if choices:
                best = min(choices, key=lambda m: (-sum(choices[m].values()), m))
                return "vehicle", name(best), {"basis": "bsp_entity", "placements": choices}
            return "unsupported", "-", {"basis": "no_vehicle_model"}
        if kind == "xmodel":
            options = pairs.get(key, ())
            if len({x[1] for x in options}) == 1:
                return "actor", options[0][1], {"basis": "setmodel_attach", "source": options[0][0]}
            return "unsupported", "-", {"basis": "no_unique_character"}
        tracks = obj.get("bones", ())
        required = frozenset(tracks)
        if not tracks or len(tracks) != len(required) or not all(tracks) or obj.get("bone_count") != len(tracks):
            return "unsupported", "-", {"basis": "invalid_or_empty_tracks"}
        exact = [(w, role, rig) for w, role, rig, supplied in hands[key] if required <= supplied]
        if len({x[2] for x in exact}) == 1:
            return "rig", exact[0][2], {"basis": "weapon_anim", "source": exact[0][0], "role": exact[0][1]}
        if not exact and len({row[2] for row in hands[key]}) == 1:
            weapon, role, rig, supplied = hands[key][0]
            if required & supplied:
                return "rig", rig, {"basis": "weapon_anim_partial", "source": weapon,
                                    "role": role, "unmapped": sorted(required - supplied)}
        if hands[key]:
            return "unsupported", "-", {"basis": "weapon_track_mismatch_or_ambiguity"}
        return suggest(required)

    lines, details, counts = {}, {}, collections.Counter()
    for key, obj in sorted(assets.items()):
        if obj["kind"] not in ("weapon", "vehicle", "xanim", "xmodel"):
            continue
        for zone, page, slot, mode in obj.get("scenes", ()):
            if obj["kind"] == "xmodel" and (mode != "character" or key not in pairs):
                continue
            if (not re.fullmatch("[A-Z]", zone) or type(page) is not int or page < 0
                    or type(slot) is not int or not 0 <= slot < 8):
                raise ValueError("bad scene address")
            index = (zone, page, slot)
            if index in lines:
                raise ValueError("duplicate scene address")
            route, model, why = choose(key, obj)
            clip = obj["name"] if obj["kind"] == "xanim" else "-"
            if clip != "-" and not safe(clip):
                route, model, clip, why = "unsupported", "-", "-", {"basis": "invalid_name"}
            subject = obj["name"]
            if not isinstance(subject, str) or not subject.isascii() or not subject.isprintable():
                raise ValueError("invalid catalog name")
            lines[index] = "\t".join(map(str, (*index, subject, route, model, clip))) + "\n"
            details[key] = dict(route=route, model=model, clip=clip, **why)
            counts[route] += 1
    return HEADER + "".join(lines[k] for k in sorted(lines)), {
        "schema": "render_test_links_v2", "counts": dict(counts), "bindings": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--out", type=Path, help="directory, defaults to source directory")
    args = parser.parse_args()
    with gzip.open(args.inventory, "rt", encoding="utf-8") as f:
        manifest, info = resolve(json.load(f))
    out = args.out or args.inventory.parent
    out.mkdir(parents=True, exist_ok=True)
    (out / "render_test.links").write_bytes(manifest.encode("ascii"))
    (out / "render_test.links.json").write_bytes(json.dumps(info, sort_keys=True).encode("utf-8") + b"\n")
    print(json.dumps(info["counts"], sort_keys=True))


if __name__ == "__main__":
    main()

"""Compile original GSC and link map, global and BSP-supplied script dependencies.

Pass PK3s in increasing VFS priority. The final occurrence wins. No extraction,
script execution, executable or asset patches. This is the campaign map linker
profile, without runtime host checks. Pass --script-only to omit all BSP roots.
--audit-decimals builds a non-executable GSC profile which retains out-of-range
integer expressions as text. Affected graphs cannot receive "bound" status.
"""
import argparse
from collections import Counter, defaultdict
import json
import re
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage


def build(path, asan=False, audit_decimals=False):
    stage(path)
    spawn = (CAMPAIGN / "src/game/g_spawn.c").read_text(encoding="utf-8")
    a = spawn.index("qboolean    G_SpawnString(")
    b = spawn.index("char *G_AddSpawnVarToken(")
    c = spawn.index("qboolean G_ParseSpawnVars(", b)
    (path / "inventory_spawn.inc").write_text(
        spawn[a:spawn.index("\n}", a) + 2] + "\n" + spawn[b:spawn.index("\n}", c) + 2],
        encoding="utf-8")
    unit = ROOT / "tools/tests/campaign_script_inventory.c"
    check = ["/Zi", "/fsanitize=address"] if asan else []
    if audit_decimals:
        check.append("/DCOD1_GSC_AUDIT_DECIMALS")
    subprocess.run(["cl", "/nologo", "/W3", "/MT", "/Od", "/std:c11", "/Gy", "/Gw", *check,
                    "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc", "/I.",
                    "/I" + str(CAMPAIGN / "src/game"), "/I" + str(ROOT / "src/game"),
                    unit, unit.with_name("campaign_bsp_roots.c"), ROOT / "src/game/q_shared.c",
                    "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                    "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
    binary = path / "campaign_script_inventory.exe"
    subprocess.run([binary, "--check-profile"], check=True)
    return binary


def canonical(name):
    return name.replace("\\", "/").lower()


def archives(paths):
    modules, catalogs, maps = {}, {}, set()
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = canonical(info.filename)
                stem = key[:-4]
                if key.endswith(".bsp") and key.startswith("maps/") and key.count("/") == 1:
                    maps.add(stem)
                elif key.endswith(".gsc") or (key.startswith("animtrees/") and key.endswith(".atr")):
                    if not 0 < info.file_size <= 1048576:
                        raise ValueError(f"source size out of range for {key}")
                    if key.endswith(".gsc"):
                        modules[stem] = pack.read(info)
                    else:
                        catalogs[stem[10:]] = pack.read(info)
    return modules, catalogs, sorted(maps.intersection(modules))


def item(name, data):
    raw = name.encode("ascii")
    return struct.pack("<II", len(raw), len(data)) + raw + data


def run(exe, payload, *args):
    out = subprocess.run([exe, *args], input=payload, stdout=subprocess.PIPE, check=True)
    return out.stdout.decode("latin1").splitlines()


def scan(exe, modules):
    records, roots = {}, []
    payload = struct.pack("<I", len(modules)) + b"".join(item(k, modules[k]) for k in sorted(modules))
    for line in run(exe, payload):
        tag, *v = line.split("\t")
        if tag == "R":
            roots.append(v[0])
        elif tag == "M":
            m = records[v[0]] = dict(functions={}, calls=[], trees=[], error=None)
        elif tag == "D":
            m["functions"][v[0].lower()] = int(v[1])
        elif tag == "T":
            if v[0] not in m["trees"]:
                m["trees"].append(v[0])
        elif tag == "W":
            owner, line, col, text = v
            if (owner.lower() not in m["functions"] or not text.isdecimal()
                    or int(text) <= 2147483647 or int(line) < 1 or int(col) < 1):
                raise ValueError("unidentified decimal operand")
            m.setdefault("unconverted", []).append(dict(function=owner, line=int(line),
                                                        column=int(col), spelling=text))
        elif tag == "C":
            kind, number, owner, module, name, argc, local, computed = v
            m["calls"].append((int(kind), int(number), owner, canonical(module),
                               name.lower(), int(argc), int(local), int(computed)))
        elif tag == "E":
            m["error"] = " ".join(v)
        elif tag == "S":
            if list(map(int, v)) != [len(m["functions"]), len(m["calls"])]:
                raise ValueError("incomplete audit or ambiguous function names")
        else:
            raise ValueError(f"unrecognized audit record {tag}")
    if records.keys() != modules.keys() or not roots:
        raise ValueError("partial inventory")
    return records, roots


def closure(records, roots):
    # Session enqueues typed qualified calls and references once, in discovery order.
    order = list(dict.fromkeys(roots))
    seen = set(order)
    for k in order:
        if k not in records:
            continue
        for _, _, _, dest, *_ in records[k]["calls"]:
            if dest and dest not in seen:
                order.append(dest)
                seen.add(dest)
    return order


def describe(records, keys):
    labels = Counter()
    problems, extra = [], []
    for source in keys:
        if source not in records:
            problems.append([source, "module unavailable"])
            continue
        row = records[source]
        if row["error"]:
            problems.append([source, row["error"]])
            continue
        labels["compiled"] += 1
        labels["functions"] += len(row["functions"])
        labels["sites"] += len(row["calls"])
        for kind, line, fn, target, name, argc, local, computed in row["calls"]:
            if computed:
                labels["computed"] += 1
            if kind in (15, 16):
                labels["waittill" if kind == 15 else "notify"] += 1
            elif name in ("waittill", "waittillmatch", "notify", "endon"):
                labels[name] += 1
            if not target:
                continue
            labels["qualified"] += 1
            formal = records.get(target, {}).get("functions", {}).get(name)
            if formal is None:
                problems.append([source, fn, line, target, name])
            elif kind == 8:  # function reference, argc is -1
                labels["qualified_references"] += 1
            elif argc < formal:
                labels["omitted_arguments"] += 1
            elif argc > formal:
                extra.append([source, fn, line, target, name, argc, formal])
    return dict(modules=len(keys), **labels, errors=problems, surplus_arguments=extra)

def static_calls(records, group, entry, reached=None):
    # This is a conservative walk of named calls and function references.
    # It cannot identify computed targets or native entry points.
    edges = defaultdict(list)
    for k in group:
        if k not in records:
            continue
        for kind, line, fn, target, name, argc, local, computed in records[k]["calls"]:
            if target or local:
                edges[k, fn.lower()].append((target or k, name))
    if reached is None:
        reached = set()
    todo = [(entry, "main")]
    while todo:
        key = todo.pop()
        module, fn = key
        if key in reached or module not in records or fn not in records[module]["functions"]:
            continue
        reached.add(key)
        todo.extend(edges[key])
    return dict(named_functions=len(reached), named_modules=len({k for k, _ in reached}))


def error_sites(records, group, message):
    hit = re.match(r"line (\d+): (?:unresolved/unsupported (?:native expression )?call )?(\w+)", message)
    if not hit:
        return []
    return [[module, fn, line, name] for module in group
            for _, line, fn, _, name, *_ in records[module]["calls"]
            if line == int(hit[1]) and name == hit[2].lower()]


def bsp_declarations(exe, paths, entries):
    """Use physical entity lumps in VFS priority order. Never open a loose script."""
    maps, weapons = {}, {}
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = canonical(info.filename)
                if key.endswith(".bsp") and key[:-4] in entries:
                    maps[key[:-4]] = path, info
                elif key.startswith("weapons/sp/") and key.count("/") == 2:
                    weapons[key[11:]] = path, info
    result, turrets = {}, {}
    for key in entries:
        if key not in maps:
            raise ValueError(f"{key} BSP unavailable")
        path, info = maps[key]
        with zipfile.ZipFile(path) as pack, pack.open(info) as source:
            header = source.read(272)
            if len(header) != 272 or header[:8] != b"IBSP" + struct.pack("<I", 59):
                raise ValueError(f"{key} BSP version")
            size, start = struct.unpack_from("<II", header, 8 + 29 * 8)
            if not (0 < size <= 1048576 and 272 <= start <= info.file_size - size):
                raise ValueError(f"{key} BSP entity bounds")
            source.seek(start)
            entities = source.read(size)
        if len(entities) != size:
            raise ValueError(f"{key} BSP short read")
        groups = dict(actor=[], node=[], turret=[])
        lines = run(exe, struct.pack("<I", 1) + item(key, entities), "--bsp")
        tag, rows = lines.pop().split("	")
        if tag != "rows" or int(rows) < len(lines):
            raise ValueError(f"{key} incomplete declaration pass")
        for line in lines:
            tag, value = line.split("	")
            groups[tag].append(value)
        actors = list(dict.fromkeys(groups["actor"]))
        nodes = list(dict.fromkeys("animscripts/traverse/" + name for name in groups["node"] if name))
        guns = list(dict.fromkeys(groups["turret"]))
        if max(len(actors), len(nodes), len(guns)) > 32 or len(groups["turret"]) + len(groups["node"]) > 256:
            raise ValueError(f"{key} GAME declaration capacity")
        result[key] = dict(rows=int(rows), actors=actors, traverse=nodes, weapons=guns,
                           requests={k: len(v) for k, v in groups.items()})
        for name in guns:
            if name in turrets:
                continue
            if canonical(name) not in weapons:
                raise ValueError(f"{key} missing turret weapon {name}")
            path, info = weapons[canonical(name)]
            if not 0 < info.file_size < 16384:
                raise ValueError(f"{key} invalid turret weapon size")
            with zipfile.ZipFile(path) as pack:
                turrets[name] = pack.read(info)
    scripts = {}
    if turrets:
        payload = struct.pack("<I", len(turrets)) + b"".join(item(k, v) for k, v in turrets.items())
        for line in run(exe, payload, "--weapons"):
            tag, weapon, module = line.split("	")
            if tag != "weapon" or weapon in scripts:
                raise ValueError("inconsistent turret declarations")
            scripts[weapon] = module
        if turrets.keys() != scripts.keys():
            raise ValueError("partial turret declarations")
    for row in result.values():
        row["turret_scripts"] = {k: scripts[k] for k in row["weapons"]}
    return result


def map_modules(entry, bsp):
    if not bsp:
        return []
    weapons = bsp["turret_scripts"]
    mounts = ([weapons["mg42_bipod_stand"]] if entry == "maps/training" else
              list(dict.fromkeys(script for script in weapons.values() if script)))
    return bsp["traverse"] + bsp["actors"] + mounts


def link(exe, modules, catalogs, records, roots, entry, bsp=None):
    group = closure(records, roots + [entry] + map_modules(entry, bsp))
    trees = list(dict.fromkeys(["generic_human"] + [
        t.lower() for k in group if k in records for t in records[k]["trees"]]))
    summary = describe(records, group)
    if bsp:
        base = set(closure(records, roots + [entry]))
        summary["bsp"] = dict(bsp, extra_modules=[k for k in group if k not in base],
                              unlinked_turret_scripts=sorted(set(bsp["turret_scripts"].values()) - set(group) - {""}))
    reached = set()
    summary.update(static_calls(records, group, entry, reached))
    wide = [dict(site, module=k, named=(k, site["function"].lower()) in reached)
            for k in group for site in records.get(k, {}).get("unconverted", ())]
    if wide:
        summary["unconverted_decimals"] = wide
    summary.update(explicit_modules=len(closure(records, [entry])), trees=trees)
    leaves = []
    missing = [t for t in trees if t not in catalogs]
    present = [t for t in trees if t in catalogs]
    summary.update(missing_catalogs=missing, available_catalogs=len(present))
    if summary["errors"]:
        summary["stage"] = "source"
    elif "generic_human" in missing:
        summary.update(stage="missing catalog", detail=missing)
    elif len(trees) > 64:
        summary["stage"] = "catalog capacity"
    else:
        payload = (struct.pack("<II", len(group), len(present))
                   + b"".join(item(k, catalogs[k]) for k in present)
                   + b"".join(item(k, modules[k]) for k in group))
        implicit = list(dict.fromkeys(map_modules(entry, bsp)))
        payload += struct.pack("<I", len(implicit))
        payload += b"".join(item(k, b"a" if k.startswith("aitype/") else b"m") for k in implicit)
        status, *rows = run(exe, payload, entry)
        tag, *detail = status.split("\t")
        summary["stage"] = tag
        if tag in ("bound", "decimal audit"):
            total = int(detail[3]) if tag == "decimal audit" else 0
            if total != len(wide) or bool(total) != (tag == "decimal audit"):
                raise ValueError(f"{entry} decimal inventory changed during link")
            if int(detail[0]) != summary["functions"]:
                raise ValueError(f"{entry} function count changed during link")
            summary["resolved_handles"] = int(detail[2])
            if int(detail[2]) != sum(3 if k.startswith("aitype/") else 1 for k in implicit):
                raise ValueError(f"{entry} incomplete BSP handles")
            held, leaves, deferred, counts = [], [], [], None
            for line in rows:
                row = line.split("\t")
                if row[0] == "!deferred":
                    _, module, fn, line, column, method, argc, kind = row
                    key = (canonical(module), fn.lower())
                    if key[0] not in group or key[1] not in records[key[0]]["functions"] or not method:
                        raise ValueError(f"{entry} missing compiled receiver origin")
                    deferred.append(dict(module=key[0], function=key[1], line=int(line), column=int(column), kind=kind,
                                         method=method.lower(), argc=int(argc), named=key in reached))
                elif row[0] == "!receivers":
                    if counts is not None:
                        raise ValueError(f"{entry} duplicate receiver summary")
                    counts = list(map(int, row[1:]))
                elif row[0] == "!held":
                    _, module, fn, tree = row
                    if tree not in missing:
                        raise ValueError(f"{entry} held a body with an available catalog")
                    held.append(dict(module=module, function=fn, missing_tree=tree))
                else:
                    leaves.append(row)
            if (not counts or len(counts) != 3 or counts[2] != len(deferred)
                    or counts[0] + counts[1] < counts[2]):
                raise ValueError(f"{entry} incomplete receiver summary")
            summary["receiver_sites"] = counts[0] + counts[1]
            summary["deferred_receivers"] = deferred
            summary["blocked_animation_entries"] = held
            summary.update(animation_entries=int(detail[1]), leaves=len(leaves),
                           clips=len({leaf[2] for leaf in leaves}))
        else:
            summary["detail"] = detail
            if tag == "link":
                summary["matching_sites"] = error_sites(records, group, detail[0])
    return summary, leaves


def report(exe, paths, maps=(), script_only=False):
    modules, catalogs, defaults = archives(paths)
    records, roots = scan(exe, modules)
    results = {}
    entries = [canonical(k).removesuffix(".gsc") for k in maps or defaults]
    physical = {} if script_only else bsp_declarations(exe, paths, entries)
    for entry in entries:
        summary, _ = link(exe, modules, catalogs, records, roots, entry, physical.get(entry))
        results[entry] = summary
    return dict(scope="Static campaign map profile. Computed targets and execution excluded.",
                bsp_declarations=not script_only,
                corpus=describe(records, records), global_roots=roots, maps=results,
                stages=dict(Counter(result["stage"] for result in results.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+")
    parser.add_argument("--map", dest="maps", action="append", metavar="maps/name")
    parser.add_argument("--script-only", action="store_true")
    parser.add_argument("--audit-decimals", action="store_true",
                        help="Keep unresolved decimal operands in a separate, non-executable link report")
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        binary = build(Path(work), args.asan, args.audit_decimals)
        result = report(binary, args.archives, args.maps, args.script_only)
        if args.audit_decimals:
            result["scope"] += " Offline decimal audit. No integer value was assigned to unresolved operands."
    with args.report.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    print(result["stages"])


if __name__ == "__main__":
    main()

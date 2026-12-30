#!/usr/bin/env python3
"""Build a self-contained, private, searchable map of the local visual catalogue."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re

from catalog import CATALOG, STATES, read_catalog
from inventory_links import resolve
from viewer import reviewed


def samples(directory, runs, cases):
    totals = defaultdict(Counter)
    details = defaultdict(list)
    for run in runs:
        for name in CATALOG:
            if (directory / name).read_bytes() != (run / "catalog" / name).read_bytes():
                raise ValueError(f"{run.name} belongs to another catalog")
        for sample in reviewed(run):
            key = sample["case"]
            if key not in cases:
                # Hand-placed tour slots have no page record.
                if re.fullmatch(r"[A-I]/-1/[0-7]", key):
                    continue
                raise ValueError(f"unknown observation {key}")
            status = sample["status"]
            if sample["name"] != cases[key].name or status not in STATES:
                raise ValueError(f"mismatched observation {key}")
            if status in ("PASS", "VERIFIED") and not sample.get("review"):
                raise ValueError(f"no review for {key}")
            totals[key][status] += 1
            details[key].append([run.name, sample["code"], status, sample["flags"]])
    return totals, details


def commands(case):
    if case.kind in ("inline", "bsp"):
        match = re.fullmatch(r"maps/([a-z0-9_]{1,48})\.bsp(?:#\*([1-9][0-9]{0,2}))?", case.name)
        if not match or match[1] == "render_test":
            return ""
        level, n = match.groups()
        if bool(n) != (case.kind == "inline") or n and int(n) >= 510:
            return ""
        mode = f"--inline --inline-range {n} {n} --time 0 1500" if n else "--world"
        return f"python tools/render_test/run.py --port $Port --game $Game --out $Out {mode} --map {level}"
    return "\n".join((f"rt zone {case.zone}", f"rt page {case.page}", f"rt slot {case.slot}",
                      "rt solo 1", "rt cam 1"))


def assemble(directory, runs=()):
    cases = read_catalog(directory)
    with gzip.open(directory / "inventory.json.gz", "rt", encoding="utf-8") as file:
        inv = json.load(file)
    if inv["schema"] != "render_inventory_v1":
        raise ValueError("unrecognized inventory")
    links, _ = resolve(inv)
    if (directory / "render_test.links").read_bytes() != links.encode("ascii"):
        raise ValueError("regenerate render_test.links for this inventory")
    records, stats = inv["assets"], inv["summary"]
    if (stats["scenes"] != len(cases) or stats["resources"] != len(records) or
            stats["pages"] != dict(Counter(zone for zone, _ in
                                           {(x.zone, x.page) for x in cases.values()}))):
        raise ValueError("inventory and catalog size disagree")
    runs = [r.resolve() for r in runs]
    if len(set(r.name for r in runs)) != len(runs):
        raise ValueError("each run needs a distinct label")
    totals, details = samples(directory, runs, cases)
    ids = {key: i for i, key in enumerate(sorted(records))}
    maps = sorted({name for row in records.values() for name in row.get("maps", [])} |
                  {name for name, row in records.items() if row["kind"] == "bsp"} |
                  {x["map"] for x in inv.get("runtime", ()) if x["map"]})
    map_index = {key: i for i, key in enumerate(maps)}
    seen = set()
    rows = []
    observed = defaultdict(list)
    for event in inv.get("runtime", []):
        name = event["path"]
        if name not in records:
            raise ValueError("observation without inventory record")
        observed[name].append([event["map"], event["stage"], event["mode"], event["count"]])
    for key in ids:
        asset = records[key]
        targets = []
        for zone, page, slot, mode in asset.get("scenes", []):
            ref = f"{zone}/{page}/{slot}"
            case = cases.get(ref)
            if (ref in seen or not case or
                    case.identity != (zone, asset["kind"], mode, asset["name"])):
                raise ValueError(f"inventory no longer describes {ref}")
            seen.add(ref)
            targets.append([ref, mode, commands(case), case.link, case.model, case.clip])
        owners = set(asset.get("maps", ()))
        if asset["kind"] == "bsp":
            owners.add(key)
        owners.update(x[0] for x in observed.get(key, ()) if x[0])
        deps = sorted({ids[dst] for _, dst, _ in asset.get("refs", ()) if dst in ids})
        if asset["status"] not in ("MISSING", "NOT_TESTED"):
            raise ValueError(f"unexpected inventory state on {key}")
        rows.append(dict(path=key, kind=asset["kind"], family=asset.get("class", ""),
                         source=asset.get("source", ""), pack=asset.get("archive", ""),
                         reason=asset.get("scene_skip", ""), missing=asset["status"] == "MISSING",
                         maps=sorted(map_index[x] for x in owners), targets=targets,
                         refs=deps, events=observed.get(key, [])))
    if seen != set(cases):
        raise ValueError("catalog has unmapped cases")
    return dict(rows=rows, maps=maps, counts=dict(cases=len(seen), pages=sum(stats["pages"].values()),
                packs=stats["archives"], observed=len(totals), missing=sum(x["missing"] for x in rows)),
                observations=dict(details))


def page(data):
    template = Path(__file__).with_name("catalog_panel.html").read_text(encoding="utf-8")
    token = "<!--LOCAL_ASSETS-->"
    if template.count(token) != 1:
        raise ValueError("bad catalog template")
    # JSON goes inside an inert script element. Never let a virtual name
    # close the element. The client renders every field through textContent.
    raw = json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    return template.replace(token, raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--run", type=Path, action="append", default=[])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.suffix.lower() != ".html":
        parser.error("--out must be a new .html file")
    data = assemble(args.directory, args.run)
    text = page(data)
    with args.out.open("x", encoding="utf-8", newline="\n") as out:
        out.write(text)
    print(json.dumps(data["counts"], sort_keys=True))


if __name__ == "__main__":
    main()

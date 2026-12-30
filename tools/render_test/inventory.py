#!/usr/bin/env python3
"""Read the player's PK3s without unpacking them. Python 3.9+, stdlib only.

    python tools/render_test/inventory.py --game "C:/Games/Call of Duty" --out out
    python tools/render_test/inventory.py --pk3 base.pk3 --pk3 patch.pk3 --out out

Main/*.pk3 is scanned in case-insensitive ascending order. Later entries win.
Use repeated --pk3 to specify the actual loaded set in low-to-high priority order.
--runtime accepts additional UTF-8 JSONL observations, one object per line, e.g.
{"kind":"xmodel","name":"my_model","mode":"vehicle","map":"test","stage":"CGAME"}
Observations do not certify rendering or change the provenance of a packaged file.

inventory.json.gz keys assets by lowercase virtual path. "archive" is the winning
PK3, "shadowed" lists prior sources, "source" identifies a definition inside a
file, refs are [relation, destination, count] and maps are possible consumers
(transitive, not a claim that a script actually executed). Each renderable asset
has scenes [zone, page, slot, mode]. MISSING only asserts an unresolved package
lookup, never a visual failure. Runtime-generated or computed names are recorded
separately. This is a package census, not an emulator for loose files or mods.
render_test.tsv starts with #render_test_v1 LF and has six tab-separated fields
zone, page, slot, kind, mode, engine name. render_test.idx rows are space-separated
zone, page, byte offset, byte length. No header in .idx. Both numbers start at 0.
"""
import argparse
import collections
import contextlib
import gzip
import json
import os
from pathlib import Path
import re
import struct
import tempfile
import zipfile

if __package__:
    from . import inventory_readers as readers, inventory_scene as scenes
else:
    import inventory_readers as readers
    import inventory_scene as scenes


def path_key(raw):
    """Treat input only as a virtual name. Never use it to create a disk path."""
    s = raw.replace("\\", "/").lower()
    if (not s or len(s) > 255 or any(c in s for c in ':";') or
            not s.isprintable() or any(p in ("", ".", "..") for p in s.split("/"))):
        return ""
    return s


def pack_paths(game, explicit):
    if explicit:
        return list(explicit)
    main = next((p for p in game.iterdir() if p.name.lower() == "main" and p.is_dir()), game)
    return sorted((p for p in main.iterdir() if p.is_file() and p.suffix.lower() == ".pk3"),
                  key=lambda p: (p.name.lower(), p.name))


class Catalog:
    def __init__(self):
        self.assets = {}
        self.members = {}
        self.problems = collections.Counter()
        self.references = collections.defaultdict(collections.Counter)
        self.packs = []
        self.pending = collections.defaultdict(set)
        self.radiant = collections.defaultdict(set)
        self.runtime = collections.Counter()

    def issue(self, owner, issue, name=""):
        self.problems[owner, issue, name[:256]] += 1

    def add_pack(self, archive, label):
        count = size = 0
        for info in archive.infolist():
            if info.is_dir() or info.filename.endswith("\\"):
                continue
            count += 1
            size += info.file_size
            path = path_key(info.orig_filename)
            if not path or "\0" in info.orig_filename:
                self.issue(label, "unsafe_member", info.orig_filename)
                continue
            entry = {"archive": label, "spelling": info.filename, "size": info.file_size,
                     "crc32": "%08x" % info.CRC}
            previous = self.assets.get(path)
            if previous is not None:
                owners = previous.pop("shadowed", [])
                entry["shadowed"] = owners + [previous]
            self.assets[path] = entry
            self.members[path] = archive, info
        self.packs.append({"name": label, "files": count, "size": size})

    def add_definition(self, key, src, kind, name):
        record = {"kind": kind, "source": src, "name": name, "status": "NOT_TESTED",
                  "archive": self.assets[src]["archive"]}
        self.assets[key] = record
        return record

    def ref(self, src, role, dest, required=False, count=1):
        if not dest:
            return
        if not dest.startswith("shader:") and not path_key(dest):
            self.issue(src, "unsafe_reference", dest)
            return
        if dest not in self.assets:
            if required:
                self.pending[dest].add(src)
            else:
                self.issue(src, "unresolved_" + role, dest)
                return
        self.references[src][role, dest] += count

    def resource(self, src, role, kind, value, required=True):
        dest = readers.reference_path(kind, value, readers.is_mp(src))
        if not dest:
            self.issue(src, "invalid_" + role, value)
            return ""
        self.ref(src, role, dest, required)
        return dest

    def image(self, src, role, value, required=True):
        base = readers.strip_image(value)
        if not base:
            return
        path = next((base + ext for ext in readers.IMAGE_EXT if base + ext in self.assets), "")
        if path:
            self.ref(src, role, path)
        elif required:
            self.issue(src, "unresolved_image", value)

    def material(self, src, role, value, usage=None):
        base = readers.strip_image(value)
        if not base or base[0] in "$*":
            return ""
        key = "shader:" + base
        if key not in self.assets:
            image = next((base + ext for ext in readers.IMAGE_EXT if base + ext in self.assets), "")
            stype = readers.stype_path(base, usage)
            if stype and stype in self.assets:
                record = self.add_definition(key, stype, "shader", base)
                record["method"] = "stype"
                self.ref(key, "stype", stype)
                if self.assets[stype].get("uses_texture", True):
                    self.image(key, "texture", base)
            elif image and not stype:
                record = self.add_definition(key, image, "shader", base)
                record["method"] = "image"
                self.ref(key, "texture", image)
            else:
                if image:
                    self.ref(src, role + "_image", image)
                self.issue(src, "unresolved_stype" if stype else "unresolved_material", stype or base)
                return ""
        if src:
            self.ref(src, role, key)
        return key

    def scan(self):
        for path, record in self.assets.items():
            record["kind"] = readers.file_kind(path)
            record["status"] = "NOT_TESTED"
        # Typed templates and explicit definitions precede their consumers.
        order = {"stype": 0, "shader_file": 1, "image": 2, "animtree": 3, "weapon": 4}

        def priority(p):
            return order.get(self.assets[p]["kind"], 5), p.startswith("fxshaders/"), p

        for path in sorted(self.members, key=priority):
            record = self.assets[path]
            archive, info = self.members[path]
            try:
                readers.scan_file(self, path, archive, info)
            except (ValueError, EOFError, struct.error, zipfile.BadZipFile, RuntimeError,
                    NotImplementedError, OSError) as exc:
                record["read_error"] = str(exc)[:160]
                self.issue(path, "unreadable_metadata", str(exc))
        for path in sorted(self.members):
            if self.assets[path]["kind"] == "image" and "@" in path:
                base = readers.strip_image(path)
                if readers.stype_path(base) in self.assets and "shader:" + base not in self.assets:
                    self.material("", "implicit", base)
        for dest, sources in sorted(self.pending.items()):
            if dest not in self.assets:
                self.assets[dest] = {"kind": readers.file_kind(dest), "status": "MISSING"}
                for src in sources:
                    self.issue(src, "missing_file", dest)

    def observe(self, source, event):
        if not isinstance(event, dict):
            raise ValueError("not an object")
        fields = [event.get(k, "") for k in ("kind", "name", "mode", "map", "stage")]
        if not all(isinstance(s, str) and len(s) <= 255 and (not s or s.isprintable()) for s in fields):
            raise ValueError("invalid event fields")
        kind, name, mode, map_name, stage = fields
        if kind not in scenes.KINDS or not path_key(name):
            raise ValueError("invalid kind/name")
        if mode and mode not in scenes.ALLOWED[kind]:
            raise ValueError("invalid mode for kind")
        if map_name:
            map_name = readers.reference_path("bsp", map_name)
            if not map_name:
                raise ValueError("invalid map")
        if kind == "shader":
            key = self.material("", "shader", name)
            if not key:
                key = "shader:" + readers.strip_image(name)
        else:
            key = readers.reference_path(kind, name, readers.is_mp(map_name))
            if kind == "image" and key and key not in self.assets:
                stem = readers.strip_image(key)
                key = next((stem + s for s in readers.IMAGE_EXT if stem + s in self.assets), key)
        if not key:
            raise ValueError("bad reference")
        if key not in self.assets:
            self.assets[key] = {"kind": kind, "name": name, "status": "NOT_TESTED",
                                "runtime_only": True}
            self.issue(source, "runtime_only", key)
        record = self.assets[key]
        if record["kind"] != kind:
            raise ValueError("asset type mismatch")
        if map_name in self.assets and self.assets[map_name]["kind"] == "bsp":
            self.ref(map_name, "observed", key)
        if mode:
            record.setdefault("runtime_modes", set()).add(mode)
        self.runtime[key, map_name, stage, mode] += 1

    def import_runtime(self, path):
        with path.open("rb") as stream:
            for i, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    if len(line) > 65536:
                        raise ValueError("line too long")
                    self.observe(path.name, json.loads(line.decode("utf-8-sig")))
                except (ValueError, RecursionError) as exc:
                    self.issue(path.name, "invalid_observation", "%d %s" % (i, exc))

    def resolve(self):
        readers.link_rigs(self)
        consumers = collections.defaultdict(set)
        for key in sorted(self.members):
            if self.assets[key]["kind"] != "bsp":
                continue
            todo = [key]
            while todo:
                src = todo.pop()
                if key in consumers[src]:
                    continue
                consumers[src].add(key)
                todo.extend(dst for _, dst in self.references.get(src, ()))
        for key, asset in self.assets.items():
            if key in consumers:
                asset["maps"] = sorted(consumers[key])
            if key in self.references:
                asset["refs"] = [[rel, dst, n] for (rel, dst), n in sorted(self.references[key].items())]
            for field in ("runtime_modes", "uses"):
                if field in asset:
                    asset[field] = sorted(asset[field])
        return scenes.build(self.assets)

    def report(self, plan, page_size, counts):
        stats = {"archives": len(self.packs), "members": sum(p["files"] for p in self.packs),
                 "files": len(self.members), "resources": len(self.assets),
                 "kinds": dict(collections.Counter(r["kind"] for r in self.assets.values())),
                 "status": dict(collections.Counter(r["status"] for r in self.assets.values())),
                 "issues": dict(collections.Counter(k for _, k, _ in self.problems)),
                 "observations": sum(self.runtime.values()), "scenes": len(plan), "pages": counts}
        return {"schema": "render_inventory_v1", "page_size": page_size, "summary": stats,
                "archives": self.packs, "assets": self.assets,
                "issues": [{"source": a, "reason": b, "name": c, "count": n}
                           for (a, b, c), n in sorted(self.problems.items())],
                "runtime": [{"path": p, "map": m, "stage": s, "mode": k, "count": n}
                            for (p, m, s, k), n in sorted(self.runtime.items())]}


def build(paths, runtime, out, page_size=8):
    if not paths or not 1 <= page_size <= 8:
        raise ValueError("provide at least one PK3 and a page size from 1 to 8")
    catalog = Catalog()
    names = collections.Counter(p.name.lower() for p in paths)
    with contextlib.ExitStack() as stack:
        for i, path in enumerate(paths):
            label = path.name if names[path.name.lower()] == 1 else "%d/%s" % (i, path.name)
            catalog.add_pack(stack.enter_context(zipfile.ZipFile(path)), label)
        catalog.scan()
    for path in runtime:
        catalog.import_runtime(path)
    plan = catalog.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        counts = scenes.export(catalog.assets, plan, page_size, tmp)
        report = catalog.report(plan, page_size, counts)
        with (tmp / "inventory.json.gz").open("wb") as stream:
            with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0, compresslevel=6) as z:
                z.write(json.dumps(report, separators=(",", ":"), sort_keys=True,
                                   allow_nan=False).encode("utf-8"))
        for name in ("inventory.json.gz", "render_test.tsv", "render_test.idx"):
            os.replace(tmp / name, out / name)
    return report["summary"]


def main():
    parser = argparse.ArgumentParser(description="Index installed PK3s and build render_test pages")
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--game", type=Path, help="game root or Main")
    inputs.add_argument("--pk3", type=Path, action="append", help="explicit archive, last wins")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, action="append", default=[], metavar="EVENTS.jsonl")
    parser.add_argument("--page-size", type=int, default=8, choices=range(1, 9))
    args = parser.parse_args()
    try:
        stats = build(pack_paths(args.game, args.pk3), args.runtime, args.out, args.page_size)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()

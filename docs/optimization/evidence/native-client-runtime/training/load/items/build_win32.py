"""Recompile four private CGAME TUs against a completed build_windows.py Win32 build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess

from prepare import ROOT, HERE, make

UNITS = ("cg_info", "cg_main", "cg_syscalls", "cg_weapons")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def arguments(path):
    return [token.replace('"', "") for token in re.findall(r'(?:[^"\s]+|"[^"]*")+', path.read_text(encoding="utf-16"))]


def execute(program, args, name, dest):
    rsp = dest / (name + ".rsp")
    rsp.write_text(subprocess.list2cmdline(args), encoding="utf-16")
    with (dest / (name + ".log")).open("wb") as log:
        subprocess.run([program, "@" + str(rsp)], cwd=dest, stdout=log, stderr=subprocess.STDOUT, check=True)


def build(stock, dest):
    stock, dest = stock.resolve(), dest.resolve()
    if dest.exists() or dest.is_relative_to(stock) or dest.is_relative_to(ROOT):
        raise ValueError("Use a new private output folder outside the checkout and the stock build")
    dest.mkdir(parents=True)
    output = dest / "bin/cgamex86.dll"
    output.parent.mkdir()
    indices = json.loads((ROOT / "tools/windows-x86.json").read_bytes())["cgame"]["compile"]
    versions = json.loads((ROOT / "tools/windows-headers.json").read_bytes())
    versioned = {path for group in versions.values() for path in group}
    frozen, original = stock / "obj/inputs", stock / "obj/cgame"
    patched, manifest = make(frozen)
    linkrsp = original / "link.rsp"
    link = arguments(linkrsp)
    manifest.update(stock_modules={p.name: digest(p) for p in (stock / "bin").iterdir() if p.suffix in (".dll", ".exe")},
                    stock_link_rsp=digest(linkrsp), unchanged_objects={}, units={})
    for name in UNITS:
        rel = "src/cgame/" + name + ".c"
        group_index, group = next((i, g) for i, g in enumerate(indices) if rel in g["sources"])
        rsp = original / f"compile-{group_index}.rsp"
        args = arguments(rsp)
        if args.count(str(frozen / rel)) != 1:
            raise ValueError(f"Compile cohort mismatch for {rel}")
        flags = args[:args.index("/sourceDependencies")]
        revisions = versions.get(group.get("headers"), {})
        deps = json.loads((original / ("dependencies/" + name + ".c.json")).read_text(encoding="utf-8-sig"))["Data"]
        tree = dest / "units" / name
        headers = {}
        for dependency in deps["Includes"]:
            path = Path(dependency)
            if not path.is_relative_to(frozen):
                continue
            header = path.relative_to(frozen).as_posix()
            target = tree / header
            target.parent.mkdir(exist_ok=True, parents=True)
            if header in patched:
                target.write_bytes(patched[header])
            elif header in versioned:
                shutil.copyfile(ROOT / revisions.get(header, header), target)
            else:
                shutil.copyfile(path, target)
            headers[header] = digest(target)
        tu = tree / rel
        tu.parent.mkdir(exist_ok=True, parents=True)
        tu.write_bytes(patched[rel])
        for header in ("item_scope.h", "item_scope.inc"):
            (tu.parent / header).write_bytes((HERE / header).read_bytes())
        obj = dest / (name + ".obj")
        execute("cl", flags + ["/Fo" + str(obj), str(tu)], name, dest)
        old = str(original / obj.name)
        if link.count(old) != 1:
            raise ValueError(f"Expected one old object for {name}")
        link[link.index(old)] = str(obj)
        manifest["units"][name] = dict(response_sha256=digest(rsp), cohort=group_index,
                                       headers=headers, source_sha256=digest(tu), object_sha256=digest(obj))
    before = "/OUT:" + str(stock / "bin/cgamex86.dll")
    if link.count(before) != 1 or any(a.upper().startswith(("/IMPLIB:", "/PDB:", "/MAP:")) for a in link):
        raise ValueError("Review output paths before relinking")
    link[link.index(before)] = "/OUT:" + str(output)
    for token in link:
        path = Path(token)
        if token.lower().endswith(".obj") and path.parent == original:
            manifest["unchanged_objects"][path.name] = digest(path)
    execute("link", link, "link", dest)
    manifest["cgamex86.dll"] = digest(output)
    (dest / "receipt.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    print("Private CGAME", manifest["cgamex86.dll"], "unchanged objects", len(manifest["unchanged_objects"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path)
    parser.add_argument("dest", type=Path)
    opts = parser.parse_args()
    build(opts.stock, opts.dest)

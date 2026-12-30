"""Run render_test in an isolated SP profile per batch. Only local PC game files are read."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

from catalog import CATALOG, read_catalog
from evidence import digest, evidence
from plans import by_page, encode, segments, selection
import static_pages
import bsp_pages

MODULES = ("WolfSP.exe", "cgamex86.dll", "qagamex86.dll", "uix86.dll")
MATRIX = [(800, 600), (960, 540), (960, 600), (1008, 432)]


def store(path, obj):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8",
                                     newline="\n", delete=False) as f:
        tmp = Path(f.name)
        json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    tmp.replace(path)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def batch_seed(text):
    if re.fullmatch(r"[1-9][0-9]{0,9}", text) and int(text) <= 2147483647:
        return int(text)
    raise argparse.ArgumentTypeError("expected a decimal seed from 1 to 2147483647")


def resolution(value):
    m = re.fullmatch(r"([0-9]+)x([0-9]+)", value)
    if m:
        w, h = map(int, m.groups())
        if 320 <= w <= 7680 and 240 <= h <= 4320 and w*h <= 33554432:
            return w, h
    raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT in 320x240..7680x4320")


def assets(game, full=False):
    items = {}
    for p in sorted((game/"Main").iterdir()):
        if p.suffix.lower() == ".pk3" and p.is_file():
            stat = p.stat()
            items[p.name] = {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns}
            if full:
                h = hashlib.sha256()
                with p.open("rb") as f:
                    for part in iter(lambda: f.read(1024*1024), b""):
                        h.update(part)
                items[p.name]["sha256"] = h.hexdigest()
    if "pak0.pk3" not in {n.lower() for n in items}:
        raise ValueError("--game must contain Main/pak0.pk3")
    return items


def identify(port):
    paths = [*MODULES, "main/maps/render_test.bsp", *("main/"+n for n in CATALOG)]
    hashes = {p: digest((port/p).read_bytes()) for p in paths}
    info = port/"manifest.json"
    source = None
    if info.exists():
        manifest = load(info)
        if any(manifest["files"][p]["sha256"] != h for p, h in hashes.items()):
            raise ValueError("the installed files differ from their Lite manifest")
        source = manifest["source"]
    return dict(files=hashes, source=source)


def command(args, folder, size, bsp=None, *, scenario=None):
    port, game = args.port, args.game
    opts = dict(dedicated=0, fs_basepath=port, fs_homepath=folder, fs_cdpath=game,
                fs_game="main", vm_game=0, vm_cgame=0, vm_ui=0,
                logfile=2, com_introplayed=1, r_fullscreen=0, r_mode=-1,
                r_customwidth=size[0], r_customheight=size[1], r_ignorehwgamma=1, r_picmip=0,
                sv_fps=20, con_notifytime=0,
                rt_trace=1, rt_batch=1, rt_exit=1)
    if getattr(args, "seed", None) is not None:
        if bsp is not None or scenario:
            raise ValueError("--seed requires a render_test batch")
        opts["rt_seed"] = args.seed
    if scenario:
        if bsp or scenario[0] not in (1, 2):
            raise ValueError("live checks require the diagnostic arena")
        opts.pop("rt_batch")
        opts.update(rt_scenario=scenario[0], rt_subject=scenario[1], rt_trace=2)
    if args.software:
        # Only use a driver supplied by the tester in their own port directory.
        opts.update(r_allowSoftwareGL=1, r_glDriver=port/"opengl32.dll")
    if args.native_view:
        opts["r_cod1NativeXModel"] = 3
    if args.static:
        opts["rt_static"] = 1
    if args.drop:
        opts["rt_drop"] = 1
    if args.fog:
        opts["rt_fog"] = 1
    if args.tga:
        opts["rt_tga"] = 1
    if args.hud != 1:
        opts["rt_hud"] = args.hud
    if args.settle or args.drop:
        opts["rt_settle"] = args.settle or 1250
    cmd = [str(port/MODULES[0])]
    for k, v in opts.items():
        if re.search(r'[";\r\n+]', str(v)):
            raise ValueError("the engine command line cannot represent this path")
        cmd.extend(["+set", k, str(v)])
    if bsp_pages.requested(args) != (bsp is not None):
        raise ValueError("the BSP mode and installed map binding must agree")
    start = "+spdevmap" if scenario and scenario[0] == 1 else "+spmap"
    cmd.extend(bsp_pages.arguments(bsp) if bsp else [start, "render_test"])
    encoding = "mbcs" if os.name == "nt" else "utf-8"
    encoded = subprocess.list2cmdline(cmd[1:]).encode(encoding)
    if len(opts) >= 30 or len(encoded) >= 1024:
        raise ValueError("engine launch line exceeds its limits, use shorter paths")
    return cmd


def run_child(args, folder, cmd, timeout):
    env = os.environ.copy()
    if args.software:
        env["GALLIUM_DRIVER"] = "llvmpipe"
    startup = None
    if os.name == "nt" and not args.visible:
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = subprocess.SW_HIDE
    start = time.monotonic()
    with (folder/"stdout.txt").open("xb") as log:
        proc = subprocess.Popen(cmd, cwd=args.port, env=env, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT, startupinfo=startup)
        timed_out = False
        try:
            proc.wait(timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            # Even on Ctrl+C, only touch this run's own direct child.
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
    meta = dict(pid=proc.pid, exit_code=proc.returncode, timed_out=timed_out,
                seconds=round(time.monotonic()-start, 3))
    store(folder/"process.json", meta)
    return meta


def run_batch(args, folder, size, plan, pages, key, reference, packet=None, static_sha=None, bsp=None):
    home = folder/"main"
    home.mkdir(parents=True)
    (home/"wolfconfig.cfg").write_bytes(b"// private render_test profile\r\n")
    (home/"render_test.plan").write_bytes(encode(plan, pages))
    cmd = command(args, folder, size, bsp)
    launch = dict(key=key, command=cmd, resolution=size)
    if bsp:
        with (home/bsp_pages.MARKER).open("xb") as target:
            target.write(bsp_pages.marker(bsp))
        launch["bsp"] = bsp
    if args.static:
        launch["static_archive"] = static_pages.install(home, packet, static_sha)
        launch["static_map"] = static_sha
    store(folder/"launch.json", launch)
    timeout = args.timeout or (90 + (12 + (args.settle or 0)//1000)*len(plan))
    meta = run_child(args, folder, cmd, timeout)
    try:
        record = evidence(home, pages, reference, size, static=args.static, bsp=bsp, fog=args.fog, seed=args.seed)
    except (OSError, UnicodeError, KeyError, ValueError) as exc:
        record = dict(schema="render_test_evidence_v1", complete=False, shots=[],
                      errors=[dict(reason="capture-error", detail=str(exc))])
    if meta["exit_code"] or meta["timed_out"]:
        record["complete"] = False
        record["errors"].append(dict(reason="process-failed", **meta))
    if bsp:
        record["bsp"] = bsp
        if not bsp_pages.current(home, bsp, record):
            record["complete"] = False
            record["errors"].append(dict(reason="private-map-binding-changed"))
    if args.static:
        record["static_archive"] = launch["static_archive"]
        record["static_map"] = static_sha
        if not static_pages.current(home, static_sha, record["static_archive"]):
            record["complete"] = False
            record["errors"].append(dict(reason="static-archive-changed"))
    record["key"] = key
    store(folder/"evidence.json", record)
    return record


def is_current(folder, key, data, static_sha=None, bsp=None, seed=None):
    try:
        record = load(folder/"evidence.json")
        home = folder/"main"
        return (record["key"] == key and record["complete"] and record.get("rt_seed") == seed and
                bsp_pages.current(home, bsp, record) and
                record.get("static_map") == static_sha and
                static_pages.current(home, static_sha, record.get("static_archive")) and
                record["console_sha256"] == digest((home/"console.log").read_bytes()) and
                (home/"render_test.plan").read_bytes() == data and
                all(digest((home/"screenshots"/(x["shot"]["label"]+Path(x["path"]).suffix)).read_bytes())
                    == x["image"]["sha256"] for x in record["shots"]))
    except (OSError, KeyError, TypeError, ValueError):
        return False


def execute(args):
    port, game, out = (getattr(args, k).resolve() for k in ("port", "game", "out"))
    args.port, args.game, args.out = port, game, out
    if (out == port or out == game or out.is_relative_to((game/"main").resolve())
            or out.is_relative_to((port/"main").resolve())):
        raise ValueError("use a new output directory outside Main")
    if args.software and not (port/"opengl32.dll").is_file():
        raise ValueError("--software needs the tester's local opengl32.dll in --port")
    cases = read_catalog(port/"main")
    pages = by_page(cases)
    inspect_bsp = bsp_pages.requested(args)
    if args.seed is not None and inspect_bsp:
        raise ValueError("--seed requires a render_test batch")
    if args.fog and inspect_bsp:
        raise ValueError("--fog is available on render_test only")
    if args.map and not inspect_bsp:
        raise ValueError("--map requires --world or --inline")
    if inspect_bsp:
        shots = bsp_pages.select(pages, args)
    else:
        shots = static_pages.static_selection(pages, args) if args.static else selection(pages, args)
    args.native_view = any(s.anim.lower().startswith("view/") for s in shots)
    sizes = MATRIX if args.aspects else args.resolution
    split = static_pages.static_segments if args.static else segments
    chunks = list(bsp_pages.split(shots, pages, args.batch, args.pages_per_batch) if inspect_bsp
                  else split(shots, args.batch, args.pages_per_batch))
    if args.settle is not None and not 350 <= args.settle <= 6000:
        raise ValueError("--settle 350..6000 ms")
    if args.timeout is not None and args.timeout <= 0:
        raise ValueError("timeout must be positive")
    if len(set(sizes)) != len(sizes):
        raise ValueError("duplicate resolution")
    inputs = identify(port)
    original = assets(game, args.hash_pk3)
    settings = dict(hud=args.hud, drop=args.drop, settle=args.settle, software=args.software, tga=args.tga)
    if args.seed is not None:
        settings["rt_seed"] = args.seed
    if args.fog:
        settings["rt_fog"] = 1
    if inspect_bsp:
        settings["bsp_maps"] = bsp_pages.sources(game, chunks, pages)
    if args.static:
        settings["static_maps"] = [digest(static_pages.page_bsp(rows, pages)) for rows in chunks]
    if args.native_view:
        settings["r_cod1NativeXModel"] = 3
    if args.software:
        settings["driver"] = digest((port/"opengl32.dll").read_bytes())
    spec = dict(schema="render_test_run_v1", port=inputs, archives=original,
                settings=settings, compare=str(args.compare.resolve()) if args.compare else None,
                resolutions=[list(s) for s in sizes],
                chunks=[digest(encode(rows)) for rows in chunks])
    total = len(shots)*len(sizes)
    print(f"{total} shots, {len(sizes)*len(chunks)} processes, {len(cases)} catalog rows", flush=True)
    if args.compare:
        baseline = load(args.compare/"run.json")
        if args.compare.resolve() == out or any(baseline.get(k) != spec[k] for k in
                ("schema", "settings", "resolutions", "chunks", "archives")):
            raise ValueError("use a separate baseline with the same game, settings and plans")
        for item in CATALOG:
            name = "main/"+item
            if baseline["port"]["files"].get(name) != inputs["files"][name]:
                raise ValueError("the catalog differs from the baseline")
    if args.dry_run:
        for i, batch in enumerate(chunks[:6]):
            print(i, len(batch), batch[0].label, "..", batch[-1].label)
        if inspect_bsp:
            for bsp in settings["bsp_maps"]:
                command(args, out/"1008x432"/"0000-1", sizes[0], bsp)
        else:
            command(args, out/"1008x432"/"0000-1", sizes[0])
        return 0
    if os.name != "nt":
        raise RuntimeError("launch this Windows x86 build from Windows Python")
    if out.exists() and any(out.iterdir()):
        if not args.resume or load(out/"run.json") != spec:
            raise ValueError("select an empty --out or resume the same run with --resume")
    else:
        out.mkdir(parents=True, exist_ok=True)
        store(out/"run.json", spec)
        # Retain exact case identities even if the user's installed version changes.
        (out/"catalog").mkdir()
        for item in CATALOG:
            shutil.copyfile(port/"main"/item, out/"catalog"/item)
    index = {}
    failures = 0
    for size in sizes:
        fmt = "%dx%d" % size
        for i, plan in enumerate(chunks):
            key = f"{fmt}/{i:04d}"
            directory = out/fmt
            directory.mkdir(exist_ok=True)
            data = encode(plan)
            bsp = settings["bsp_maps"][i] if inspect_bsp else None
            static_sha = settings["static_maps"][i] if args.static else None
            previous = sorted(directory.glob(f"{i:04d}-*"))
            valid = next((p for p in reversed(previous) if is_current(p, key, data, static_sha, bsp, args.seed)), None)
            if args.resume and valid:
                folder = valid
                print(key, "retaining verified captures")
            else:
                required = len(plan)*size[0]*size[1]*(3 if args.tga else 1)
                packet = None
                if args.static:
                    packet = static_pages.pack(static_pages.page_bsp(plan, pages))
                    required += len(packet)
                if shutil.disk_usage(out).free < required + 64*1024*1024:
                    raise RuntimeError(f"insufficient disk space before {key}. Resume with --resume.")
                attempt = max((int(d.name.split("-")[-1]) for d in previous), default=0)+1
                folder = directory/f"{i:04d}-{attempt:03d}"
                ref = None
                if args.compare:
                    prior = load(args.compare/"index.json").get(key)
                    if prior:
                        ref = (args.compare/prior/"main").resolve()
                        if not ref.is_relative_to(args.compare.resolve()):
                            raise ValueError("baseline attempt points outside the selected run")
                        if (ref/"render_test.plan").read_bytes() != data:
                            raise ValueError(f"comparison plan differs at {key}")
                    if not prior:
                        raise ValueError(f"baseline lacks {key}")
                    old = load(ref.parent/"evidence.json")
                    if not old["complete"] or not is_current(ref.parent, key, data, static_sha, bsp):
                        raise ValueError(f"baseline incomplete or modified at {key}")
                print(key, len(plan), "shots", flush=True)
                record = run_batch(args, folder, size, plan, pages, key, ref, packet, static_sha, bsp)
                if not record["complete"]:
                    print("INCOMPLETE", key, record["errors"][:2], flush=True)
                    failures += 1
            index[key] = folder.relative_to(out).as_posix()
            store(out/"index.json", index)
            if failures and not args.keep_going:
                break
        if failures and not args.keep_going:
            break
    if identify(port) != inputs or assets(game, args.hash_pk3) != original:
        raise RuntimeError("port inputs or original archive metadata changed during capture")
    from reports import summarize
    summarize(out)
    return 1 if failures else 0


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("port", "game", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    p.add_argument("--plan", type=Path, help="custom render_test.plan, 1..256 unique rows")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inline", action="store_true", help="inspect zone A/B *n brushes in their own SP BSP")
    mode.add_argument("--world", action="store_true", help="inspect zone I installed SP BSPs without a mission")
    mode.add_argument("--static", action="store_true",
                   help="capture A or I XModels as world misc_model, one layout per process (LOD0 only)")
    p.add_argument("--inline-range", type=int, nargs=2, metavar=("FIRST", "LAST"),
                   help="only BSP brush handles in this inclusive range, requires --inline")
    p.add_argument("--map", metavar="LEVEL", help="one installed SP level with --world or --inline")
    p.add_argument("--zone", type=str.upper, help="one or more zone letters, e.g. DE")
    which = p.add_mutually_exclusive_group()
    which.add_argument("--page", type=int)
    which.add_argument("--all", action="store_true", help="stream catalog pages instead of built-in scenes")
    p.add_argument("--kind", help="restrict to a resource type and isolate each match")
    p.add_argument("--name", help="match a resource name exactly, case-insensitive")
    p.add_argument("--each", action="store_true", help="individual captures instead of one per page")
    p.add_argument("--slot", type=int, default=-1)
    p.add_argument("--time", type=int, nargs="+", default=[850], help="one or more pose times in ms")
    p.add_argument("--camera", type=int, nargs="+", default=[1])
    p.add_argument("--distance", type=int, default=0)
    p.add_argument("--angle", type=int, default=-361)
    p.add_argument("--height", type=int, default=-801, help="camera height override")
    p.add_argument("--anim", default="-")
    p.add_argument("--overlay", action="store_true")
    p.add_argument("--hud", type=int, choices=[0, 1, 2], default=1)
    p.add_argument("--background", type=int, nargs="+", default=[0])
    p.add_argument("--seed", type=batch_seed, help="seed GAME once per fresh render_test batch (1..2147483647)")
    p.add_argument("--drop", action="store_true", help="request physical drops for weapon definitions")
    p.add_argument("--fog", action="store_true", help="require the range's 0..480 CoD fog target in each view")
    p.add_argument("--settle", type=int, help="minimum real GAME settling time in ms")
    screen = p.add_mutually_exclusive_group()
    screen.add_argument("--resolution", type=resolution, nargs="+", default=[(960, 540)])
    screen.add_argument("--aspects", action="store_true", help="4:3, 16:9, 16:10, 21:9")
    p.add_argument("--tga", action="store_true")
    p.add_argument("--batch", type=int, default=32, help="maximum frames per process")
    p.add_argument("--pages-per-batch", type=int, default=8)
    p.add_argument("--software", action="store_true", help="opt in to an app-local Mesa driver")
    p.add_argument("--visible", action="store_true")
    p.add_argument("--timeout", type=int, help="wall clock seconds per process")
    p.add_argument("--keep-going", action="store_true", help="record failed batches and proceed")
    p.add_argument("--hash-pk3", action="store_true", help="also read and hash complete PK3 files before/after")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--compare", type=Path, help="a prior run with identical plans and resolutions")
    return p


if __name__ == "__main__":
    try:
        sys.exit(execute(parser().parse_args()))
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        sys.exit(str(error))

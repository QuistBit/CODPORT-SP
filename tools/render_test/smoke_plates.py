"""Capture smoke/blacksmokelinger twice on the native render_test range.

Use --port for the folder containing the Windows x86 modules, --game for the
installed game root and --out for a new folder outside both. The catalog is
read from PORT/main unless --catalog points to a separate generated catalog.
No mission scripts, downloaded files or private build receipts are required.

The default G wall at x=2362 clears the moving smoke at 3200 ms. Use
--wall-x 2290 to reproduce the original range's depth intersection.
Each private home gets a generated map containing just one change of front
material relative to its selected wall layout. Seven TGA captures per plate
cover two inactive controls, four live ages and an independent 530 ms repeat.

Use --dry-run to check the plan without launching or writing files. Results
are diagnostic observations only. Visual status remains NOT_TESTED.
"""
import argparse
import hashlib
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import sys

import build_map
from catalog import CATALOG, read_catalog
import evidence
import plans
import run
import smoke_pixels
import static_pages

NAME = "smoke/blacksmokelinger"
SHADER = "gfx/effects/whitesmoke"
ACTIVE = (530, 1250, 2500, 3200)
END = 6031
SIZE = 640, 480
SEED = 2003
FX_HEIGHT = 188
WALLS = (2362, 2290)
PLATES = ("d", "l")


def require(ok, message):
    if not ok:
        raise ValueError(message)


class WallRange(build_map.Range):
    """Relocate both G boxes as units, including their ordinary brush collision."""
    originals = {((2290, 1460, 0), (2300, 2048, 320)): "l",
                 ((2290, 2048, 0), (2300, 2636, 320)): "d"}

    def __init__(self, wall_x):
        super().__init__()
        require(wall_x in WALLS, "unsupported wall position")
        self.wall_x = wall_x
        self.boxes = {}
        self.fronts = {}

    def box(self, lo, hi, material, **kw):
        plate = self.originals.get((tuple(lo), tuple(hi)))
        if plate:
            lo, hi = (self.wall_x, *lo[1:]), (self.wall_x+10, *hi[1:])
            self.boxes[(lo, hi)] = plate
        super().box(lo, hi, material, **kw)

    def face(self, lo, hi, axis, sign, material, **kw):
        plate = self.boxes.get((tuple(lo), tuple(hi)))
        if plate and axis == 0 and sign == -1:
            require(plate not in self.fronts and not kw.get("inside"), "unexpected wall front")
            self.fronts[plate] = len(self.parts[6]), material
        super().face(lo, hi, axis, sign, material, **kw)


def maps(wall_x):
    world = WallRange(wall_x).world()
    require(set(world.fronts) == set(PLATES), "G wall layout changed")
    raw = bytes(world.parts[6])
    result = {}
    for key, other in (("d", "l"), ("l", "d")):
        offset, old = world.fronts[other]
        target = world.fronts[key][1]
        # Range.face writes the surface material as the leading uint16.
        require(old != target and struct.unpack_from("<H", raw, offset)[0] == old,
                "unexpected G wall material")
        world.parts[6] = bytearray(raw)
        struct.pack_into("<H", world.parts[6], offset, target)
        result[key] = world.serialize(), build_map.MATERIALS[target][0]
    return result


def selection(directory, first):
    cases = read_catalog(directory)
    matches = [e for e in cases.values() if
               (e.zone, e.kind, e.mode, e.name) == ("G", "fx", "effect", NAME)]
    require(len(matches) == 1, "expected exactly one blacksmokelinger FX in G")
    subject = matches[0]
    pages = plans.by_page(cases)
    require(first in ACTIVE, "invalid initial phase")
    ages = [0, first, *(age for age in ACTIVE if age != first), END, 530]
    shots = [plans.Shot("smoke_"+("repeat" if i == len(ages)-1 else str(age)),
                        "G", subject.page, subject.slot, camera=1, ms=age, solo=1,
                        angle=0, distance=256, height=32, overlay=0)
             for i, age in enumerate(ages)]
    data = plans.encode(shots, pages)
    require(plans.decode(data, pages) == shots, "plan roundtrip failed")
    return pages, shots, data


def command(args, folder):
    cmd = run.command(args, folder, SIZE)
    cmd[-2:-2] = ["+set", "rt_fxheight", str(FX_HEIGHT), "+set", "r_cod1FxTrace", "1",
                  "+set", "r_cod1ImageTrace", "1"]
    enc = "mbcs" if os.name == "nt" else "utf-8"
    width = len(subprocess.list2cmdline(cmd[1:]).encode(enc))
    require(width < 1024 and cmd.count("+set") < 30, "use shorter paths for the engine")
    return cmd


def observations(sample, events, shot):
    label = shot.label
    frame = sample["camera"]
    require(len(sample["cases"]) == 1 and sample["cases"][0]["case"] == shot.key,
            label+" subject mismatch")
    client = sample["cases"][0].get("client") or {}
    serial = frame.get("serial")
    live = int(shot.ms in ACTIVE)
    require(sample["path"] == f"screenshots/{label}.tga" and serial and int(serial) > 0
            and frame.get("shaderClock") == str(shot.ms) and frame.get("fog") == "0"
            and frame.get("traceVersion") == "2", label+" invalid clock or capture")
    pitch = math.radians(5)
    origin = (2048 - shot.distance*math.cos(pitch), 2048,
              FX_HEIGHT + shot.height + shot.distance*math.sin(pitch))

    def close(key, expected):
        got = tuple(float(x) for x in frame.get(key, "").split(","))
        return len(got) == 3 and all(abs(x-y) < .11 for x, y in zip(got, expected))

    require(close("origin", origin) and close("angles", (5, 0, 0)), label+" camera mismatch")
    require(client.get("name") == NAME and client.get("kind") == "fx"
            and client.get("route") == ("efx-clock" if live else "efx-inactive")
            and client.get("accepted") == str(live) and int(client.get("handle", 0)) > 0,
            label+" unexpected EFX registration or client route")
    clocks = [e for e in events if sample["select_line"] < e["line"] < client["line"]
              and e["stage"] == "efx-clock" and e.get("serial") == serial
              and e.get("page") == str(shot.page) and e.get("slot") == str(shot.slot)]
    require(len(clocks) == 1 and clocks[0].get("name") == NAME
            and clocks[0].get("live") == str(live) and clocks[0].get("age") == str(shot.ms)
            and clocks[0].get("up") == "0" and float(clocks[0].get("z", -1)) == FX_HEIGHT,
            label+" mismatched EFX serial, phase, height or liveness")
    return dict(label=label, age=shot.ms, serial=serial, clock=clocks[0], client=client,
                view=frame, sha256=sample["image"]["sha256"], path=sample["path"],
                saved_line=sample["saved_line"])


def traces(log, rows):
    """The renderer reports a stage only once. Keep its actual shot window."""
    uploads, draws, warnings = [], [], []

    def material(s):
        return s.lower().replace("\\", "/").removesuffix(".tga")

    for line, text in enumerate(log.splitlines(), 1):
        if "CoD1 image pixels:" in text:
            fields = dict(re.findall(r"([\w/]+)=([^ ]+)", text))
            if material(fields.get("name", "")) == SHADER and fields.get("level") == "0":
                uploads.append(dict(line=line, **{k: v for k, v in fields.items()
                                                  if k not in ("rgbMin", "rgbMax")}))
        if "CoD1 FX draw:" not in text:
            continue
        d = dict(re.findall(r"([\w/]+)=([^ ]+)", text))
        if SHADER not in (material(d.get("shader", "")), material(d.get("image", ""))):
            continue
        d["line"] = line
        draws.append(d)
        row = next((r for r in rows if r["client"]["line"] < line < r["saved_line"]
                    and r["age"] in ACTIVE), None)
        if row:
            d["in_shot_window"] = row["label"]
            ms = row["age"]
            # The root particle starts after 0..30 ms, lives 4..6 seconds
            # and fades from 1 to 0. Allow one byte for rounding.
            lo, hi = int(255*(1-ms/4000))-1, int(255*(1-(ms-30)/6000))+1
            d["expected_vertex_byte_bounds"] = [lo, hi]
            alpha = d.get("vertexAlpha", "").split("..")
            if len(alpha) != 2 or alpha[0] != alpha[1] or not all(
                    a.isdigit() and lo <= int(a) <= hi for a in alpha):
                warnings.append("unexpected-vertex-alpha")
        names = d.get("name/cache/gl", "").split("/")
        if not (len(names) == 3 and len(set(names)) == 1 and names[0].isdigit()
                and int(names[0]) > 0):
            warnings.append("texture-binding-mismatch")
        if (d.get("default") != "0" or material(d.get("image", "")) != SHADER
                or material(d.get("shader", "")) != SHADER or d.get("tex2D") != "1"
                or d.get("env") != "0x2100" or d.get("blend") != "1,0x302,0x303"
                or not d.get("alphaTest", "").startswith("0,") or d.get("depth") != "1,0"):
            warnings.append("unexpected-stage-or-blending")
        if int(d.get("alphaBits", -1)) <= 0:
            warnings.append("alpha-bits-missing-or-unknown")
    if len(draws) != 1 or draws[0].get("in_shot_window") != rows[1]["label"]:
        warnings.append("ambiguous-or-absent-first-draw")
    cpu = [u for u in uploads if u.get("phase") in ("upload-input", "upload-native-input")]
    if not cpu:
        warnings.append("missing-upload-trace")
    for u in cpu:
        if not re.fullmatch(r"[0-9a-fA-F]{8}", u.get("rgbaFNV", "")):
            warnings.append("missing-upload-fingerprint")
        if (int(u.get("alphaZero", 0)) <= 0 or int(u.get("alpha255", 0)) <= 0 or
                int(u["alphaZero"])+int(u["alpha255"]) >= int(u.get("pixels", 0))):
            warnings.append("missing-transparent-graded-or-solid-texels")
    return dict(draws=draws, uploads=uploads, warnings=sorted(set(warnings)))


def hashes(directory, names):
    files = {}
    for name in names:
        h = hashlib.sha256()
        with (directory/name).open("rb") as f:
            for data in iter(lambda: f.read(1024*1024), b""):
                h.update(data)
        files[name] = h.hexdigest()
    return files


def snapshot(args):
    names = list(run.MODULES)
    if args.software:
        names.append("opengl32.dll")
        if (args.port/"libgallium_wgl.dll").is_file():
            names.append("libgallium_wgl.dll")
    catalog = hashes(args.catalog, CATALOG)
    if (args.port/"manifest.json").is_file():
        packaged = run.identify(args.port)
        require(all(packaged["files"]["main/"+k] == v for k, v in catalog.items()),
                "catalog differs from the installed manifest")
    return dict(catalog=catalog, modules=hashes(args.port, names),
                archives=run.assets(args.game, args.hash_pk3))


def inspect(home, pages, shots, key):
    record = evidence.evidence(home, pages, requested_size=SIZE, seed=SEED)
    run.store(home.parent/"evidence.json", record)
    require(record["complete"], key+" incomplete capture "+str(record["errors"])[:400])
    raw = (home/"console.log").read_bytes()
    require(evidence.digest(raw) == record["console_sha256"], key+" console changed")
    log = raw.decode("latin1")
    events = list(evidence.events(log))
    rows = [observations(sample, events, shot)
            for sample, shot in zip(record["shots"], shots)]
    require(len(set(r["serial"] for r in rows)) == len(shots), key+" reused or absent serial")
    return dict(rows=rows, trace=traces(log, rows), log_sha256=record["console_sha256"])


def capture(args, key, spec, packet, plan, pages, shots):
    branch = args.out/key
    home = branch/"main"
    home.mkdir(parents=True)
    for name in CATALOG:
        with (home/name).open("xb") as target:
            target.write((args.catalog/name).read_bytes())
    with (home/"wolfconfig.cfg").open("xb") as target:
        target.write(b"// private render_test profile\r\n")
    with (home/"render_test.plan").open("xb") as target:
        target.write(plan)
    require(hashes(home, CATALOG) == spec["inputs"]["catalog"], "catalog staging mismatch")
    meta = spec["plates"][key]
    checksum = static_pages.install(home, packet, meta["bsp_sha256"])
    require(checksum == meta["archive_sha256"], "private map staging mismatch")
    run.store(branch/"launch.json", meta)
    proc = run.run_child(args, branch, meta["command"], args.timeout)
    require(proc["exit_code"] == 0 and not proc["timed_out"], key+" process failure")
    require(static_pages.current(home, meta["bsp_sha256"], checksum), "private map changed")
    require((home/"render_test.plan").read_bytes() == plan and
            hashes(home, CATALOG) == spec["inputs"]["catalog"], "capture inputs changed")
    return inspect(home, pages, shots, key)


def match_stages(plates):
    """The two-plate estimate needs the same source colour, opacity and texture."""
    a, b = [plates[k]["trace"] for k in PLATES]
    if len(a["draws"]) == len(b["draws"]) == 1:
        # Handles and absolute log line numbers may differ across processes.
        fields = ("in_shot_window", "shader", "image", "stage", "unit", "tex2D", "format",
                  "alphaBits", "wrap", "filter", "env", "gen", "rgb", "vertexAlpha",
                  "blend", "alphaTest", "depth")
        for field in fields:
            require(a["draws"][0].get(field) == b["draws"][0].get(field),
                    "incompatible smoke draw field "+field)

    def textures(trace):
        return [tuple(u.get(key) for key in ("phase", "size", "format", "rgbaFNV", "alpha"))
                for u in trace["uploads"] if u.get("phase", "").startswith("upload")]

    left, right = textures(a), textures(b)
    if left and right:
        require(left == right, "smoke texture upload differs between plates")


def measure(out, plates):
    """Bind the unmodified TGA files to their own log receipts before comparing."""
    match_stages(plates)
    lookup = {k: {r["label"]: r for r in plates[k]["rows"]} for k in PLATES}
    views = {(r["view"]["origin"], r["view"]["angles"])
             for k in PLATES for r in plates[k]["rows"]}
    require(len(views) == 1, "camera drift between plates")
    phases = {}
    for age in ACTIVE:
        labels = {"empty": "smoke_0", "smoke": f"smoke_{age}", "repeat_empty": f"smoke_{END}"}
        if age == 530:
            labels["repeat_smoke"] = "smoke_repeat"
        pairs = {role: [out/k/"main"/lookup[k][label]["path"] for k in PLATES]
                 for role, label in labels.items()}
        result = smoke_pixels.analyze(**pairs)
        for role, label in labels.items():
            for side, key in zip(("dark", "light"), PLATES):
                require(result["inputs"][role][side]["sha256"] == lookup[key][label]["sha256"],
                        label+" changed capture")
        run.store(out/f"smoke_{age}.json", result)
        phases[str(age)] = result
    return phases


def prepare(args):
    require(not args.out.is_symlink() and not args.out.exists(), "use a fresh --out")
    args.port, args.game, args.out = (p.resolve() for p in (args.port, args.game, args.out))
    args.catalog = (args.catalog or args.port/"main").resolve()
    require(not any(args.out.is_relative_to(p) for p in (args.game, args.port, args.catalog))
            and not args.port.is_relative_to(args.game), "keep profiles and port outside retail")
    require(args.timeout > 0, "positive timeout required")
    inputs = snapshot(args)
    pages, shots, data = selection(args.catalog, args.first)
    spec = dict(schema="render_test_smoke_capture_v1", inputs=inputs, case=shots[0].key,
                name=NAME, wall_x=args.wall_x, first=args.first, fx_height=FX_HEIGHT,
                size=list(SIZE), seed=SEED, efx_seed="0xa61579b3", software=args.software,
                plan_sha256=evidence.digest(data), plates={})
    packets = {}
    for key, (bsp, name) in maps(args.wall_x).items():
        packets[key] = static_pages.pack(bsp)
        spec["plates"][key] = dict(material=name, bsp_sha256=evidence.digest(bsp),
                                  archive_sha256=evidence.digest(packets[key]),
                                  command=command(args, args.out/key))
    return spec, packets, data, pages, shots


def execute(args):
    spec, packets, data, pages, shots = prepare(args)
    for key, info in spec["plates"].items():
        print(key, info["material"], info["bsp_sha256"])
    print(shots[0].key, NAME, "wall x", args.wall_x, "ages", [s.ms for s in shots])
    if args.dry_run:
        return 0
    require(os.name == "nt", "launch requires Windows Python and the x86 port")
    args.out.mkdir(parents=True)
    run.store(args.out/"manifest.json", spec)
    report = dict(schema="render_test_smoke_observation_v1", status="NOT_TESTED", complete=False,
                  case=shots[0].key, wall_x=args.wall_x, observations={}, errors=[], warnings=[])
    observed = report["observations"]
    try:
        for key in PLATES:
            print("Capturing", key, flush=True)
            observed[key] = capture(args, key, spec, packets[key], data, pages, shots)
            report["warnings"].extend(key+"/"+w for w in observed[key]["trace"]["warnings"])
        phases = report["phases"] = measure(args.out, observed)
        for age, result in phases.items():
            print(age, result["signal"], result["flags"])
            if result["signal"] != "graded-alpha" or result["flags"]:
                report["warnings"].append("inspect-phase-"+age)
        report["complete"] = True
    except (OSError, ValueError, RuntimeError, KeyError) as err:
        report["errors"].append(str(err))
    finally:
        try:
            require(snapshot(args) == spec["inputs"], "installation or port inputs changed during capture")
        except (OSError, ValueError, RuntimeError, KeyError) as err:
            report["errors"].append(str(err))
            report["complete"] = False
        run.store(args.out/"summary.json", report)
    print(args.out/"summary.json", report["errors"], report["warnings"])
    return 1 if not report["complete"] else 2 if report["warnings"] else 0


def parser():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ("port", "game", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    p.add_argument("--catalog", type=Path, help="directory with render_test.tsv, .idx and .links")
    p.add_argument("--wall-x", type=int, choices=WALLS, default=WALLS[0])
    p.add_argument("--first", type=int, choices=ACTIVE, default=3200,
                   help="first active phase in ms for the deduplicated GL trace")
    p.add_argument("--software", action="store_true", help="use tester-provided local Mesa")
    p.add_argument("--timeout", type=int, default=180, help="seconds per process")
    p.add_argument("--visible", action="store_true")
    p.add_argument("--hash-pk3", action="store_true", help="hash retail archives before and after")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(tga=True, seed=SEED, hud=1, settle=None, inline=False, world=False,
                   native_view=False, static=False, drop=False, fog=False)
    return p


if __name__ == "__main__":
    try:
        sys.exit(execute(parser().parse_args()))
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        sys.exit("smoke_plates: "+str(error))

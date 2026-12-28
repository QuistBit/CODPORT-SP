#!/usr/bin/env python3
"""Extract local registration observations for inventory.py --runtime.

    python tools/render_test/runtime_log.py --out events.jsonl main/console.log

Optional --inventory inventory.json.gz writes only existing assets and modes.
Without that filter, importing a new asset or usage can legitimately add pages.
Keep the full stream and the original static case list separate for comparison.
Run separately for the full event stream and the restricted import.

One line per observation, including repeated submissions. The stages identify
the last proven operation, never visibility, a successful frame or visual parity.
Empty mode means no execution mode was observed. No log text, file system paths,
player names, coordinates, handles or hashes are exported. Python 3.9+, stdlib.
"""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import re
import tempfile

if __package__:
    from . import inventory_readers as readers
else:
    import inventory_readers as readers


START = "------ Server Initialization ------"
SERVER = re.compile(r"Server: ([A-Za-z0-9][A-Za-z0-9_-]{0,53})")
BSP = re.compile(r"LOADING\.\.\. maps/([A-Za-z0-9][A-Za-z0-9_-]{0,53})\.bsp")
TICK = re.compile(r"\[GSC_TICK\] map=([A-Za-z0-9_-]+) ")
END = re.compile(r"^(?:-+ (?:Server (?:Initialization|Shutdown)|CL_Shutdown|Client Initialization)\b|"
                 r"ShutdownGame\b|Server disconnected\b|ERROR:|-+ ERROR|Com_Error:|"
                 r"=+ ShutdownGame\b|SV_SpawnServer\b|"
                 r"(?:spmap|devmap|map|map_restart|disconnect|killserver)(?:\s|$))", re.I)
CHANGE = re.compile(r"^(?:\s|\^[0-9])+")
GAME = re.compile(r"\[GSC binding\] engine=E[0-9]+ server=-?[0-9]+ restart=-?[0-9]+ "
                  r"startupABI=[0-9]+ wireABI=[0-9]+")
CGAME = "CoD1 actor: checking cgame ABI; use matching cgamex86.dll"
# Only complete virtual names. Never interpret leading slashes, disk paths,
# console commands, traversal, control codes or unresolved pseudo-resources.
NAME = r"[A-Za-z0-9_#@+()./-]{1,63}"
WORD = r"[A-Za-z0-9_+-]{1,63}"
HEX = r"[0-9a-fA-F]{8}"
POS = r"[1-9][0-9]{0,8}"
FLOAT = r"-?[0-9]{1,10}\.[0-9]{3}"
VEC = rf"{FLOAT},{FLOAT},{FLOAT}"
DEF = re.compile(rf"CoD1 WeaponDef ({POS}) ({WORD}) fields=({POS}) unknown=([0-9]+) "
                 rf"alt=(?:{WORD})? hash={HEX}")
BANK = re.compile(rf"CoD1 original ordered weapon bank: ({POS}) definitions, "
                  rf"({POS}) families, registry 443-{HEX}")
IMAGE = re.compile(rf"CoD1 stage image: ({NAME}) -> ({NAME}) \(shader ({NAME})\)")
SHADER = re.compile(
    rf"CoD1 R48 shader type: material=({NAME}) source=shadertypes/(2d|world|model)/({NAME}) "
    rf"hash={HEX} status=subset-compiled selected=({HEX}) excluded=({HEX}) stages={POS} "
    r"line=[0-9]+ reason=supported fixed-function subset; native pixel parity unverified "
    rf"bakedVertexBridge=[01] nativeSurface={HEX} ignoredSurface=[0-9]+ runtimeHints=[0-9]+")
STATIC = re.compile(rf"CoD1 static model: (xmodel/{NAME}): ({POS}) instances, ({POS}) surfaces "
                    r"\((?:rigid|bind pose), LOD0, visual only\)")
NATIVE = re.compile(rf"CoD1 Native-1 {WORD}: idle=(xanim/{NAME}) \({POS} frames @ {POS} fps\), "
                    rf"{POS} surfaces, {POS} verts, {POS} indexes, [0-9]+ tags, {POS} bytes")
FX = re.compile(rf"CoD1 NATIVE_EFX_R1: ready (fx/{NAME}\.efx) \({POS} components; mode [012]\)")
DROP = re.compile(
    r"\[ABDrop\] stage=client tick=(?P<tick>[0-9]{1,10}) frame=[0-9]+ ent=(?P<ent>[0-9]{1,4}) "
    rf"item=(?P<item>{POS}) model=(?P<model>{POS}) marked=1 start=(?P<start>[0-9]{{1,10}}) "
    r"move=[0-9]+ still=[01] "
    rf"route=weapon-drop handle={POS} submitted=1 world=(?P<world>xmodel/{NAME}) "
    rf"base={VEC} xyz={VEC} fade={FLOAT},{FLOAT}")
CLIP = re.compile(rf"\[R211\] RESOURCE_BYTES path=(xanim/{NAME}) bytes=({POS}) fnv={HEX}")
NAMESPACE = re.compile(rf"\[R211\] ANIMATION_NAMESPACE_RESOURCES catalogs=3 ATR={POS},{POS},{POS} "
                       rf"XAnim=({POS}),({POS}),({POS}) map-receipt=[1-9][0-9]{{0,19}}")
PLACED = re.compile(rf"\[Training\] {WORD} placed owner=([0-9]{{1,4}})/{POS} "
                    r"model=(xmodel/character_[a-zA-Z0-9_]+) origin=-?[0-9]+\.[0-9] "
                    r"-?[0-9]+\.[0-9] -?[0-9]+\.[0-9]")


def valid(name):
    return ".." not in name and len(name) < 64 and bool(readers.clean(name))


def event(kind, name, level, stage, mode=""):
    return {"kind": kind, "name": name.lower(), "map": level, "stage": stage, "mode": mode}


def resource(line, level):
    """Match the exact success record at its producer, excluding all summaries."""
    m = IMAGE.fullmatch(line)
    if m and all(valid(s) for s in m.groups()):
        source, actual, _ = (s.lower() for s in m.groups())
        # R_Cod1StageImageEx prints the successful lookup key on the right.
        # It says nothing about the shader's later parse or submission.
        stem = source.rsplit(".", 1)[0] if source.endswith((".dds", ".tga", ".jpg")) else source
        suffixes = (".dds", ".tga", ".jpg", ".blend.dds", ".blend.tga", ".masked.dds", ".masked.tga")
        if source != actual and actual in (stem + s for s in suffixes):
            return event("image", actual, level, "RENDERER.stage_image")
    m = SHADER.fullmatch(line)
    if m and valid(m[1]) and valid(m[3]):
        # tr_shader emits this after ParseShader and before FinishShader.
        expected = readers.stype_path(m[1].lower(), m[2])
        if (expected == "shadertypes/%s/%s" % (m[2], m[3].lower())
                and int(m[4], 16) and not (int(m[4], 16) & int(m[5], 16))):
            return event("shader", m[1], level, "RENDERER.shader_subset")
    m = STATIC.fullmatch(line)
    if m and valid(m[1]) and int(m[3]) % int(m[2]) == 0:
        return event("xmodel", m[1], level, "RENDERER.static_bake", "static")
    m = NATIVE.fullmatch(line)
    if m and valid(m[1]):
        return event("xanim", m[1], level, "RENDERER.native_idle")
    m = FX.fullmatch(line)
    if m and valid(m[1]):
        return event("fx", m[1], level, "CGAME.fx_ready")
    m = DROP.fullmatch(line)
    # CG_Cod1WeaponItem issues AddRefEntityToScene before CG_RenderTestObserved.
    # This proves client submission, neither visibility nor GAME owner identity.
    if (m and int(m["ent"]) < 1022 and int(m["item"]) < 256 and int(m["model"]) < 256
            and int(m["start"]) <= int(m["tick"]) <= 2147483647 and valid(m["world"])):
        return event("xmodel", m["world"], level, "CGAME.weapon_drop_submit", "weapon")
    m = PLACED.fullmatch(line)
    if m and level == "training" and int(m[1]) < 1022 and valid(m[2]):
        return event("xmodel", m[2], level, "GAME.assigned_model")
    return None


class Bank:
    """CW_InitEngineWeapons reports each row before checking the entire table."""

    def __init__(self):
        self.rows = []
        self.names = []

    def add(self, line):
        m = DEF.fullmatch(line)
        if (not m or int(m[1]) != len(self.rows) + 1 or len(self.rows) >= 63 or
                int(m[3]) > 248 or m[2].lower() in self.names):
            return False
        self.rows.append(line)
        self.names.append(m[2].lower())
        return True

    def complete(self, line):
        m = BANK.fullmatch(line)
        if m and int(m[1]) == len(self.rows) and int(m[2]) <= len(self.rows):
            return self.rows + [line]
        return None


CANDIDATES = ("CoD1 stage image:", "CoD1 R48 shader type:", "CoD1 static model:",
              "CoD1 Native-1 ", "CoD1 NATIVE_EFX_R1:", "[ABDrop] stage=client ")


def parse(lines, rejected=None):
    """Independent session per input. Input lines include their terminators."""
    rejected = Counter() if rejected is None else rejected
    expect_server = loaded = False
    level = phase = ""
    pending, clips = [], []
    bank = server_bank = None
    for raw in lines:
        line = raw.rstrip("\r\n")
        if (not raw.endswith("\n") or len(raw) > 65536 or "\0" in line or "\r" in line):
            rejected["damaged_line"] += 1
            level = ""
            expect_server = False
            continue
        if line == START:
            if pending:
                rejected["unconfirmed_map"] += len(pending)
            expect_server, loaded = True, False
            level = phase = ""
            bank = server_bank = None
            pending, clips = [], []
            continue
        if expect_server:
            expect_server = False
            m = SERVER.fullmatch(line)
            if m and not m[1].lower().startswith("mp_"):
                level = m[1].lower()
            else:
                rejected["bad_server"] += 1
            continue
        # Be conservative about decorated or malformed *boundaries*, never
        # strip arbitrary prefixes to turn text/chat into a success marker.
        boundary = CHANGE.sub("", line)
        if (boundary.startswith("Server:") or END.match(boundary) or
                (loaded and boundary.startswith(("RE_Shutdown(", "[GSC binding] engine=", CGAME))) or
                (boundary != line and boundary.startswith(("[GSC_TICK]", "LOADING... maps")))):
            level = ""
            continue
        if not level:
            if line.startswith(CANDIDATES):
                rejected["outside_map"] += 1
            continue
        if line.startswith("[GSC_TICK]"):
            m = TICK.match(line)
            if not m or m[1].lower() != level:
                rejected["map_conflict"] += 1
                level = ""
            continue
        if line.startswith("LOADING... maps") or (line.startswith("LOADING...") and ".bsp" in line.lower()):
            m = BSP.fullmatch(line)
            if loaded or not m or m[1].lower() != level:
                rejected["map_conflict"] += 1
                level = ""
                continue
            loaded = True
            if clips:
                rejected["incomplete_namespace"] += len(clips)
            if bank and bank.rows:
                rejected["incomplete_bank"] += len(bank.rows)
            yield from pending
            pending = []
            continue
        if not loaded:
            # Loading-screen assets may still belong to the previous menu.
            # Only map-owned GAME/CGAME data may wait for BSP confirmation.
            if GAME.fullmatch(line):
                if phase:
                    rejected["repeated_binding"] += 1
                    level = ""
                else:
                    phase, bank = "GAME", Bank()
            elif line == CGAME:
                if phase == "CGAME":
                    rejected["repeated_binding"] += 1
                    level = ""
                else:
                    if bank and bank.rows:
                        rejected["incomplete_bank"] += len(bank.rows)
                    phase, bank = "CGAME", Bank()
            elif line.startswith("CoD1 WeaponDef "):
                if not bank or not bank.add(line):
                    rejected["invalid_weapon_row"] += 1
                    bank = None
            elif line.startswith("CoD1 original ordered weapon bank:"):
                rows = bank.complete(line) if bank else None
                if rows and (phase == "GAME" or rows == server_bank):
                    if phase == "GAME":
                        server_bank = rows
                    for name in bank.names:
                        pending.append(event("weapon", name, level, phase + ".weapon_bank"))
                else:
                    rejected["unverified_bank"] += 1
                bank = None
            elif line.startswith("[R211] RESOURCE_BYTES path=xanim/"):
                m = CLIP.fullmatch(line)
                if (phase == "GAME" and level == "training" and m and valid(m[1]) and
                        clips is not None and len(clips) < 3 and int(m[2]) <= 16777216 and
                        all(m[1].lower() != name for name, _ in clips)):
                    clips.append((m[1].lower(), m[2]))
                else:
                    rejected["unverified_clip"] += 1
                    clips = None
            elif line.startswith("[R211] ANIMATION_NAMESPACE_RESOURCES"):
                # The byte read precedes several fallible selection steps.
                # The signed-off namespace confirms metadata, not playback.
                m = NAMESPACE.fullmatch(line)
                if m and clips and phase == "GAME" and tuple(size for _, size in clips) == m.groups():
                    for name, _ in clips:
                        pending.append(event("xanim", name, level, "GAME.xanim_namespace"))
                else:
                    rejected["unverified_namespace"] += 1
                clips = None
            elif line.startswith(CANDIDATES):
                rejected["before_bsp"] += 1
            continue
        if line.startswith(CANDIDATES) or (line.startswith("[Training] ") and " placed owner=" in line):
            row = resource(line, level)
            if row:
                yield row
            else:
                rejected["unverified_record"] += 1
    if pending:
        rejected["unconfirmed_map"] += len(pending)


def existing(event_row, assets):
    """Match Catalog.observe without creating a lookup alias or a new scene."""
    kind, name = event_row["kind"], event_row["name"]
    key = ("shader:" + readers.strip_image(name) if kind == "shader"
           else readers.reference_path(kind, name))
    asset = assets.get(key)
    mode = event_row["mode"]
    return bool(asset and asset["kind"] == kind and not asset.get("runtime_only")
                and asset.get("status") != "MISSING" and (not mode or mode in asset.get("modes", ())))


def log_lines(stream):
    first = True
    while True:
        line = stream.readline(65537)
        if not line:
            return
        if len(line) > 65536:
            while line and not line.endswith(b"\n"):
                line = stream.readline(65537)
            yield "\0\n"  # Discard the whole physical line and close this session.
        else:
            yield line.decode("utf-8-sig" if first else "utf-8", "replace")
        first = False


def convert(paths, out, inventory=None):
    paths = tuple(paths)
    if not paths or out.suffix.lower() != ".jsonl" or any(
            src.resolve() == out.resolve() or (out.exists() and out.samefile(src))
            for src in [*paths, *([inventory] if inventory else [])]):
        raise ValueError("use a separate .jsonl output")
    assets = None
    if inventory:
        with gzip.open(inventory, "rt", encoding="utf-8") as src:
            data = json.load(src)
        if data.get("schema") != "render_inventory_v1" or not isinstance(data.get("assets"), dict):
            raise ValueError("expected render_inventory_v1")
        assets = data["assets"]
    dropped, stages, maps = Counter(), Counter(), Counter()
    out.parent.mkdir(parents=True, exist_ok=True)
    file = tempfile.NamedTemporaryFile(mode="w", dir=out.parent, encoding="utf-8", newline="\n", delete=False)
    try:
        with file:
            for path in paths:
                with path.open("rb") as src:
                    for row in parse(log_lines(src), dropped):
                        if assets is not None and not existing(row, assets):
                            dropped["outside_static_plan"] += 1
                            continue
                        stages[row["stage"]] += 1
                        maps[row["map"]] += 1
                        file.write(json.dumps(row, separators=(",", ":")) + "\n")
        os.replace(file.name, out)
    finally:
        Path(file.name).unlink(missing_ok=True)
    return {"observations": sum(stages.values()), "stages": stages, "maps": maps, "excluded": dropped}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True, metavar="EVENTS.jsonl")
    parser.add_argument("--inventory", type=Path, metavar="inventory.json.gz",
                        help="include only existing resources and modes in a static inventory")
    args = parser.parse_args(argv)
    try:
        stats = convert(args.logs, args.out, args.inventory)
    except (OSError, EOFError, ValueError, TypeError, KeyError, AttributeError) as exc:
        parser.error("could not convert local logs or inventory (%s)" % type(exc).__name__)
    print(json.dumps(stats, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

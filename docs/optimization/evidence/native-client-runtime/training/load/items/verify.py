"""Check archived startup observations, optional original files and private observer output."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
FIRST = "LOADING...  - items"
LAST = "Can't find gfx/damage/bullet_mrk.tga"   # first known operation of the NEXT stage
EXPECTED = {"thompson": 234, "fraggrenade": 169, "m1carbine": 303, "springfield": 296}
PREFIXES = ("Can't find ", "CoD1 PATCH35 viewmodel ", "CoD1 PATCH35 view weapon ",
            "CoD1 PATCH35 sound: ", "CoD1 NATIVE_EFX_R1: ready ", "CoD1 GRENADE_FEEDBACK_R1 sound: ")


def need(condition, text):
    if not condition:
        raise ValueError(text)


def selected(log):
    receipt = json.loads((HERE.parent / "receipt.json").read_bytes())
    raw = log.read_bytes()
    need(sha256(raw).hexdigest() == receipt["raw_log_sha256"], "different full source log")
    lines = raw.decode("latin1").splitlines()
    need(len(lines) == receipt["raw_line_count"], "source line count")
    begin = lines.index(FIRST)
    end = lines.index(LAST, begin + 1)
    return [[i + 1, lines[i]] for i in range(begin, end + 1)
            if i in (begin, end) or lines[i].startswith(PREFIXES)]


def replay(log):
    packed = (HERE / "item-lines.json.gz").read_bytes()
    need(sha256(packed).hexdigest() == "95df025a88c3a11d28fe114141237dcc56471ce679ea75f8627d24172260737e", "item evidence checksum")
    rows = json.loads(gzip.decompress(packed))
    if log:
        need(rows == selected(log), "archived lines differ from the full source log")
    need(rows == sorted(rows) and rows[0] == [5061, FIRST] and rows[-1] == [5423, LAST], "stage evidence boundaries")
    lines = [s for _, s in rows[1:-1]]
    bakes = {}
    for s in lines:
        m = re.fullmatch(r"CoD1 PATCH35 viewmodel (\w+): .* total=(\d+)", s)
        if m:
            need(m[1] not in bakes, "duplicate completed view bake")
            bakes[m[1]] = int(m[2])
    misses = [s.removeprefix("Can't find ") for s in lines if s.startswith("Can't find ")]
    extensions = Counter(Path(s).suffix for s in misses)
    aliases = {s.split(": ", 1)[1].split(" -> ", 1)[0] for s in lines if s.startswith("CoD1 PATCH35 sound: ")}
    need(bakes == EXPECTED and sum(bakes.values()) == 1002, "view bake outcomes")
    need(len(misses) == 111 and len(set(misses)) == 98 and extensions == {
        ".dds": 52, ".tga": 19, ".jpg": 15, ".mdc": 9, ".md3": 9, ".wav": 6, ".shader": 1}, "filesystem misses")
    need(len(aliases) == 15 and sum(s.startswith("CoD1 NATIVE_EFX_R1: ready ") for s in lines) == 36, "alias or EFX outcomes")
    print("B01 items: four completed view bakes, 1002 frames; 111 failed opens, 98 distinct paths,"
          " 86 image paths counted with repeats; 15 distinct sound aliases; 36 ready EFX records.")


def check_assets(main):
    with ZipFile(main / "pak4.pk3") as pak:
        data = pak.read("maps/training.bsp")
    need(sha256(data).hexdigest() == "578de844172916ab49949bb3ccadd67eeaf2589e7ce800d320116d22d0aca665", "Training BSP")
    count, offset = struct.unpack_from("<II", data, 8 + 8 * 29)
    entities = data[offset:offset + count]
    need(sha256(entities).hexdigest() == "a677830c51a97a29528adc9af30391bad895f57b900c1608df9c7b48ad6a8623", "entity lump")
    classes = Counter(s.decode("ascii") for s in re.findall(rb'"classname"\s*"((?:weapon_|item_|ammo_)[^"]*)"', entities))
    need(classes == {"item_health_small": 1, "item_health": 1, "item_health_large": 1, "weapon_thompson": 2,
                     "weapon_m1carbine": 2, "weapon_springfield": 2, "weapon_fraggrenade": 5}, "spawn declarations")
    for pakname, entry, size, digest in (
        ("pak1.pk3", "soundaliases/iw_sound.csv", 182003, "5fc788128d85ac7199b9e80462d09259d580d6d0b0063326c46eb993b8ce4c3b"),
        ("pak9.pk3", "soundaliases/iw_sound2.csv", 2769, "cc13fce18903ac95ffa88d80d0a84e69d1a3b1a6b250ad090f61e3e223e27dd5"),
    ):
        with ZipFile(main / pakname) as pak:
            content = pak.read(entry)
        need(len(content) == size and sha256(content).hexdigest() == digest, entry)
    print("Retail input: 14 level item entities in seven classes; sound tables 182003 and 2769 bytes.")


def check_profile(log):
    if log.suffix == ".gz":
        lines = [line for _, line in json.loads(gzip.decompress(log.read_bytes()))]
    else:
        lines = log.read_text(encoding="latin1").splitlines()
    header = re.compile(r"\[ITEM8\] valid=(\d+) freq=(\d+) buildScript=(\d+) bits=([01]+)")
    row = re.compile(r"\[ITEM8\] row=(\d+) class=(\S+) op=(\S+) calls=(\d+) failed=(\d+) bytes=(\d+) incl=(\d+) own=(\d+)")
    captures = []
    for line in lines:
        if line.startswith("[ITEM8] valid="):
            m = header.fullmatch(line)
            need(m and int(m[1]) == 1 and int(m[2]) > 0, "invalid or incomplete scope stack")
            captures.append((int(m[2]), int(m[3]), m[4], {}))
        elif line.startswith("[ITEM8] row="):
            m = row.fullmatch(line)
            need(m and captures, "unbound row")
            idx, name, op = int(m[1]), m[2], m[3]
            current = captures[-1][3].setdefault((idx, name), {})
            need(op not in current and int(m[4]) > 0 and int(m[5]) <= int(m[4]), "invalid scope counters")
            current[op] = {"calls": int(m[4]), "zero": int(m[5]), "bytes": int(m[6]),
                           "inclusive_ticks": int(m[7]), "own_ticks": int(m[8])}
    need(captures, "no observer output")
    output = []
    for frequency, build_script, bits, by_item in captures:
        expected = {i for i in range(1, len(bits)) if build_script or bits[i] == "1"}
        need({idx for idx, _ in by_item} == expected | {0}, "scope rows disagree with CS_ITEMS")
        timing = {"qpc_frequency": frequency, "build_script": build_script, "cs_items": bits, "items": {}}
        own_by_op = Counter()
        for (idx, name), ops in sorted(by_item.items()):
            root = ops["item" if idx else "loading_string"]["inclusive_ticks"]
            need(sum(t["own_ticks"] for t in ops.values()) == root, f"exclusive closure failed for {name}")
            for op, t in ops.items():
                own_by_op[op] += t["own_ticks"]
            timing["items"][str(idx)] = {"classname": name, "root_ticks": root, "operations": ops}
            print(f"{idx:3d} {name:28s} {1000 * root / frequency:9.3f} ms")
        timing["root_ms"] = sum(own_by_op.values()) * 1000 / frequency
        timing["exclusive_ms"] = {op: ticks * 1000 / frequency for op, ticks in own_by_op.most_common()}
        output.append(timing)
    return output


def measured_selection(data):
    lines = data.decode("latin1").splitlines()
    prefixes = ('"r_smp" is:', '"com_maxfps" is:', '"r_swapInterval" is:', '"com_cod1LoadProfile" is:',
                "[ITEM8] ", "[OPT_LOAD] scope=cg_graphics ", "[OPT_LOAD] scope=cg_init_detail ", "z:        here.")
    return [[i, s] for i, s in enumerate(lines, 1)
            if s.startswith(prefixes) or s.startswith("CoD1 PATCH35 viewmodel ") and "total=" in s]


def verify_measured(original_log=None):
    receipt = json.loads((HERE / "measured.json").read_bytes())
    archive = HERE / "measured-lines.json.gz"
    packed = archive.read_bytes()
    need(sha256(packed).hexdigest() == receipt["selection_sha256"], "measured log checksum")
    selection = json.loads(gzip.decompress(packed))
    if original_log:
        src = original_log.read_bytes()
        need(sha256(src).hexdigest() == receipt["raw_log_sha256"], "measured source log checksum")
        need(measured_selection(src) == selection, "measured source lines")
    lines = [s for _, s in selection]
    need("z:        here." in lines and any("stage=items ms=2447" in s for s in lines), "measured milestone/stock scope")
    need(any('"r_smp" is:"0^7"' in s for s in lines) and any('"com_maxfps" is:"60^7"' in s for s in lines), "measured cvars")
    captures = check_profile(archive)
    need(len(captures) == 1, "measured map count")
    capture = captures[0]
    need(round(capture["root_ms"], 4) == receipt["root_ms"], "total independent root time")
    need({k: round(v, 4) for k, v in capture["exclusive_ms"].items()} == receipt["exclusive_ms"], "exclusive totals")
    need(capture["qpc_frequency"] == receipt["frequency"] and capture["build_script"] == 0, "measured conditions")
    return capture


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-log", type=Path, help="verify the published selection against the earlier full B01 log")
    parser.add_argument("--main", type=Path, help="verify item-lump and alias inputs in local retail PK3s")
    parser.add_argument("--profile", type=Path, help="validate a future private [ITEM8] log")
    parser.add_argument("--measured-log", type=Path, help="verify the second complete source log if available")
    parser.add_argument("--json", type=Path, help="save the decoded [ITEM8] ticks and totals from --profile")
    args = parser.parse_args()
    replay(args.source_log)
    verify_measured(args.measured_log)
    if args.main:
        check_assets(args.main)
    if args.profile:
        captures = check_profile(args.profile)
        if args.json:
            args.json.write_text(json.dumps(captures, indent=2) + "\n", encoding="utf-8")

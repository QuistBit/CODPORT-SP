"""Replay the typed MAIN component evidence and the normal-input comparison."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
TOOLS = REPO / "tools/tests"
sys.path.insert(0, str(TOOLS / "actor_owner_observer"))
from evidence_files import verify_manifest
from verify_slice_measurements import verify


def read(path):
    return json.loads(path.read_bytes())


def stock_and_callsite():
    build = read(HERE / "build.json")
    changed = read(HERE / "sources.json")
    manifest = json.loads(gzip.decompress((HERE / "source-files.json.gz").read_bytes()))
    assert len(manifest) == 1886 and set(changed) == set(build["source_sha256_canonical_lf"])
    for name, item in changed.items():
        assert manifest[name] == item["candidate"]
        f = REPO / name
        raw = f.read_bytes() if f.exists() else b""
        canonical = build["source_sha256_canonical_lf"][name]
        if hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != canonical:
            raw = subprocess.check_output(["git", "cat-file", "blob", build["source_git_blobs"][name]], cwd=REPO)
        assert hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == canonical, name
    image = read(HERE / "callsite.json")
    assert image["sha256"] == build["products"]["qagamex86.dll"]
    for row in image["calls"]:
        at = int(row["call"], 16)
        small, large = [int(s, 16) for s in image["functions"][row["caller"]]]
        code = bytes.fromhex(row["bytes"])
        assert small <= at and at + len(code) <= large and code[0] == 0xE8
        target = at + 5 + struct.unpack("<i", code[1:])[0]
        assert target == int(row["target"], 16) == int(image["functions"][row["callee"]][0], 16)
    return image["sha256"]


def verify_main_deliveries(game_hash):
    folder = HERE / "visual"
    comparison = read(folder / "live-main.json")
    for label in ("control", "candidate"):
        with gzip.open(folder / f"{label}-main.csv.gz", "rt", newline="") as file:
            rows = list(csv.DictReader(file))
        item = comparison[label]
        owners = Counter(f"{r['map']}/{r['owner']}" for r in rows)
        sources = Counter(f"{r['map']}/{r['source']}" for r in rows)
        assert len(rows) == item["rows"] == 21 and owners == item["by_map_owner"] and sources == item["by_map_source"]
        sequence = defaultdict(list)
        for row in rows:
            sequence[row["owner"]].append(row["source"])
        assert len(sequence) == 7 and all(path == ["animscripts/stop", "animscripts/run", "animscripts/stop"]
                                          for path in sequence.values())
    assert comparison["candidate"]["game_sha256"] == game_hash


if __name__ == "__main__":
    verify_manifest(HERE)
    for label in ("reference", "candidate"):
        lines = gzip.decompress((HERE / f"{label}-component.log.gz").read_bytes()).decode().splitlines()
        assert [line.split("\t")[1:] for line in lines if line.startswith("OBS\t")] == read(HERE / f"{label}.json")
        if label == "candidate":
            assert any(line.startswith("classic ") and "guards=6/0" in line for line in lines)
            assert any(line.startswith("stack ") and "guards=6/0" in line for line in lines)
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "component.json"
        subprocess.run([sys.executable, "-B", str(TOOLS / "compare_actor_main_owned.py"),
                        str(HERE / "reference.json"), str(HERE / "candidate.json"), str(output)], check=True)
        assert read(output) == read(HERE / "comparison.json")
    game_hash = stock_and_callsite()
    control = verify(HERE.parent / "stage-6/low-noise", "candidate")
    candidate = verify(HERE / "paired", "candidate")
    assert control["settings_stage6"]["sv_framerate_smoothing"] == candidate["settings_stage6"]["sv_framerate_smoothing"] == 1
    assert {k for k in control["modules"] if control["modules"][k] != candidate["modules"][k]} == {"qagamex86.dll"}
    assert candidate["modules"]["qagamex86.dll"] == game_hash
    route = read(HERE / "paired/candidate-route.json")
    assert route["ok"] and route["exit"] == 0 and "client acknowledged the first briefing voice" in route["steps"]
    verify_main_deliveries(game_hash)
    subprocess.run([sys.executable, "-B", str(HERE.parent / "stage-6/visual/verify.py"),
                    "--archive", str(HERE / "visual")], check=True)
    print("Stock source identities, x86 call destinations, component records and Training runs verified")

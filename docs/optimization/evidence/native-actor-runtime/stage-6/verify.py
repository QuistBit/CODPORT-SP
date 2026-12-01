"""Check the checked-in observations without a retail install or a Windows build."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[4]
OBSERVER = REPO / "tools/tests/actor_owner_observer"


def read_json(path):
    return json.loads(path.read_bytes())


def verify_build():
    build = read_json(ROOT / "production.json")
    sources = build["verified_sources_canonical_lf"]
    assert set(sources) == set(build["verified_sources"])
    assert sources.keys() == build["source_git_blobs"].keys()
    for filename, canonical in sources.items():
        current = REPO / filename
        with_lf = current.read_bytes().replace(b"\r\n", b"\n") if current.exists() else b""
        if hashlib.sha256(with_lf).hexdigest() != canonical:
            # Later revisions can retain these observations and their exact build inputs.
            blob = build["source_git_blobs"][filename]
            with_lf = subprocess.check_output(["git", "cat-file", "blob", blob], cwd=REPO).replace(b"\r\n", b"\n")
        assert hashlib.sha256(with_lf).hexdigest() == canonical, filename
        variants = (with_lf, with_lf.replace(b"\n", b"\r\n"))
        assert build["verified_sources"][filename] in {
            hashlib.sha256(raw).hexdigest() for raw in variants
        }, filename
    comparison = read_json(ROOT / "paired/build.json")
    for key, recipe in (("predecessor", "prepare_predecessor_observer.py"),
                        ("control_and_candidate", "prepare_slice_observer.py")):
        # Both private build scripts ended with LF followed by a blank CRLF line.
        source = (OBSERVER / recipe).read_bytes().replace(b"\r\n", b"\n").rstrip(b"\n")
        assert hashlib.sha256(source + b"\n\r\n").hexdigest() == comparison[key]["observed"]["adapter_sha256"]
    print(f"{len(sources)} production source digests verified")


def verify_retail():
    result = read_json(ROOT / "retail/frame-input.json")
    before, published, draw, advance, zero = result["frames"]
    assert before["opened"] == 1 and published["opened"] == 0
    assert before["game"] == published["game"] == 2000
    assert all(r["opened"] == 1 and r["frame"] == 42 and r["game"] == 2050
               and r["previous"] == 2000 for r in (draw, advance, zero))
    assert (advance["engine"] - draw["engine"], advance["residual"]) == (8, 8)
    assert zero["engine"] == draw["engine"] and zero["residual"] == 0
    received, moved, future, upper, lower = result["input"]
    assert all(r["level_time"] == 2050 and r["open"] == 1 and r["phase"] == 3
               and r["cursor"] == 4 for r in result["input"])
    assert (received["ps_command_time"], moved["ps_command_time"]) == (2000, 2033)
    assert (future["game_last"], upper["game_last"], lower["game_last"]) == (1999, 2250, 1050)
    assert result["commands"] == [24, 10, 22, 10, 22, 6, 6, 6, 6]
    mission = read_json(ROOT / "retail/mission/observations.json")
    assert mission["cg_future_B"] == ["accepted B", "receive reliable 7",
                                      ["victoryscreen", 2025, 2000, 2050], "transition B"]
    for delta, batch in mission["frame_batch"].items():
        assert batch[-1] == [2000 + int(delta), "publication"]
        assert [row[1] for row in batch].count("openvictoryscreen") == 1
        assert ([2150, "spmap %s"] in batch) == (int(delta) == 150)
    print("Retail clock, publication, input, mission prologue and future-snapshot command verified")


def verify_path_observations():
    base = ROOT / "retail/locomotion"
    inputs = json.loads(gzip.decompress((base / "path-inputs.json.gz").read_bytes()))
    replay = read_json(base / "path-distance.json")
    cases = {case["case"]: case for case in replay["cases"]}
    assert len(cases) == 40 and len(inputs["paths"]) == replay["archived_rows"] == 30
    assert replay["compared_against_x86_driver"] and inputs["archives"] == replay["archives"]
    for sample in inputs["paths"]:
        payload = bytes.fromhex(sample["hex"])
        case = cases[sample["key"]]
        assert len(payload) == 984 and case["valid"]
        assert hashlib.sha256(payload).hexdigest() == sample["sha256"] == case["path_sha256"]
    rejected = [case for case in cases.values() if not case["valid"]]
    assert len(rejected) == 4 and all(case["result_bits"] == "7fc01234" for case in rejected)
    selected = read_json(base / "selected.json")
    assert selected["image_sha256"] == replay["native_image_sha256"]
    motion = read_json(base / "observed.json")["renderer"]
    for version, expected in (("retail", 163.34), ("port", 61.44)):
        segment = motion[version]
        measured = 1000 * segment["distance"] / (segment["render_ms"][-1] - segment["render_ms"][0])
        assert abs(measured - expected) < 0.005
    print("Archived movement inputs, paired distances and x86 replay identities verified")


def verify_files():
    rows = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    listed = set()
    for row in rows:
        digest, name = row.split("  ", 1)
        assert name not in listed and hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
        listed.add(name)
    expected = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                if p.is_file() and p != ROOT / "SHA256SUMS" and "__pycache__" not in p.parts}
    assert expected == listed, expected.symmetric_difference(listed)
    print(f"{len(listed)} archived evidence files verified")


def run(path, *args):
    subprocess.run([sys.executable, "-B", str(path), *map(str, args)], check=True)


if __name__ == "__main__":
    verify_files()
    verify_build()
    verify_retail()
    verify_path_observations()
    run(ROOT / "cost/analyze.py", "--verify")
    run(ROOT / "cost/analyze.py", "--verify", "--capture", ROOT / "cost/normal-input")
    run(ROOT / "cost/test_partition.py")
    run(ROOT / "ownership/analyze.py", "--verify")
    run(OBSERVER / "slice_intervals_test.py")
    run(OBSERVER / "slice_presentation_test.py")
    run(OBSERVER / "verify_slice_measurements.py", ROOT / "paired")
    run(OBSERVER / "verify_slice_measurements.py", ROOT / "reverse")
    run(OBSERVER / "verify_slice_measurements.py", ROOT / "low-noise")
    run(ROOT / "reverse/peak_brackets.py")
    run(ROOT / "visual/verify.py")
    run(ROOT / "behavior/check.py")

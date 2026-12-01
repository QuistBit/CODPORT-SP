"""Verify the archived FaceFrame experiment from a Git checkout. No game installation is required."""
import argparse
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
OBSERVER = REPO / "tools/tests/actor_owner_observer"
sys.path.insert(0, str(OBSERVER))
from evidence_files import verify_manifest
from silent_frames import replay
from verify_slice_measurements import verify as verify_slices


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def full_buffer_hash(data, version, stride):
    """The archive omits the zero-filled unused part of the original fixed-capacity buffer."""
    header = struct.Struct("<Iiiiq")
    fmt, used, capacity, size, hz = header.unpack_from(data)
    assert fmt == version and size == stride and 0 < used <= capacity == 524288 and hz > 0
    assert len(data) == header.size + used * size
    checksum = hashlib.sha256(data)
    zeros = bytes(65536)
    remaining = (capacity - used) * size
    while remaining:
        chunk = min(len(zeros), remaining)
        checksum.update(zeros[:chunk])
        remaining -= chunk
    return checksum.hexdigest()


def run(script, *args):
    subprocess.run([sys.executable, "-B", str(script), *map(str, args)], check=True)


def verify_sources():
    directory = HERE / "component"
    sources = read(directory / "sources.json")
    commit = sources["control_commit"]
    assert commit == "9ef4cbc3a1958e7d048c3c4dc67d5b8ac0e99aa0"
    changed = sources["changed"]
    patch = directory / "candidate.patch"
    listed = [line.removeprefix("+++ b/") for line in patch.read_text(encoding="utf8").splitlines()
              if line.startswith("+++ b/")]
    assert len(listed) == len(changed) == 5 and set(listed) == set(changed)
    with tempfile.TemporaryDirectory() as temporary:
        tree = Path(temporary)
        for name, proof in changed.items():
            raw = subprocess.check_output(["git", "cat-file", "blob", f"{commit}:{name}"], cwd=REPO)
            canonical = raw.replace(b"\r\n", b"\n")
            assert digest(canonical) == proof["control_lf"], name
            target = tree / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(canonical)
        subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=tree, check=True)
        for name, proof in changed.items():
            result = (tree / name).read_bytes().replace(b"\r\n", b"\n")
            assert digest(result) == proof["candidate_lf"], name
            assert proof["candidate_build_bytes"] in (digest(result), digest(result.replace(b"\n", b"\r\n"))), name
    component_log = (directory / "msvc-x86.log").read_text(encoding="utf8")
    for expected in ("71 callback/receipt scenarios PASS", "19 lifecycle fences", "entire 748-byte packet"):
        assert expected in component_log
    print("B01 Git blobs, measured patch, all five candidate source hashes and x86 component record verified.")
    return sources


def verify_measurements(sources):
    previous = HERE.parent / "typed-main/paired"
    paired = HERE / "paired"
    silent = HERE / "no-text"
    frozen = read(paired / "build.json")["modules"]
    b01 = read(previous / "candidate.json")["modules"]
    assert sources["stock_game"] == frozen["qagamex86.dll"]
    assert {key for key in frozen if frozen[key] != b01[key]} == {"qagamex86.dll"}
    assert read(previous / "stock-script-hashes.json") == read(paired / "stock-script-hashes.json")
    build = read(silent / "observer-v3-build.json")
    machine = read(silent / "observer-v3-x86.json")
    assert build["format"] == 3 and build["v2_wolf_sha256"] == frozen["WolfSP.exe"]
    assert digest((OBSERVER / "route_v3.patch").read_bytes().replace(b"\r\n", b"\n")) == build["patch_sha256"]
    assert build["measured_wolf_sha256"] == machine["sha256"]
    assert build["execution"]["same_events_on_relink"] and build["packaged_patch_source_equal_to_compiled"]
    assert len(machine["printf"]) == build["execution"]["print_cases"] == 6
    assert len(machine["ticks"]) == build["execution"]["due_cases"] == 5
    assert machine["printf"][:2] == [["z:        here.", [[29, 1]]], ["z:        got2carbine", [[29, 2]]]]
    assert all(not events for _, events in machine["printf"][2:])
    run(OBSERVER / "silent_frames_test.py")
    for label, normal in (("control", b01), ("candidate", frozen)):
        traced = verify_slices(paired, label)
        assert traced["modules"] == normal
        path = read(paired / f"{label}-path.json")
        assert path["stack"] == path["smoothing"] == 1
        route = read(paired / f"{label}-route.json")
        assert route["exit"] == 0 and route["ok"]
        last = "client acknowledged the first briefing voice" if label == "candidate" else "Moody gave the next range instruction"
        assert last in route["steps"]
        assert traced["original_voice_client_ack"] == path["intro_voice"] == (label == "candidate")
        result = replay(silent, label)
        expected = dict(normal, **{"WolfSP.exe": machine["sha256"]})
        assert result["modules"] == expected
        receipt = read(silent / f"{label}-receipt.json")
        assert receipt["startup"]["sv_gscTickProfile"] == receipt["startup"]["g_cod1FrameProfile"] == 0
        print(f"{label}: V2 per-tick measurements and {result['tick_service_ms']['n']} V3 no-text ticks verified.")
    victory = read(paired / "candidate-victory.json")
    assert victory["source_log_sha256"] == read(paired / "candidate.json")["log_sha256"]
    return b01, frozen, machine["sha256"]


def verify_visual(b01, candidate):
    visual = HERE / "visual"
    elder = read(visual / "elder/sources.json")
    assert elder["typed-main"]["game"] == b01["qagamex86.dll"]
    for archive, case in ((visual, "faceframe-full"), (visual / "course-repeat", "faceframe-repeat")):
        capture = read(archive / "capture.json")
        actual = capture["game"]["modules"]
        assert actual == capture["observer_inputs"]["modules"] == read(archive / "startup.json")["modules"]
        assert actual["qagamex86.dll"] == candidate["qagamex86.dll"] == elder[case]["game"]
        assert read(archive / "route-comparison.json")["log_sha256"] == elder[case]["source_sha256"]
        for name, expected in capture["raw_sha256"].items():
            data = gzip.decompress((archive / f"{name}.gz").read_bytes())
            actual_sha = full_buffer_hash(data, 1, 112) if name == "present-scene.bin" else digest(data)
            assert actual_sha == expected, name
    run(OBSERVER / "verify_faceframe_course.py", visual)
    run(visual / "elder/compare.py")


def verify_ranges(b01, candidate, wolf):
    folder = HERE / "range-cost"
    verify_manifest(folder)
    r = read(folder / "capture.json")
    assert r["base_commit"] == "9ef4cbc" and r["exit"] == 0
    assert r["normal_base_game_sha256"] == b01["qagamex86.dll"]
    assert r["candidate_game_compared_sha256"] == candidate["qagamex86.dll"]
    expected = dict(b01, **{"WolfSP.exe": wolf})
    assert {k for k,v in expected.items() if v != r["actual_diagnostic_modules"][k]} == {"qagamex86.dll"}
    for name, sha in r["instrument_sha256"].items():
        assert digest((folder / "instrument" / name).read_bytes()) == sha, name
    assert r["raw_range_csv_sha256"] == read(folder / "summary.json")["range_csv_sha256"]
    assert full_buffer_hash(gzip.decompress((folder / "qpc.bin.gz").read_bytes()), 3, 20) == r["raw_engine_buffer_sha256"]
    run(folder / "analyze.py")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O so that all archive assertions run.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile-components", type=Path, metavar="B01",
                        help="also rebuild and execute both C fixtures in an MSVC x86 developer shell")
    parser.add_argument("--observer-exe", type=Path, metavar="V3_WOLF",
                        help="also execute the archived x86 marker cases on the actual V3 observer")
    args = parser.parse_args()
    verify_manifest(HERE)
    sources = verify_sources()
    base, candidate, observer_sha = verify_measurements(sources)
    verify_visual(base, candidate)
    verify_ranges(base, candidate, observer_sha)
    if args.compile_components:
        run(HERE / "component/run.py", args.compile_components.resolve())
    if args.observer_exe:
        image = args.observer_exe.resolve()
        assert digest(image.read_bytes()) == observer_sha
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "observed.json"
            run(OBSERVER / "verify_route_observer_image.py", image, output)
            assert read(output) == read(HERE / "no-text/observer-v3-x86.json")
    print("FaceFrame evidence verified.")

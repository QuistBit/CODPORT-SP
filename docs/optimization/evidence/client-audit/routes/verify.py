"""Replay the file and clock checks, Settings, renderer mode and independent Windows inputs."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_case(folder):
    receipt = json.loads((folder / "receipt.json").read_bytes())
    files = receipt["files"]
    settings = receipt["settings"]
    markers = json.loads((folder / "markers.json").read_bytes())
    assert markers and all(x[0] < y[0] for x, y in zip(markers, markers[1:]))
    with gzip.open(folder / "actors.jsonl.gz", "rb") as f:
        cohort = f.read()
    if "camera_compressed" in files:
        assert digest(cohort) == files["actor-samples.jsonl"]
        camera = folder / "camera.csv.gz"
        assert digest(camera.read_bytes()) == files["camera_compressed"]
        with gzip.open(camera, "rt") as f:
            samples = list(csv.DictReader(f))
        assert len(samples) == settings["observer"]["recorded"] > 0
        assert all(int(x["qpc_in_ns"]) <= int(x["qpc_out_ns"]) for x in samples)
        assert all(int(x["refdef_ms"]) == int(x["cg_ms"]) for x in samples)
        assert settings["config"]["com_maxfps"] == [str(settings["cap"])]
        assert settings["config"]["r_swapInterval"] == ["0"]
        return {"camera_rows": len(samples), "cohort_samples": len(cohort.splitlines()),
                "retail_route_seven": settings["route_success"], "cap": settings["cap"]}
    assert digest(cohort) == files["cohort"]
    assert settings["modules"]["qagamex86.dll"] == "bbc39cbc68bfe27ef3e6258b823f0b50433f92153494f2fcb85327a42ff2c9df"
    for cvar, expected in (("com_maxfps", settings["cap"]), ("r_smp", settings["smp"]), ("r_swapInterval", 0),
                           ("sv_gscTickProfile", 0), ("g_cod1FrameProfile", 0), ("g_cod1GscStackVm", 1)):
        assert any(v.split("^")[0] == str(expected) for v in settings["readback"][cvar]), (folder.name, cvar)
    assert settings["render_thread_started"] == bool(settings["smp"])
    assert settings["renderer_quit"] and settings["route_success"]["ok"]
    counts = {}
    for capture in sorted(folder.glob("trace-*.csv.gz")):
        payload = gzip.decompress(capture.read_bytes())
        assert digest(payload) == files[capture.name[:-3]]
        lines = payload.decode("ascii").splitlines()
        meta = dict(pair.split("=", 1) for pair in lines[0][1:].split(","))
        n = int(meta["count"])
        assert meta["invalid"] == meta["overflow"] == "0"
        assert len(lines) == n + 3 and lines[-1] == f"#END,id={meta['id']},rows={n}"
        module = capture.name.split("-")[-1].split(".")[0]
        assert module in ("cgame", "engine")
        side = counts.setdefault(meta["id"], {})
        side[module] = (meta["pid"], meta["map"], meta["start"], meta["frequency"], n)
    assert bool(counts) != bool(settings["smp"])
    for pair in counts.values():
        assert pair["engine"][:4] == pair["cgame"][:4]
    return {"cohort_samples": len(cohort.splitlines()), "cap": settings["cap"],
            "smp": settings["smp"], "paired_r241": len(counts),
            "cg_draws": sum(v["cgame"][4] for v in counts.values()),
            "engine_frames": sum(v["engine"][4] for v in counts.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    base = args.base
    manifest = json.loads((base / "manifest.json").read_bytes())
    for name, checksum in manifest["sha256"].items():
        assert digest((base / name).read_bytes()) == checksum, name
    summary = {r.parent.name: verify_case(r.parent) for r in sorted(base.glob("*/receipt.json"))}
    assert summary == manifest["checks"], "Case count or protocol changed"
    from appearance import analyse as appearance
    from caps import series
    from cohort import analyse as cohort
    from motion import analyse as motion
    for case in ("retail-course", "b01-60", "phase-60"):
        assert cohort(base / case) == json.loads((base / case / "cohort.json").read_bytes()), case
    expected_cadence = json.loads((base / "cadence.json").read_bytes())
    for case in expected_cadence:
        assert series(base / case) == expected_cadence[case], case
    assert appearance(base) == json.loads((base / "appearance.json").read_bytes())
    assert json.loads(json.dumps(motion(base))) == json.loads((base / "motion.json").read_bytes())
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

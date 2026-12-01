"""Recheck port pacing on the two archived, text-profiler-free Training passes."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools/tests/actor_owner_observer"))
from silent_frames import decode


def report(label):
    folder = HERE.parent / "typed-faceframe/no-text"
    packed = (folder / f"{label}-qpc.bin.gz").read_bytes()
    actual = decode(gzip.decompress(packed), include_cadence=True)
    stored = json.loads((folder / f"{label}.json").read_bytes())
    for field in ("qpc", "quantum_ms", "tick_service_ms", "renderer_frame_ms", "longest_server_service_ms"):
        if actual[field] != stored[field]:
            raise ValueError(f"Run mismatch in {label}/{field}")
    return {"qpc_archive_sha256": hashlib.sha256(packed).hexdigest(),
            "game_sha256": stored["modules"]["qagamex86.dll"],
            "logical_quantum_ms": actual["quantum_ms"], **actual["cadence"]}


if __name__ == "__main__":
    results = {label: report(label) for label in ("control", "candidate")}
    if len(sys.argv) == 2 and sys.argv[1] == "--print":
        print(json.dumps(results, indent=2))
    else:
        if len(sys.argv) != 1:
            raise SystemExit("Usage: port_cadence.py [--print]")
        if results != json.loads((HERE / "port-cadence.json").read_bytes()):
            raise SystemExit("Current measurements differ from the archived results")
        for label, row in results.items():
            print(label, row["completed_ticks"], row["completed_per_wall_second"],
                  row["active_ticks_over_logical_period"], row["server_entries_with_multiple_window_completions"])

"""Verify the full 1/1 lifecycle independently from the short timing sessions."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).parent
partial_mode = 2 if root.name == "lifecycle-12" else 1
def read(name):
    return json.loads((root / name).read_text())
for path, digest in read("receipt.json")["files"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest, path
result = read("result.json")
assert result["ok"] and result["exit"] == 0 and result["error"] is None
log = (root / "console.txt").read_text()
marks = ["Server: training", "z:        here.", "z:        got2carbine", "TRAINING_BACKTRACK",
         "ORIGINAL_VICTORY_SCREEN_REQUESTED", " : openvictoryscreen", "cl_paused 1",
         "screenshots/r58_victory.jpg", "cl_paused 0", "ORIGINAL_NEXT_MAP_QUEUED us_intro", "Server: us_intro",
         "alias=us_introbrief_foley1 "]
pos = 0
for marker in marks:
    pos = log.index(marker, pos) + len(marker)
assert '"sv_cod1LocalClock" is:"1^7"' in log
assert f'"cl_cod1SnapshotPartial" is:"{partial_mode}^7"' in log
mouse = [json.loads(s) for s in (root / "victory-input.jsonl").read_text().splitlines()]
assert [m["event"] for m in mouse] == ["Next Level mouse down", "Next Level mouse up"]
assert mouse[0]["qpc_ns"] < mouse[1]["qpc_ns"]
a, b = [read(f"witness-{scene}.json") for scene in ("training", "us_intro")]
assert a["pid"] == b["pid"] and a["sv_epoch"] != b["sv_epoch"]
for s in (a, b):
    assert s["status"] == "bound" and s["sv_epoch"] == s["client_bound_epoch"] == s["parsed"]["epoch"]
    assert s["sent_slot_matches"] and s["sha256"] == read("modules.json")["WolfSP.exe"]
path = read("stage6-path.json")
assert path["intro_voice"] and len(path["barriers"]) == 2 and all(line in log for line in path["barriers"])
print(f"Training epoch {a['sv_epoch']}, us_intro epoch {b['sv_epoch']}, voice and physical Next Level accepted")

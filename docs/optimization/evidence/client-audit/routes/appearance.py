"""Replay the independent first post-diary B01 interval and first available retail world cameras."""
import argparse
import json
from pathlib import Path
from motion import make_port, make_retail, sample, summary


def analyse(base):
    folder = base / "b01-appearance"
    groups, windows, domain = make_port(folder, expected_sessions=(1,))
    markers = {label: t for t, label in json.loads((folder / "markers.json").read_bytes())}
    out = {"b01_QPC_from_external_world_reveal_to_first_captured_swap_ms":
           round((groups[0][0]["ns"] - markers["world_revealed"])/1e6, 4)}
    for name, rows in (("b01-appearance", groups[0]), ("retail-input", make_retail(base / "retail-input")[0])):
        cutoff = rows[0]["ns"] + 5_000_000_000
        chosen = [r for r in rows if r["ns"] < cutoff]
        out[name] = {"first": sample(rows[0]), "last": sample(chosen[-1]), "first_five_seconds": summary(chosen)}
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    base = Path(__file__).resolve().parent
    result = analyse(base)
    path = base / "appearance.json"
    if args.write:
        path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    else:
        assert result == json.loads(path.read_bytes())
    for k in ("retail-input", "b01-appearance"):
        v = result[k]
        print(k, v["first"]["cg_ms"], v["last"]["cg_ms"], v["first"]["view_yaw"], v["first_five_seconds"]["samples"])
    print("B01 QPC after observer saw world reveal", result["b01_QPC_from_external_world_reveal_to_first_captured_swap_ms"])

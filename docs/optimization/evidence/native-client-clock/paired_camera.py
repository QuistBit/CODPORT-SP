"""Recompute matched Training motion and the command-to-draw time contract."""

import json
from pathlib import Path
import sys

from analyse_camera import distribution, load_frames, measure

HERE = Path(__file__).resolve().parent
ROUTES = HERE / "paired"
COMPARISONS = (
    "retail", "retail-command", "baseline",
    "candidate-00", "candidate-01", "candidate-10", "candidate-11",
    "candidate-03-00", "candidate-12",
)


def time_contract(frames):
    command_pairs = [
        (before, after) for before, after in zip(frames, frames[1:])
        if before.get("cmd_num") is not None and after.get("cmd_num") == before["cmd_num"] + 1
        and before.get("cg_ms") is not None and after.get("cmd_ms") is not None
    ]
    ps_with_cmd = [f for f in frames if f["ps_ms"] is not None and f["cmd_ms"] is not None]
    two = [f for f in frames if all(f[k] is not None for k in ("cg_ms", "snap_a_ms", "snap_b_ms"))
           and f["snap_a_ms"] < f["snap_b_ms"]]
    return {
        "consecutive_command_pairs": len(command_pairs),
        "command_is_prior_draw": sum(a["cg_ms"] == b["cmd_ms"] for a, b in command_pairs),
        "command_minus_prior_draw_ms": distribution(b["cmd_ms"] - a["cg_ms"] for a, b in command_pairs),
        "playerstate_minus_command_ms": distribution(f["ps_ms"] - f["cmd_ms"] for f in ps_with_cmd),
        "forward_snapshot_pairs": len(two),
        "draw_inside_snapshot_pair": sum(f["snap_a_ms"] <= f["cg_ms"] < f["snap_b_ms"] for f in two),
    }


def reduce(phase):
    typical = phase["typical"]
    return {
        "regular_pairs": typical["n"],
        "long_pairs": phase["long_pairs"],
        "wall_ms": typical["elapsed_ms"],
        "yaw_rate_deg_s": typical["yaw_deg_s"],
        "yaw_rate_adjacent_change_deg_s": typical["yaw_deg_s_adjacent_change"],
        "horizontal_speed_units_s": typical["horizontal_units_s"],
        "horizontal_speed_adjacent_change_units_s": typical["horizontal_units_s_adjacent_change"],
        "vertical_speed_units_s": typical["vertical_units_s"],
        "pitch_rate_deg_s": typical["pitch_deg_s"],
        "roll_rate_deg_s": typical["roll_deg_s"],
        "stationary_yaw_pairs": typical["stationary_yaw_pairs"],
        "stationary_camera_pairs": typical["stationary_camera_pairs"],
        "abs_client_step_minus_swap_gap_ms": typical["absolute_client_step_error_ms"],
        "view_minus_cmd_yaw_deg": typical["view_minus_cmd_yaw_deg"],
        "view_minus_playerstate_xy_step_units": typical["view_body_xy_step_difference"],
        "clock_offsets": typical["clock_offsets"],
        "clock_deltas": typical["delta_clocks"],
        "snapshot_boundary": {
            kind: {
                "n": group["n"], "yaw_rate_deg_s": group["yaw_deg_s"],
                "horizontal_speed_units_s": group["horizontal_units_s"],
            }
            for kind, group in phase["typical_snapshot_boundary"].items()
        },
    }


def summary():
    out = {}
    for name in COMPARISONS:
        path = ROUTES / name
        if not path.is_dir():
            continue
        frames = list(load_frames(path / "frames.csv.gz"))
        windows = json.loads((path / "windows.json").read_text(encoding="utf-8"))
        results, _ = measure(frames, windows, 60)
        out[name] = {
            "clock_contract_all_captured_frames": time_contract(frames),
            "phases": {kind: reduce(result) for kind, result in results.items()},
        }
    return out


if __name__ == "__main__":
    data = summary()
    target = HERE / "paired_camera.json"
    if sys.argv[1:] == ["--write"]:
        target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        assert data == json.loads(target.read_text(encoding="utf-8"))
        print("Verified matched camera intervals and clock relationships in " + ", ".join(data))

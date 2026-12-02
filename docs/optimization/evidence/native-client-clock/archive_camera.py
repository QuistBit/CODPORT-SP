"""Inspect recurring motion in the hash-checked, earlier client-audit windows."""

import json
from pathlib import Path
import sys

from analyse_camera import distribution, measure, wrapped_delta

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "client-audit" / "routes"
sys.path.insert(0, str(ARCHIVE))
import motion


def selected(result):
    return {
        name: {
            "routine_pairs": phase["typical"]["n"],
            "long_pairs": phase["long_pairs"],
            "wall_ms": phase["typical"]["elapsed_ms"],
            "yaw_deg_s": phase["typical"]["yaw_deg_s"],
            "yaw_rate_change_deg_s": phase["typical"]["yaw_deg_s_adjacent_change"],
            "horizontal_units_s": phase["typical"]["horizontal_units_s"],
            "horizontal_rate_change_units_s": phase["typical"]["horizontal_units_s_adjacent_change"],
            "stationary_yaw_pairs": phase["typical"]["stationary_yaw_pairs"],
            "stationary_camera_pairs": phase["typical"]["stationary_camera_pairs"],
            "changed_cmd_with_stationary_yaw": phase["typical"]["changed_cmd_with_stationary_yaw"],
            "delta_clocks": phase["typical"]["delta_clocks"],
            "clock_offsets": phase["typical"]["clock_offsets"],
            "yaw_change_at_next_frame_by_snapshot_transition": {
                boundary: stats["yaw_deg_s_absolute_deviation"]
                for boundary, stats in phase["typical_snapshot_boundary"].items()
            },
        }
        for name, phase in result.items()
    }


def measure_keyboard_pipeline(path, rows, start, end):
    source = next(path.glob("*00000002-engine.csv.gz"))
    receipt = json.loads((path / "receipt.json").read_text())
    _, engine = motion.trace(source, receipt["files"][source.name[:-3]])
    by_frame = {int(frame["frame"]): frame for frame in engine}
    core = [frame for frame in rows if start + 100_000_000 <= frame["ns"] < end - 100_000_000]
    errors = {
        "view_step_minus_command_deg_abs": [],
        "command_minus_35deg_s_times_client_step_deg_abs": [],
        "client_step_minus_swap_gap_ms_abs": [],
    }
    for a, b in zip(core, core[1:]):
        wall_ms = (b["ns"] - a["ns"]) / 1_000_000
        if wall_ms > 2000 / 60:
            continue
        client_ms = int(by_frame[b["frame"]]["frame_msec"])
        yaw = wrapped_delta(a["yaw"], b["yaw"])
        cmd = wrapped_delta(a["cmdyaw"], b["cmdyaw"])
        errors["view_step_minus_command_deg_abs"].append(abs(yaw - cmd))
        errors["command_minus_35deg_s_times_client_step_deg_abs"].append(abs(cmd - .035 * client_ms))
        errors["client_step_minus_swap_gap_ms_abs"].append(abs(client_ms - wall_ms))
    return {key: distribution(series) for key, series in errors.items()}


def collect():
    report = {}
    for name in ("retail-input", "b01-60", "phase-60", "prediction-60"):
        path = ARCHIVE / name
        retail = name == "retail-input"
        if retail:
            rows, _ = motion.make_retail(path)
            source = "external refdef reads"
        else:
            sessions, _, source = motion.make_port(path)
            rows = sessions[1]
        marks = {x[-1]: int(x[0]) for x in json.loads((path / "markers.json").read_text())}
        windows = [
            {"name": key, "start_ns": marks[key], "end_ns": marks[end]}
            for key, end in motion.STEPS
        ]
        frames = [
            {
                "present_ns": row["ns"], "view": row["eye"], "yaw": row["yaw"],
                "cmd_yaw": row.get("cmdyaw"), "cmd_ms": row.get("cmd"), "cg_ms": row["cg"],
                "ps_ms": row["ps_t"], "snap_a_ms": row["a"], "snap_b_ms": row["b"],
            }
            for row in rows
        ]
        result, _ = measure(frames, windows, 60)
        report[name] = {"boundary": source, "state_source": "snapshot A" if retail else "predicted",
                        "phases": selected(result)}
        if not retail:
            report[name]["steady_turn_command"] = measure_keyboard_pipeline(
                path, rows, marks["turn"], marks["walk"]
            )
    return report


if __name__ == "__main__":
    result = collect()
    path = HERE / "archive_camera.json"
    if sys.argv[1:] == ["--write"]:
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        assert result == json.loads(path.read_text(encoding="utf-8"))
        print("Reproduced regular-frame angle, position and clock metrics in all four captures.")

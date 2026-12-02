"""Read the R241 ENGINE limiter extension using the original native time domains."""
import argparse
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools/tests/actor_owner_observer"))
from client_frame_trace import read_capture, dist


def signed_word(value):
    return (value + 0x80000000) % 0x100000000 - 0x80000000


def inspect(path):
    header, frames = read_capture(path)
    scale = 1000 / header["frequency"]
    summary = []
    active = [r for r in frames if r["partial"] == "0" and r["keycatchers"] == "0"]
    for r in active:
        if int(r["pace_seen"]) != 1:
            continue
        f = lambda key: int(r["pace_" + key])
        e, z = f("qpc_enter"), f("qpc_leave")
        draw = int(r["draw_qpc_enter"])
        if not int(r["begin"]) <= e <= z <= draw <= int(r["end"]):
            raise ValueError("The draw and wait do not form one chronological frame")
        available = signed_word(f("deadline_ms") - f("entry_ms"))
        req = f("sleep_request_ms")
        if req != max(0, available - 1):
            raise ValueError("Sleep request does not follow the recorded deadline")
        if f("spins") and available <= 0:
            raise ValueError("Spin was reported after its deadline")
        actual, cpu, over = None, None, None
        if req:
            a, b = f("sleep_qpc_enter"), f("sleep_qpc_leave")
            if not e <= a <= b <= z:
                raise ValueError("Sleep escapes the delayed draw bracket")
            actual = (b - a) * scale
            over = actual - req
            if f("thread_times_valid"):
                delta = f("thread_100ns_after") - f("thread_100ns_before")
                if delta < 0:
                    raise ValueError("GetThreadTimes went backward")
                cpu = delta / 10_000
        summary.append({"frame": int(r["frame"]), "rate": int(r["maxfps"]), "deadline_ms": f("deadline_ms"),
                        "entry_ms": f("entry_ms"), "exit_ms": f("exit_ms"), "due_in_ms": available,
                        "wall_ms": (z - e) * scale, "sleep_request_ms": req,
                        "sleep_wall_ms": actual, "sleep_wall_minus_request_ms": over,
                        "charged_cpu_during_sleep_ms": cpu, "loop_iterations": f("spins"),
                        "wait_exit_to_draw_ms": (draw - z) * scale,
                        "input_event_self_ms": int(r["input_event_self"]) * scale,
                        "server_self_ms": int(r["server_self"]) * scale})
    return {"active_frames": len(active), "secondary_wait_calls": len(summary),
            "ordered_by_wait_ms": sorted(summary, key=lambda item: -item["wall_ms"])[:12],
            "sleep_request_ms": dist([r["sleep_request_ms"] for r in summary if r["sleep_request_ms"]]),
            "sleep_wall_ms": dist([r["sleep_wall_ms"] for r in summary if r["sleep_wall_ms"] is not None]),
            "sleep_wall_minus_request_ms": dist([r["sleep_wall_minus_request_ms"] for r in summary
                                               if r["sleep_wall_minus_request_ms"] is not None]),
            "spins": dist([r["loop_iterations"] for r in summary]),
            "cap_event_wait_ms": dist([int(r["cap_event_wait_self"]) * scale
                                      for r in active if "cap_event_wait_self" in r])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps({path.name: inspect(path) for path in args.archive}, indent=2, allow_nan=False))

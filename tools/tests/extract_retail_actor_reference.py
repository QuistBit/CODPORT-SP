"""Extract event-aligned asset and actor observations from archived retail Training recordings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


RECORDINGS = {
    "full_ladder": ("retail-private-1794839095484954000/COURSE.json", "cb823e15b4d8089a434029b82725ff97e308c4eea25758523f17a5ae4c09b1da"),
    "stance": ("retail-723-lane-1795540421530388600/COURSE.json", "3a93ff1f00259f932bafe3f3b18f507a83445628b50eca4b8df09d11ee861bec"),
    "sampled_route": ("retail-private-1794461497854118100/COURSE.json", "2541fa4479c5fb99771cdddb4031205941f531347c9df6accda16524a8681861"),
    "descent_clocks": ("retail-private-1794408582656447800/COURSE.json", "82ab173b9cc6796ad1f062116b2c8056f18901aba2f2fe64da61e8863aa2772f"),
    "registration": ("retail-private-1794558532483267300/MAP-MODEL-REGISTRATION.json", "fd6f50e3cb083db442a65ff5a024eccfb4ee8efdb74f788b7f8bea0b99cc268f"),
    "foley_views": ("retail-private-1794507227391788200/COURSE.json", "9d7231f3c4c5bf389c03365abfa37deddb244760ba99276ea9c79247a209f3eb"),
}


def actor_rows(capture, name):
    slot = capture["roster"][name]["slot"]
    rows = [(tick, frame[name]) for tick, frame in capture["frames"] if name in frame]
    if not all(row["slot"] == slot for _, row in rows):
        raise ValueError(f"Actor identity changed: {name}")
    return rows


def point(tick, row, *fields):
    return {"game_ms": tick, "pos": row["pos"], **{f: row[f] for f in fields}}


def ladder_exits(capture, name):
    rows = actor_rows(capture, name)
    exits = {}
    for (prev_tick, prev), (tick, row) in zip(rows, rows[1:]):
        side = {-5542: "21", -5695: "23"}.get(prev["goal"][1])
        if side is None or prev["stack"] != [4, 11] or row["stack"] != [4]:
            continue
        if tick - prev_tick != 50 or row["ground"] != 2046 or side in exits:
            raise ValueError(f"Unresolved ladder exit: {name} {side}")
        exits[side] = {"goal": prev["goal"], "before": point(prev_tick, prev, "stack", "ground"),
                       "after": point(tick, row, "stack", "ground")}
    if set(exits) != {"21", "23"}:
        raise ValueError(f"Missing ladder exit: {name}")
    return exits


def exit_from_wire(capture, name):
    rows = actor_rows(capture, name)
    transitions = [(p, r) for p, r in zip(rows, rows[1:])
                   if p[1]["mask"] == 4 and r[1]["mask"] == 1 and -5400 < r[1]["pos"][1] < -5100]
    if len(transitions) != 1:
        raise ValueError(f"Ambiguous stance transition: {name}")
    (t0, a), (t1, b) = transitions[0]
    t2, ladder = next((t, r) for t, r in rows if t > t1 and r["stack"] == [4, 11] and r["pos"][1] < -5400)
    return {"before": point(t0, a, "mask", "bounds"), "after": point(t1, b, "mask", "bounds"),
            "first_ladder": point(t2, ladder, "stack"), "elapsed_ms": t2 - t1}


def extract(verification):
    files = {}
    for key, (path, digest) in RECORDINGS.items():
        data = (verification / path).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected retail recording: {path}")
        files[key] = json.loads(data)
    names = sorted(files["full_ladder"]["roster"])
    if len(names) != 7 or set(names) != set(files["stance"]["roster"]):
        raise ValueError("Incomplete Training roster")
    goals = {n: [] for n in names}
    for tick, _, actors in files["sampled_route"]["samples"]:
        for name, state in actors.items():
            goal = state[1]
            history = goals[name]
            if not history or history[-1]["goal"] != goal:
                history.append({"game_ms": tick, "goal": goal})
    clocks = []
    for row in files["descent_clocks"]["body_heading"]:
        for clock in row.get("ladder", []):
            index, _, phase, old_phase, cycle, old_cycle, remaining, goal, weight, rate, clip = clock
            clocks.append({"actor": row["name"].removeprefix("Pvt. "), "game_ms": row["tick"],
                           "clip": clip, "native_index": index, "phase": phase, "old_phase": old_phase,
                           "cycle": cycle, "old_cycle": old_cycle, "remaining": remaining,
                           "goal_weight": goal, "weight": weight, "rate": rate, "yaw": row["yaw"]})
    models = [{"index": x["index"], "name": x["name"]} for x in files["registration"] if x["rva"] == "0x4463c"]
    screenshots = []
    for tick, command in files["foley_views"]["actions"]:
        if not command.startswith("screenshotJPEG foley_"):
            continue
        case_dir = Path(RECORDINGS["foley_views"][0]).parent
        path = case_dir / "training_observer/screenshots" / (command.split()[-1] + ".jpg")
        screenshots.append({"command_game_ms": tick, "path": path.as_posix(),
                            "sha256": sha256((verification / path).read_bytes()).hexdigest()})
    return {
        "sources_relative_to_verification": {k: {"path": p, "sha256": h} for k, (p, h) in RECORDINGS.items()},
        "recording_scope": "Separate instrumented runs of retail CoDSP with scripted player inputs. Match actor names and events within a run. Slot indices and absolute times are local to each run.",
        "route_scope": "Consecutive distinct goal positions observed by polling, including initial goals. Short-lived assignments may fall between samples.",
        "sampled_goals": {n.removeprefix("Pvt. "): goals[n] for n in names},
        "ladder_exit_scope": "Last sampled [4,11] and first sampled grounded [4] in consecutive logical ticks at the same obstacle. Goal is a destination. Compare after.pos to a port observation only with its sampling point identified.",
        "ladder_exits": {n.removeprefix("Pvt. "): ladder_exits(files["full_ladder"], n) for n in names},
        "stance_scope": "Actor +0x234 changes from 4 to 1 near the wire. These samples record a mask and physical bounds, not the displayed pose or blending trajectory.",
        "wire_stance": {n.removeprefix("Pvt. "): exit_from_wire(files["stance"], n) for n in names},
        "clocks_scope": "Two actors sampled on the downward traversal. Compare named XAnim leaves. Each row is one observation, not a notetrack delivery.",
        "descent_clock_samples": clocks,
        "model_scope": "GAME registration at RVA 0x4463c. An entry identifies an available model, not the renderer's selected model or bone transforms.",
        "registered_models": models,
        "foley_scope": "Original stills at three commanded camera positions near spawn. They do not time the escort, walking feet or gait under the wire.",
        "foley_screenshots": screenshots,
        "other_comparison_domains": {
            "notetrack": "Original ladder_up.gsc and ladder_down.gsc name climbanim and wait through DoNoteTracksForTime/DoNoteTracks. These course recordings give leaf phases and AI transitions. A complete, time-stamped retail delivery sequence for the seven actors was not identified.",
            "bones": "ACTOR_ARCHITECTURE_AUDIT.md records native-second-ASAN/result.json (sha256 4c902ca3fd6800c0fc560421cf4252d027a328c1dcd03cc9c1dc834bed5e9bb2), 150 prepared poses for Avery, three models and 98 bones. Those measured poses are distinct from in-game head and feet samples in Training.",
            "interpolation": "The archived route samples do not pair retail client bone transforms with both snapshot endpoints and the fraction for the same displayed frame. Compare port interpolation against its own endpoints at its actual fraction; compare named retail actor poses only where the observation domains match.",
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verification", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(extract(args.verification), indent=2, ensure_ascii=False) + "\n"
    args.output.write_bytes(data.encode("utf-8"))

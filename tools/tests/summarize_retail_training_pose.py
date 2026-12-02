"""Produce event-aligned tables from the read-only CoDSP Training pose observer."""
import argparse
import collections
import gzip
import hashlib
import json
import statistics
from pathlib import Path


BONES = ("bip01 l foot", "bip01 r foot", "bip01 head")


def read_bytes(path):
    return gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()


def extent(values):
    if not values:
        return None
    seq = sorted(values)
    return {"n": len(seq), "min": seq[0], "median": statistics.median(seq),
            "p95_nearest_rank": seq[(len(seq) * 95 + 99) // 100 - 1], "max": seq[-1]}


def summarize(record, course):
    raw, route_data = read_bytes(record), read_bytes(course)
    frames = list(map(json.loads, raw.splitlines()))
    route = json.loads(route_data)
    clip_samples, walking = [], []
    counts = collections.defaultdict(collections.Counter)
    origin_errors, clip_counts = [], collections.Counter()
    foley_first, foley_last = None, None
    at_node1 = at_node2 = False
    foley_ground_rows, foley_pose_rows, movement_clocks = 0, 0, collections.Counter()
    first_move = last_move = None
    for f in frames:
        for actor in f.get("actors", []):
            name = actor["name"]
            counts[name]["actor_rows"] += 1
            err = actor["interpolated_origin_max_error"]
            if err is not None:
                origin_errors.append(err)
            x, y, z = actor["game_origin"]
            in_transfer = False
            if name == "Foley":
                here = [f["game_ms"], x, y, z]
                if foley_first is None:
                    foley_first = here
                foley_last = here
                at_node1 |= x == 4303 and y == -4911
                at_node2 |= at_node1 and x == 4314 and y == -5068
                in_transfer = at_node1 and not at_node2 and -5068 < y < -4911
                if in_transfer:
                    foley_ground_rows += 1
                    foley_pose_rows += int("pose" in actor)
                    first_move = here if first_move is None else first_move
                    last_move = here
                    clocks = actor.get("pose", actor.get("clock_only", {})).get("client_leaves", [])
                    movement_clocks.update(l[1] for l in clocks if l[6] > 0)
            if "pose" not in actor:
                continue
            counts[name]["complete_joint_sets"] += 1
            pose = actor["pose"]
            leaves = pose.get("client_leaves", [])
            ladder = [l for l in leaves if l[1].startswith("ladder_") and l[6] > 0]
            if -5550 < y < -5100:
                counts[name]["wire_exit_to_ladder_band"] += 1
            ladder11 = y < -5400 and 11 in actor["stack"]
            if ladder11:
                counts[name]["ladder_state_joint_sets"] += 1
            motion = [l for l in leaves if ("walk" in l[1] or "run" in l[1])
                      and "idle" not in l[1] and l[6] > 0 and in_transfer]
            if name == "Foley":
                for leaf in leaves:
                    if leaf[6] > 0:
                        clip_counts[leaf[1]] += 1
            if not (ladder11 or (name == "Foley" and motion)):
                continue
            sample = {"name": name, "slot": actor["slot"], "game_ms": f["game_ms"],
                      "render_ms": f["render_ms"], "snap_ms": f["snap_ms"], "alpha": f["alpha"],
                      "game_origin": actor["game_origin"], "display_origin": actor["display_origin"],
                      "stack": actor["stack"], "stance_mask": actor["stance_mask"],
                      "bone_count": pose["bone_count"], "bone_indices": pose["bone_ids"],
                      "bone_local_xyz": {joint: pose["model_local"][joint] for joint in BONES}}
            if ladder11:
                clip_samples.append(dict(sample, leaves=ladder))
            if name == "Foley" and motion:
                walking.append(dict(sample, leaves=motion))
    commands = [c for _, c in route["actions"]]
    banned = {"setviewpos", "give", "timescale", "noclip", "g_playerstart", "cl_paused",
              "map_restart", "devmap", "map", "setorigin", "missionSuccess"}
    if any(c.split() and c.split()[0] in banned for c in commands):
        raise ValueError("A captured player command changed the route")
    return {"raw_jsonl_sha256": hashlib.sha256(raw).hexdigest(),
            "course_json_sha256": hashlib.sha256(route_data).hexdigest(),
            "binaries_sha256": frames[0]["binaries_sha256"],
            "input_save_sha256": "ea6f8bc393c577b4a63c44f1362be4125b695896d1b8224725786481f586c8eb",
            "observer": frames[-1], "recorded_ladder_arrivals": route["seen"],
            "last_player_sample": route["player"][-1] if route["player"] else None,
            "recorded_player_actions": len(commands), "actor_coverage": counts,
            "model_space_bone_order": BONES, "client_leaf_fields":
                ["definition_index", "name", "phase", "old_phase", "cycle", "goal_weight", "weight"],
            "origin_interpolation_abs_max_axis_error": extent(origin_errors),
            "origin_interpolation_at_most_0.0005": sum(x <= .0005 for x in origin_errors),
            "state11_ladder_joint_samples": clip_samples, "foley_positive_locomotion_joint_samples": walking,
            "foley_node1_to_node2": {"position_rows_interior": foley_ground_rows, "joint_sets_interior": foley_pose_rows,
                                    "first_last_interior": [first_move, last_move],
                                    "positive_named_leaf_counts_in_recorded_clocks": movement_clocks},
            "foley_observed_origins_first_last": [foley_first, foley_last],
            "foley_visible_cache_positive_weight_leaves": clip_counts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pairs", nargs="+", type=Path, help="pose.jsonl and COURSE.json for each run, optionally gzipped")
    cli.add_argument("-o", "--output", required=True, type=Path)
    args = cli.parse_args()
    if len(args.pairs) % 2:
        cli.error("each observer trace needs a corresponding course recording")
    out = [summarize(record, course) for record, course in zip(args.pairs[::2], args.pairs[1::2])]
    args.output.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

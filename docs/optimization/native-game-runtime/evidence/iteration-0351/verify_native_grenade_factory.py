"""Verify the native GAME grenade factory against recorded original GAME witnesses."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile

COUNTERS = ("locate", "precache", "model_query", "model_validate", "config_reads", "config_writes", "link",
            "unlink", "sights", "boxes")
FIELDS = ("status", "current_missile", "allocations", "out_slot", "body_live", "body_health", "reentry",
          "timer", "ammo", "prepared", "busy", "held", "deadline", "model", "damage", "inner_damage",
          "outer_damage", "radius", "original_mask", "missile_profile", "owner", "network_weapon",
          "linear_tick", "angular_tick", "trajectory_kinds", "published_origin_angles")
NAMES = (
    "explicit_fuse", "zero_fuse", "client_timer_override", "client_no_override", "empty_projectile_model",
    "four_distinct_weapon_fields", "actor_new_cached_launch", "actor_new_from_live_recompute",
    "actor_new_empty_ammo", "actor_new_negative_pitch_seed", "stale_weapon_revision", "registry_revoked_during_model",
    "published_slot_reused", "reentry_same_factory", "caller_refuses_before_allocation", "caller_refuses_after_link",
    "physical_tick_advances_during_link", "link_without_a_world_cluster", "dead_actor_releases_preparation",
    "living_actor_unprepared", "held_missile_refused_by_new_route", "resource_revoked_at_final_validation",
    "existing_model_configstring", "new_slot_published_by_locate", "client_respawned_during_link", "client_timer_restored_on_refusal",
)
RETAIL = {0:"factory_explicit_775", 1:"factory_zero_fuse", 2:"factory_client_timer",
          3:"factory_zero_client_timer", 4:"factory_no_model", 5:"factory_registered_damage_fields",
          6:"actor_new_cached_launch", 8:"actor_new_without_ammo_decrement", 9:"actor_new_downward_second_seed"}
SUCCESS = set(RETAIL) | {7,13,17,22,23}
SEED = 0x50182918


def f32(n):
    return struct.unpack("<f",struct.pack("<f",float(n)))[0]


def step(seed):
    return (seed*214013+2531011) & 0xFFFFFFFF


def parse(lines):
    assert len(lines) == len(NAMES), lines
    records = []
    for index,name in enumerate(NAMES):
        columns = lines[index].split()
        assert len(columns) == 52 and int(columns[0]) == index, lines[index]
        ops = dict(zip(COUNTERS,map(int,columns[1:11]),strict=True))
        data = dict(zip(FIELDS,map(lambda n:int(float(n)),columns[12:38]),strict=True))
        record = {"name":name, "operations":ops, "aim_x":f32(columns[11]), **data}
        for start,key in zip((38,41,44,47),("origin","velocity","angles","angular_velocity"),strict=True):
            record[key] = [f32(n) for n in columns[start:start+3]]
        record["next_draw"] = int(float(columns[50]))
        record["timer_at_model"] = int(float(columns[51]))
        records.append(record)
    return records


def verify(driver, dll, weapon, evidence):
    original = json.loads((evidence / "iteration-0350/RETAIL_GRENADE_FACTORY.json").read_bytes())
    original_arc = json.loads((evidence / "iteration-0349/RETAIL_GRENADE_OWNER.json").read_bytes())
    payload = weapon.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == original["original_weapon_sha256"]
    stock = original["original_weapon_fields"]
    model_bytes = stock["projectileModel"].encode("ascii")
    no_model = payload.replace(b"\\projectileModel\\"+model_bytes+b"\\",b"\\projectileModel\\\\",1)
    assert payload != no_model
    altered = payload
    for field,new in zip(("damage","explosionInnerDamage","explosionOuterDamage","explosionRadius"),
                         (37,183,41,297),strict=True):
        prefix = b"\\" + field.encode("ascii") + b"\\"
        original_pair = prefix + str(stock[field]).encode("ascii") + b"\\"
        assert altered.count(original_pair) == 1
        altered = altered.replace(original_pair,prefix+str(new).encode("ascii")+b"\\",1)
    with tempfile.TemporaryDirectory(dir=driver.resolve().parent) as scratch:
        nomodel = Path(scratch)/"no-model"
        modified = Path(scratch)/"distinct-damage"
        nomodel.write_bytes(no_model)
        modified.write_bytes(altered)
        result = subprocess.run([driver,dll,weapon,nomodel,modified],capture_output=True,encoding="utf-8")
        if result.returncode or result.stderr:
            raise RuntimeError(f"Native GAME fixture returned {result.returncode}:\n{result.stderr}\n{result.stdout}")
    rows = parse(result.stdout.splitlines())
    for i,record in enumerate(rows):
        opts = record["operations"]
        completed = i in SUCCESS
        expected_status = 1 if completed else -2 if i == 19 else -1 if i == 20 else 0
        assert record["status"] == expected_status, record
        assert record["current_missile"] == completed and record["busy"] in (0,-1), record
        assert record["out_slot"] == ((132 if i == 23 else 128) if completed else 1999), record
        assert record["body_live"] == (completed or i == 12), record
        assert record["allocations"] == (2 if i == 12 else 0 if i in (10,14,18,19,20) else 1), record
        assert opts["link"] == (completed or i in (12,15,16,21,24,25)), record
        assert opts["locate"] == (i == 23), record
        assert opts["unlink"] == (i in (11,15,16,21,24,25)), record
        assert record["body_health"] == (321 if i == 12 else 0), record
        assert (opts["sights"],opts["boxes"],record["aim_x"]) == ((3,1,297) if i == 7 else (0,0,-1)), record
        seed = 1 if i == 9 else SEED
        assert record["next_draw"] == step(step(step(seed)) if record["allocations"] else seed) >> 17, record
        if completed:
            assert tuple(record[k] for k in FIELDS[18:26]) == (1,1,1,1,550,550,1,1), record
            assert (opts["precache"],opts["model_query"],opts["model_validate"],opts["config_reads"],opts["config_writes"]) == (
                (0,0,0,0,0) if i == 4 else (1,1,2,3,int(i != 22))), record
            assert record["model"] == int(i != 4), record

    for index, name in RETAIL.items():
        retail, port = original["cases"][name], rows[index]
        assert port["deadline"] == retail["fuse_deadline"], (port,retail)
        assert [port[k] for k in ("damage","inner_damage","outer_damage","radius")] == retail["damage"], (port,retail)
        assert bool(port["model"]) == bool(retail["projectile_model_index"]), (port,retail)
        assert port["origin"] == retail["linear_trajectory"][2], (port,retail)
        assert port["velocity"] == retail["linear_trajectory"][3], (port,retail)
        assert port["angles"] == retail["angular_trajectory"][2], (port,retail)
        assert port["angular_velocity"] == retail["angular_trajectory"][3], (port,retail)
        assert port["next_draw"] == step(retail["final_rng"]) >> 17, (port,retail)
        if index in (6,8,9):
            assert port["ammo"] == retail["remaining_ammo"] and port["prepared"] == retail["remaining_preparation"]
            assert port["held"] == retail["actor_grenade_reference"]
    live_arc = original_arc["compared"]["actor_motion"]
    assert rows[7]["origin"] == live_arc["stored_launch"] and rows[7]["velocity"] == live_arc["result"], rows[7]
    assert rows[7]["ammo"] == 3 and rows[7]["prepared"] == 0 and rows[7]["deadline"] == 5550, rows[7]
    assert rows[2]["timer"] == rows[3]["timer"] == 0 and rows[24]["timer"] == 912 and rows[25]["timer"] == 1351
    assert all(rows[i]["timer_at_model"] == 0 for i in (2,3,24,25))
    assert rows[13]["reentry"] == 0
    assert rows[18]["ammo"] == 4 and rows[18]["prepared"] == 0
    assert rows[19]["ammo"] == 4 and rows[19]["prepared"] == 0
    assert rows[20]["held"] == 1 and rows[20]["ammo"] == 4 and rows[20]["prepared"] == 1
    return {"original_game_sha256":original["original_game_sha256"],
            "original_weapon_sha256":original["original_weapon_sha256"],
            "factory_retail_comparisons":{NAMES[i]:name for i,name in RETAIL.items()},
            "original_preparation_comparison":NAMES[7],"port_cases":rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture_dll",type=Path)
    parser.add_argument("driver",type=Path)
    parser.add_argument("weapon",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.driver,args.fixture_dll,args.weapon,args.evidence_root),indent=2))

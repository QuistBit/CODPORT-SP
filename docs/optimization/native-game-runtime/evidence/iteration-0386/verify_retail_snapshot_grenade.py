"""Pin the held grenade's original GAME writer and ENGINE snapshot reader."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ESI


ENGINE_SHA = "4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02"
ENTRY = 0x44D6B0
CONTINUE = 0x44D6BE
SKIP = 0x44D7E3
ARENA = 0x35000000


def load(path, name):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compare(game, engine, evidence):
    engine_ref = load(evidence / "iteration-0341/verify_retail_grenade_engine_paths.py", "engine_ref")
    game_ref = load(evidence / "iteration-0385/verify_retail_actor_grenade_modes.py", "game_ref")
    game_read = game_ref.image_reader(game)
    assert game_read(0x2005DE02, 6) == bytes.fromhex("8b 88 a0 00 00 00")
    assert game_read(0x2005DE0B, 9) == bytes.fromhex("83 c9 01 89 88 a0 00 00 00")
    assert game_read(0x2005DF1D, 7) == bytes.fromhex("83 a0 a0 00 00 00 fe")
    data = engine.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ENGINE_SHA
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    engine_ref.map_engine(cpu, data)
    cpu.mem_map(ARENA, 0x1000)
    assert bytes(cpu.mem_read(ENTRY, 14)) == bytes.fromhex("8b 86 a0 00 00 00 a8 01 0f 85 25 01 00 00")
    assert bytes(cpu.mem_read(0x44D6F0, 13)) == bytes.fromhex("8b 0d d4 bc 52 01 89 2c 8d d8 bc 52 01")
    assert bytes(cpu.mem_read(0x44D7DD, 6)) == bytes.fromhex("ff 05 d4 bc 52 01")
    visits = []

    def step(emulator, ip, size, context):
        if ip in (CONTINUE, SKIP):
            visits.append(ip)
            emulator.emu_stop()

    cpu.hook_add(UC_HOOK_CODE, step)
    rows = []
    for flags in (0, 1, 8, 9, 32, 33):
        cpu.reg_write(UC_X86_REG_ESI, ARENA)
        cpu.mem_write(ARENA + 0xA0, struct.pack("<I", flags))
        visits.clear()
        cpu.emu_start(ENTRY, 0, count=10)
        expected = SKIP if flags & 1 else CONTINUE
        assert visits == [expected], flags
        rows.append({"sv_flags": flags, "snapshot_candidates": "skip" if flags & 1 else "continue"})

    return {"original_game_sha256": game_ref.GAME_SHA, "original_engine_sha256": ENGINE_SHA,
            "game_writer": {"held_set": "0x2005de0b", "release_clear": "0x2005df1d", "offset": 160, "mask": 1},
            "engine_snapshot_test": hex(ENTRY), "engine_snapshot_count": "0x0152bcd4",
            "engine_skip_before_append": hex(SKIP), "controlled_flag_cases": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game", type=Path)
    p.add_argument("engine", type=Path)
    p.add_argument("evidence", type=Path)
    print(json.dumps(compare(**vars(p.parse_args())), indent=2))

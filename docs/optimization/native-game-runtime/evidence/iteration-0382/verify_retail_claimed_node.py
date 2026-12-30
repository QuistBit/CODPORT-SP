"""Run the original Sentient claimed-node setter including pathnode updates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_EIP, UC_X86_REG_ESP

CLAIM_NODE = 0x20073F30
PATH_NODE_BASE = 0x200EA5D0
NODE_STRIDE = 0x74
NOW = 550
FOREVER = 0x7FFFFFFF


def verify(game, evidence):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", evidence)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    fixture = ref.Fixture(raw)
    fixture.put(0x202DB258, NOW)
    home, next_node, neighbor = (PATH_NODE_BASE + i * NODE_STRIDE for i in (100, 101, 102))
    origin = (13., 27., 31.)
    for node in (home, next_node):
        fixture.cpu.mem_write(node + 0x4C, struct.pack("<hh", 102, -1))
    fixture.vector(home + 0x38, origin)

    def state():
        pointer = fixture.get(ref.SENTIENT + 0x40)
        return {
            "current": {0: "none", home: "home", next_node: "next"}[pointer],
            "home_deadline": fixture.get(home + 4),
            "next_deadline": fixture.get(next_node + 4),
            "neighbor_count": struct.unpack("<H", fixture.cpu.mem_read(neighbor + 0x22, 2))[0],
            "neighbor_deadline": fixture.get(neighbor + 4),
        }

    def invoke(node):
        sp = ref.STACK + 0xF000
        fixture.put(sp, ref.STOP)
        fixture.cpu.reg_write(UC_X86_REG_ESP, sp)
        fixture.cpu.reg_write(UC_X86_REG_EDI, ref.SENTIENT)
        fixture.cpu.reg_write(UC_X86_REG_ESI, node)
        fixture.cpu.emu_start(CLAIM_NODE, ref.STOP, count=2000)
        assert fixture.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
        assert fixture.cpu.reg_read(UC_X86_REG_ESP) == sp + 4
        return state()

    out = {}
    out["claim"] = invoke(home)
    assert fixture.get(home) == ref.SENTIENT
    assert fixture.vector(fixture.get(ref.SENTIENT + 0x40) + 0x38) == origin
    expected_claim = dict(current="home", home_deadline=FOREVER, next_deadline=0,
                          neighbor_count=1, neighbor_deadline=FOREVER)
    assert out["claim"] == expected_claim, out
    out["same_node"] = invoke(home)
    assert out["same_node"] == expected_claim, out
    out["switch_node"] = invoke(next_node)
    assert fixture.get(next_node) == ref.SENTIENT and fixture.get(home) == ref.SENTIENT
    assert out["switch_node"] == dict(current="next", home_deadline=NOW + 5000,
                                     next_deadline=FOREVER, neighbor_count=1,
                                     neighbor_deadline=FOREVER), out
    out["clear"] = invoke(0)
    assert out["clear"] == dict(current="none", home_deadline=NOW+5000, next_deadline=NOW+5000,
                               neighbor_count=0, neighbor_deadline=NOW+5000), out
    assert fixture.get(neighbor) == ref.SENTIENT
    return {"original_game_sha256": ref.GAME_SHA256, "cases": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))

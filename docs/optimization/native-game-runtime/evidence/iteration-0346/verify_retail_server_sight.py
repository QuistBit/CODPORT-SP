"""Compare ordered dynamic-volume visits through the original SERVER owner."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESP,
)

SIGHT, TARGET, WORLD = 0x44EAB0, 0x44E540, 0x41E960
TREE, SV_ENTITIES, ENTITIES = 0x14BD768, 0x14F5C54, 0x70040000
ENTITY_SIZE, SERVER_ENTITY_SIZE = 0x2C8, 0x6C
MASK, NONE = 0x0280E091, 2047


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("brush_fixture", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compare(engine, exe, evidence):
    base = load(evidence / "iteration-0343/verify_retail_brush_sight.py")
    mapper = base.load_engine_mapper(evidence / "iteration-0341/verify_retail_grenade_engine_paths.py")
    model, leaf, output, empty, positive, negative = (
        base.INPUT + offset for offset in (0x600, 0x700, 0x740, 0x780, 0x850, 0x890)
    )

    class Retail(base.Retail):
        def __init__(self):
            super().__init__(engine, mapper)
            self.cpu.mem_map(ENTITIES, 0x10000)
            self.write_word(0x152BC58, ENTITIES)
            self.write_word(0x152BC5C, ENTITY_SIZE)
            self.write_word(0x14BD73C, base.BRUSH_DATA)
            self.write_word(0x14BD6D4, leaf)
            self.write_word(0x14BD64C, base.INPUT + 0x7D0)
            self.write_word(model + 0x1C, 0)
            self.write_word(model + 0x20, 1)
            self.world_result = 0
            self.visits = []

        def write_word(self, address, number):
            self.cpu.mem_write(address, struct.pack("<I", number))

        def early(self, result):
            stack = self.cpu.reg_read(UC_X86_REG_ESP)
            self.cpu.reg_write(UC_X86_REG_EAX, result)
            self.cpu.reg_write(UC_X86_REG_ESP, stack + 4)
            self.cpu.reg_write(UC_X86_REG_EIP, self.word(stack))

        def observe(self, cpu, ip, size, context):
            if ip == WORLD and self.word(cpu.reg_read(UC_X86_REG_ESP) + 12) == 0:
                self.early(self.world_result)
            elif ip == TARGET:
                self.visits.append((cpu.reg_read(UC_X86_REG_EAX) - SV_ENTITIES) // SERVER_ENTITY_SIZE)
            elif ip == base.MODEL_LOOKUP:
                assert cpu.reg_read(UC_X86_REG_EAX) == 511
                self.early(model)
            else:
                super().observe(cpu, ip, size, context)

        def sector(self, address, split, children, slots):
            self.write_word(address, 0)
            self.write_word(address + 0x0C, MASK)
            self.cpu.mem_write(address + 0x10, base.floats((split,)))
            self.write_word(address + 0x20, children[0])
            self.write_word(address + 0x24, children[1])
            self.write_word(address + 0x14, SV_ENTITIES + slots[0] * SERVER_ENTITY_SIZE if slots else 0)
            for i, slot in enumerate(slots):
                following = SV_ENTITIES + slots[i+1] * SERVER_ENTITY_SIZE if i+1 < len(slots) else 0
                self.write_word(SV_ENTITIES + slot * SERVER_ENTITY_SIZE + 4, following)

        def query(self, a, b, near_y, far_y, passes, world):
            self.world_result = world
            self.visits = []
            for slot, x, y, owner in ((3,0,0,NONE), (8,6,near_y,NONE),
                                      (9,-6,far_y,3 if passes[1] == 3 else NONE), (10,0,0,NONE)):
                address = ENTITIES + slot * ENTITY_SIZE
                self.cpu.mem_write(address, bytes(ENTITY_SIZE))
                self.write_word(address + 0xF8, owner)
                self.write_word(address + 0xC4, MASK)
                self.cpu.mem_write(address + 0xE0, base.floats((x,y,0)))
                self.cpu.mem_write(address + 0xAC, base.floats((-1,-1,-1,1,1,1)))
            self.sector(TREE, 0, (positive,negative), (10,))
            self.sector(positive, -1000, (empty,empty), (8,))
            self.sector(negative, 1000, (empty,empty), (9,))
            for i, v in enumerate(((a,0,0),(b,0,0),(-1,-1,-1),(1,1,1))):
                self.cpu.mem_write(base.INPUT + 16 * i, base.floats(v))
            self.write_word(output, 0)
            self.call(SIGHT,base.CALL_END,(output,base.INPUT+48,*passes,MASK,0),
                      eax=base.INPUT+16,ecx=base.INPUT+32,edx=base.INPUT)
            return struct.unpack("<i", self.cpu.mem_read(output,4))[0], self.visits

    retail = Retail()
    rs = subprocess.run([str(exe.resolve())], capture_output=True, check=True, text=True)
    by_name = {}
    for line in rs.stdout.splitlines():
        label, status, *visits = line.split()
        by_name[label] = {"result": int(status), "visited_targets": list(map(int, visits))}
    records = {}
    for label, a, b, near_y, far_y, passes, world in (
        ("world_first",8,-8,0,0,(NONE,NONE),29),
        ("positive_then_negative",8,-8,0,0,(NONE,NONE),0),
        ("negative_then_positive",-8,8,0,0,(NONE,NONE),0),
        ("near_child_clear",8,-8,8,0,(NONE,NONE),0),
        ("both_children_clear",8,-8,8,8,(NONE,NONE),0),
        ("one_side_prunes_far",8,5,8,0,(NONE,NONE),0),
        ("two_passes",8,-8,0,0,(8,3),0),
    ):
        result, visits = retail.query(a,b,near_y,far_y,passes,world)
        records[label] = {"result": result, "visited_targets": visits}
        assert records[label] == by_name.pop(label), (label, records[label], by_name)
    return {"engine_memory_image_sha256": mapper.ENGINE_SHA256,
            "original_and_port": records, "port": by_name}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_memory_image", type=Path)
    parser.add_argument("probe", type=Path)
    parser.add_argument("--evidence-root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(json.dumps(compare(args.engine_memory_image, args.probe, args.evidence_root), indent=2))

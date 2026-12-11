"""Execute retail's dynamic box sight dispatch with controlled linked entities."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EDI,
    UC_X86_REG_EIP, UC_X86_REG_ESP,
)

SIGHT, TARGET, TEMP, MODEL_LOOKUP, WORLD = 0x44EAB0, 0x44E540, 0x412C50, 0x412AD0, 0x41E960
TREE, SV_ENTITIES, ENTITIES = 0x14BD768, 0x14F5C54, 0x70040000
ENTITY_SIZE, SERVER_ENTITY_SIZE = 0x2C8, 0x6C
MASK, NONE = 0x0280E091, 2047
ZERO = (0, 0, 0)
UNIT = ((-1, -1, -1), (1, 1, 1))


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("brush_fixture", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compare(engine, exe, evidence):
    base = load(evidence / "iteration-0343/verify_retail_brush_sight.py")
    mapper = base.load_engine_mapper(evidence / "iteration-0341/verify_retail_grenade_engine_paths.py")
    model = base.INPUT + 0x600
    leaf_ref = base.INPUT + 0x700
    output = base.INPUT + 0x740
    empty_sector = base.INPUT + 0x780
    cvar = base.INPUT + 0x7D0
    child_sector = base.INPUT + 0x850

    class Retail(base.Retail):
        def __init__(self):
            super().__init__(engine, mapper)
            self.cpu.mem_map(ENTITIES, 0x10000)
            self.write_word(0x152BC58, ENTITIES)
            self.write_word(0x152BC5C, ENTITY_SIZE)
            self.write_word(0x14BD73C, base.BRUSH_DATA)
            self.write_word(0x14BD6D4, leaf_ref)
            self.write_word(0x14BD64C, cvar)
            self.write_word(TREE, 0)
            self.write_word(TREE + 0x0C, MASK)
            self.cpu.mem_write(TREE + 0x10, base.floats((-10000,)))
            self.write_word(TREE + 0x20, empty_sector)
            self.write_word(TREE + 0x24, empty_sector)
            self.write_word(model + 0x18 + 4, 0)
            self.write_word(model + 0x18 + 8, 1)
            self.world_result = 0
            self.calls = []

        def write_word(self, address, number):
            self.cpu.mem_write(address, struct.pack("<I", number))

        def early_return(self, result):
            stack = self.cpu.reg_read(UC_X86_REG_ESP)
            self.cpu.reg_write(UC_X86_REG_EAX, result)
            self.cpu.reg_write(UC_X86_REG_ESP, stack + 4)
            self.cpu.reg_write(UC_X86_REG_EIP, self.word(stack))

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == WORLD and self.word(stack + 12) == 0:
                self.calls.append(["world", self.world_result])
                self.early_return(self.world_result)
            elif ip == TARGET:
                slot = (cpu.reg_read(UC_X86_REG_EAX)-SV_ENTITIES)//SERVER_ENTITY_SIZE
                self.calls.append(["target", slot])
            elif ip == TEMP:
                slot = (cpu.reg_read(UC_X86_REG_ECX)-0xAC-ENTITIES)//ENTITY_SIZE
                self.calls.append(["temporary_capsule" if self.word(stack+8) else "temporary_box", slot])
            elif ip == MODEL_LOOKUP:
                assert cpu.reg_read(UC_X86_REG_EAX) in (510, 511)
                self.early_return(model)
            else:
                return super().observe(cpu, ip, size, context)

        def entity(self, slot, owner=NONE, capsule=False, origin=ZERO, bounds=UNIT, contents=MASK):
            address = ENTITIES + slot*ENTITY_SIZE
            self.cpu.mem_write(address, bytes(ENTITY_SIZE))
            self.write_word(address+0xF8, owner)
            self.write_word(address+0xA0, 0x200 if capsule else 0)
            self.write_word(address+0xC4, contents)
            self.cpu.mem_write(address+0xE0, base.floats(origin))
            self.cpu.mem_write(address+0xAC, base.floats(bounds[0]+bounds[1]))

        def query(self, start, end, bounds, slots, passes=(NONE, NONE), world=0, child=()):
            self.world_result = world
            self.calls = []
            self.write_word(TREE+0x20, child_sector if child else empty_sector)
            if child:
                self.write_word(child_sector, 0)
                self.write_word(child_sector+0x0C, MASK)
                self.cpu.mem_write(child_sector+0x10, base.floats((-10000,)))
                self.write_word(child_sector+0x20, empty_sector)
                self.write_word(child_sector+0x24, empty_sector)
            for sector, members in ((TREE, slots),(child_sector, child)):
                self.write_word(sector+0x14, SV_ENTITIES+members[0]*SERVER_ENTITY_SIZE if members else 0)
                for i, slot in enumerate(members):
                    following = SV_ENTITIES+members[i+1]*SERVER_ENTITY_SIZE if i+1<len(members) else 0
                    self.write_word(SV_ENTITIES+slot*SERVER_ENTITY_SIZE+4, following)
            for i, vector in enumerate((start, end, *bounds)):
                self.cpu.mem_write(base.INPUT+16*i, base.floats(vector))
            self.write_word(output, 0xCAFEBABE)
            self.call(SIGHT, base.CALL_END, (output, base.INPUT+48, *passes, MASK, 0),
                      eax=base.INPUT+16, ecx=base.INPUT+32, edx=base.INPUT)
            return self.word(output), self.calls[:]

    retail = Retail()
    geometry = []
    asym = ((0, -2, -1), (4, 2, 5))
    wide_target = ((-3, -3, -0.5), (3, 3, 0.5))
    shifted_target = ((-1, -2, -3), (3, 2, 5))
    for label, start, end, hull, origin, bounds in (
        ("cross",(8,0,0),ZERO,UNIT,ZERO,UNIT),
        ("miss",(8,4,0),(0,4,0),UNIT,ZERO,UNIT),
        ("end_tangent",(8,0,0),(2,0,0),UNIT,ZERO,UNIT),
        ("parallel_boundary",(8,2,0),(0,2,0),UNIT,ZERO,UNIT),
        ("stationary_inside",ZERO,ZERO,UNIT,ZERO,UNIT),
        ("offset_hull",(18,6,4),(12,6,4),asym,(10,6,4),shifted_target),
        ("wide_near_corner",(8,3,0),(0,3,0),UNIT,ZERO,wide_target),
        ("wide_z_miss",(8,0,1.75),(0,0,1.75),UNIT,ZERO,wide_target),
        ("asymmetric_target_midpoint",(8,1,1),(3.75,1,1),UNIT,ZERO,shifted_target),
    ):
        for capsule in (0,1):
            geometry.append((label+("_capsule" if capsule else "_box"),capsule,start,end,hull,origin,bounds))
    lines = [" ".join(str(x) for x in (capsule,*start,*end,*hull[0],*hull[1],*origin,*bounds[0],*bounds[1]))
             for _,capsule,start,end,hull,origin,bounds in geometry]
    result = subprocess.run([str(exe.resolve())],input="\n".join(lines)+"\n",
                            text=True,capture_output=True,check=True)
    records = result.stdout.splitlines()
    assert len(records) == len(lines)
    cases = {}
    for case, record in zip(geometry, records):
        label,capsule,start,end,hull,origin,bounds=case
        retail.entity(8,capsule=capsule,origin=origin,bounds=bounds)
        value, calls = retail.query(start,end,hull,(8,))
        assert value in (0, 0xFFFFFFFF)
        assert bool(value) == bool(int(record)), (label,value,record,calls)
        assert calls == [["world",0],["target",8],["temporary_capsule" if capsule else "temporary_box",8]]
        cases[label] = {"hit": bool(value), "calls": calls}
    assert cases["wide_near_corner_box"]["hit"] and not cases["wide_near_corner_capsule"]["hit"]

    for label, slot, owner, contents, passes, world, accepted, visited in (
        ("skip_first",2,NONE,MASK,(2,3),0,False,True),
        ("skip_second",3,NONE,MASK,(2,3),0,False,True),
        ("owner_first",8,2,MASK,(2,3),0,False,True),
        ("owner_second",8,3,MASK,(2,3),0,False,True),
        ("same_owner_first",8,4,MASK,(2,3),0,False,True),
        ("same_owner_second",8,5,MASK,(2,3),0,False,True),
        ("none_owner_is_raw",8,NONE,MASK,(2,NONE),0,True,True),
        ("contents_mismatch",8,NONE,0x10000000,(2,3),0,False,True),
        ("world_before_targets",8,NONE,MASK,(2,3),29,False,False),
    ):
        retail.entity(2,owner=NONE if label=="none_owner_is_raw" else 4)
        retail.entity(3,owner=5)
        retail.entity(slot,owner=owner,contents=contents)
        value,calls = retail.query((8,0,0),ZERO,UNIT,(slot,),passes,world)
        expected = [["world",world]]
        if visited:
            expected.append(["target",slot])
        if accepted:
            expected.append(["temporary_box",slot])
        assert calls == expected and value == (world if world else 0xFFFFFFFF if accepted else 0), (label,calls,value)
        cases[label] = {"engine_output": value, "calls": calls}

    retail.entity(8,origin=(0,8,0))
    retail.entity(9)
    retail.entity(10,capsule=True)
    value,calls=retail.query((8,0,0),ZERO,UNIT,(8,9,10))
    assert value == 0xFFFFFFFF and calls == [
        ["world",0],["target",8],["temporary_box",8],["target",9],["temporary_box",9]
    ]
    cases["first_dynamic_block_stops_walk"] = {"engine_output":value,"calls":calls}
    retail.entity(8)
    retail.entity(9)
    value,calls = retail.query((8,0,0),ZERO,UNIT,(8,),child=(9,))
    assert value == 0xFFFFFFFF and calls == [["world",0],["target",9],["temporary_box",9]]
    cases["child_block_precedes_parent_list"] = {"engine_output": value, "calls": calls}
    retail.entity(9,origin=(0,8,0))
    value,calls = retail.query((8,0,0),ZERO,UNIT,(8,),child=(9,))
    assert value == 0xFFFFFFFF and calls == [
        ["world",0],["target",9],["temporary_box",9],["target",8],["temporary_box",8]
    ]
    cases["child_clear_reaches_parent_list"] = {"engine_output": value, "calls": calls}
    return {"engine_memory_image_sha256": mapper.ENGINE_SHA256, "cases": cases}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_memory_image",type=Path)
    parser.add_argument("probe",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args=parser.parse_args()
    print(json.dumps(compare(args.engine_memory_image,args.probe,args.evidence_root),indent=2))

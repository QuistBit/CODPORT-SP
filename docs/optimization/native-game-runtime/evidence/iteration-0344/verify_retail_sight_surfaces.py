"""Compare both original surface paths with the V59 noncapsule candidate."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP,
)


def load(path, name):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(engine, probe, brush_path, mapper_path):
    base = load(brush_path, "brush_fixture")
    mapper = base.load_engine_mapper(mapper_path)
    curve_entry, mesh_entry, sphere_consumer = 0x415F40, 0x41A3B0, 0x4196F0
    patch, facets, planes, triangles = (base.INPUT + i for i in (0x900, 0xA00, 0xD00, 0xF00))
    zero = (0, 0, 0)

    class Retail(base.Retail):
        def __init__(self):
            super().__init__(engine, mapper)
            self.cpu.mem_write(0x13F9E54, struct.pack("<I", 1))
            self.mesh_shapes = []

        def observe(self, cpu, ip, size, context):
            if ip == sphere_consumer:
                state = cpu.reg_read(UC_X86_REG_EDX)
                assert self.word(state + 0xF4) == 1
                radius, height = struct.unpack("<2f", cpu.mem_read(state + 0xF8, 8))
                self.mesh_shapes.append((radius, height))
            else:
                super().observe(cpu, ip, size, context)

        def prepare(self, box, start, end, mins, maxs):
            for i, vector in enumerate((start, end, mins, maxs)):
                self.cpu.mem_write(base.INPUT + i * 0x10, base.floats(vector))
            self.call(base.SET_UP, base.PREPARED, (0, base.INPUT, 0, 0, base.CONTENTS, int(not box), 0),
                      eax=base.INPUT + 0x30, ecx=base.INPUT + 0x20, edx=base.INPUT + 0x10)
            state = self.cpu.reg_read(UC_X86_REG_ESP) + 0x18
            assert self.word(state + 0xF4) == int(not box)
            return state

        def curve(self, box, sloped, inward, start, end, mins, maxs):
            state = self.prepare(box, start, end, mins, maxs)
            face = (0, 0.6, 0.8, 0) if sloped else (0, 0, 1, 0)
            definitions = [face, (1, 0, 0, 2), (-1, 0, 0, 2), (0, 1, 0, 2), (0, -1, 0, 2),
                           tuple(-x for x in face[:3]) + (4,)]
            if inward:
                definitions[1] = tuple(-x for x in definitions[1])
            for i, plane in enumerate(definitions):
                signbits = sum((x < 0) << bit for bit, x in enumerate(plane[:3]))
                self.cpu.mem_write(planes + i * 20, base.floats(plane) + struct.pack("<I", signbits))
            self.cpu.mem_write(facets, bytes(320))
            self.cpu.mem_write(facets, struct.pack("<7I", 0, 5, 1, 2, 3, 4, 5))
            self.cpu.mem_write(facets + 0x70, struct.pack("<I", int(inward)))
            self.cpu.mem_write(patch, struct.pack("<4I", len(definitions), planes, 1, facets))
            stack = base.STACK - 0x2000
            self.cpu.mem_write(stack, struct.pack("<2I", base.CALL_END, state))
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EDX, patch)
            self.cpu.emu_start(curve_entry, base.CALL_END, count=8000)
            return self.result()

        def mesh(self, box, down, _unused, start, end, mins, maxs):
            state = self.prepare(box, start, end, mins, maxs)
            face = (0, 0, 1, 0)
            bary = (0.125, 0, 0, -0.25, 0, 0.125, 0, -0.25)
            self.cpu.mem_write(triangles, bytes(128))
            self.cpu.mem_write(triangles, struct.pack("<HBB", 1, int(down), 0) + base.floats(face + bary))
            stack = base.STACK - 0x2000
            self.cpu.mem_write(stack, struct.pack("<I", base.CALL_END))
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EDX, state)
            self.cpu.reg_write(UC_X86_REG_EAX, triangles)
            before = len(self.mesh_shapes)
            self.cpu.emu_start(mesh_entry, base.CALL_END, count=8000)
            hit = self.result()
            assert len(self.mesh_shapes) == before + 1
            shape = self.mesh_shapes[-1]
            return hit, shape

        def result(self):
            assert self.cpu.reg_read(UC_X86_REG_EIP) == base.CALL_END
            result = self.cpu.reg_read(UC_X86_REG_EAX)
            assert result in (0, 1), result
            return 1 - result

    # Terrain cases stay inside the authored triangle's barycentric range.
    # This exercises the original box adapter and the actual face kernel.
    normal = ((-1, -1, -1), (1, 1, 5))
    wide = ((-2, -2, -1), (2, 2, 1))
    squat = ((-3, -3, -0.5), (3, 3, 0.5))
    cases = []
    for kind, label, variant, inward, start, end, hull in (
        (0,"curve_front",0,0,(0,0,8),(0,0,-1),normal),
        (0,"curve_back",0,0,(0,0,-9),(0,0,2),normal),
        (0,"curve_border_miss",0,0,(4,0,8),(4,0,-1),normal),
        (0,"curve_border_near",0,0,(2.75,0,8),(2.75,0,-1),normal),
        (0,"curve_inward_near",0,1,(2.75,0,8),(2.75,0,-1),normal),
        (0,"curve_ramp",1,0,(0,1,7),(0,1,-1),wide),
        (0,"curve_ramp_short",1,1,(2.5,1,7),(2.5,1,1.25),squat),
        (0,"curve_stationary",1,0,(0,0,0),(0,0,0),normal),
        (1,"mesh_front",0,0,(0,0,8),(0,0,-1),normal),
        (1,"mesh_miss_away",0,0,(0,0,1),(0,0,9),normal),
        (1,"mesh_squat",0,0,(0,0,8),(0,0,0),squat),
        (1,"mesh_squat_down",1,0,(0,0,8),(0,0,0),squat),
        (1,"mesh_tall_down",1,0,(0,0,8),(0,0,-0.5),normal),
        (1,"mesh_edge_height",0,0,(0,0,8),(0,0,0.75),wide),
    ):
        for box in (True, False):
            cases.append((label + ("_box" if box else "_capsule"), kind, box, variant, inward, start, end, *hull))

    lines = [" ".join(str(x) for x in (kind, int(box), variant, inward, *start, *end, *mins, *maxs))
             for _, kind, box, variant, inward, start, end, mins, maxs in cases]
    driver = subprocess.run([str(probe.resolve())], input="\n".join(lines)+"\n",
                            text=True, capture_output=True, check=True)
    records = driver.stdout.splitlines()
    assert len(records) == len(cases)
    retail = Retail()
    observed = {}
    for case, record in zip(cases, records):
        name, kind, box, variant, inward, start, end, mins, maxs = case
        if kind:
            hit, shape = retail.mesh(box, variant, inward, start, end, mins, maxs)
            radius, height = shape
            expected_radius = (maxs[0]-mins[0])*0.5
            assert height == (maxs[2]-mins[2])*0.5
            assert radius == (expected_radius if box else min(expected_radius, height))
            item = {"hit": hit, "terrain_radius": radius, "terrain_half_height": height}
        else:
            hit = retail.curve(box, variant, inward, start, end, mins, maxs)
            item = {"hit": hit}
        assert hit == int(record), (name, item, record)
        observed[name] = item
    assert {row["hit"] for row in observed.values()} == {0, 1}
    return {"engine_memory_image_sha256": mapper.ENGINE_SHA256, "cases": observed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_memory_image", type=Path)
    parser.add_argument("probe", type=Path)
    parser.add_argument("--evidence-root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    base = args.evidence_root
    print(json.dumps(run(args.engine_memory_image, args.probe,
        base / "iteration-0343/verify_retail_brush_sight.py",
        base / "iteration-0341/verify_retail_grenade_engine_paths.py"), indent=2))

"""Compare noncapsule brush sight with the saved retail ENGINE."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP,
    UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

SET_UP, PREPARED, BRUSH = 0x41E960, 0x41EE13, 0x41D8F0
MODEL_LOOKUP, MEMSET = 0x412AD0, 0x42B1D0
STACK, INPUT, CALL_END = 0x7000F000, 0x70020000, 0x70030000
BRUSH_DATA, BRUSH_SIDES, PLANES = INPUT + 0x200, INPUT + 0x240, INPUT + 0x280
CONTENTS = 0x0280E091


def load_engine_mapper(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_engine_map", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def floats(values):
    return struct.pack("<" + "f" * len(values), *values)


class Retail:
    def __init__(self, path, mapper):
        binary = path.read_bytes()
        assert hashlib.sha256(binary).hexdigest() == mapper.ENGINE_SHA256
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        mapper.map_engine(self.cpu, binary)
        self.cpu.mem_map(0x70000000, 0x40000)
        self.cpu.mem_write(0x14BD6EC, struct.pack("<I", BRUSH_DATA))
        self.cpu.hook_add(UC_HOOK_CODE, self.observe)

    def word(self, address):
        return struct.unpack("<I", self.cpu.mem_read(address, 4))[0]

    def vector(self, address):
        return struct.unpack("<3f", self.cpu.mem_read(address, 12))

    def observe(self, cpu, ip, _size, _context):
        stack = cpu.reg_read(UC_X86_REG_ESP)
        if ip == MODEL_LOOKUP:
            assert cpu.reg_read(UC_X86_REG_EAX) == 0
            result = INPUT + 0x600
        elif ip == MEMSET:
            output, value, size = [self.word(stack + i) for i in (4, 8, 12)]
            assert size == 0x118 and value == 0
            cpu.mem_write(output, bytes(size))
            result = output
        else:
            return
        cpu.reg_write(UC_X86_REG_EAX, result)
        cpu.reg_write(UC_X86_REG_ESP, stack + 4)
        cpu.reg_write(UC_X86_REG_EIP, self.word(stack))

    def call(self, entry, stop, arguments, *, eax=0, ecx=0, edx=0):
        self.cpu.mem_write(STACK, struct.pack("<" + "I" * (len(arguments) + 1), CALL_END, *arguments))
        self.cpu.reg_write(UC_X86_REG_ESP, STACK)
        self.cpu.reg_write(UC_X86_REG_FPCW, 0x027F)
        self.cpu.reg_write(UC_X86_REG_EAX, eax)
        self.cpu.reg_write(UC_X86_REG_ECX, ecx)
        self.cpu.reg_write(UC_X86_REG_EDX, edx)
        self.cpu.emu_start(entry, stop, count=5000)
        assert self.cpu.reg_read(UC_X86_REG_EIP) == stop

    def brush(self, box, start, end, mins, maxs, origin, brush, planes):
        for i, vector in enumerate((start, end, mins, maxs)):
            self.cpu.mem_write(INPUT + i * 0x10, floats(vector))
        self.call(SET_UP, PREPARED, (0, INPUT, 0, 0, CONTENTS, int(not box), 0),
                  eax=INPUT + 0x30, ecx=INPUT + 0x20, edx=INPUT + 0x10)
        state = self.cpu.reg_read(UC_X86_REG_ESP) + 0x18
        centered_start = self.vector(state)
        centered_end = self.vector(state + 12)
        extents = self.vector(state + (0x34 if box else 0x10C))
        assert self.word(state + 0xF4) == int(not box)
        if any(origin):
            centered_start = tuple(a - b for a, b in zip(centered_start, origin))
            centered_end = tuple(a - b for a, b in zip(centered_end, origin))
            self.cpu.mem_write(state, floats(centered_start))
            self.cpu.mem_write(state + 12, floats(centered_end))
        self.cpu.mem_write(BRUSH_DATA + 4, floats(brush[0] + brush[1]))
        self.cpu.mem_write(BRUSH_DATA + 0x1C, struct.pack("<II", len(planes), BRUSH_SIDES))
        for i, (n, distance) in enumerate(planes):
            address = PLANES + 0x20 * i
            signbits = sum((x < 0) << bit for bit, x in enumerate(n))
            self.cpu.mem_write(address, floats(n + (distance,)) + bytes((3, signbits, 0, 0)))
            self.cpu.mem_write(BRUSH_SIDES + 8 * i, struct.pack("<II", address, 0))
        # Keep the original query scratch above the brush call's stack.
        stack = STACK - 0x2000
        self.cpu.mem_write(stack, struct.pack("<II", CALL_END, BRUSH_DATA))
        self.cpu.reg_write(UC_X86_REG_ESP, stack)
        self.cpu.reg_write(UC_X86_REG_ECX, state)
        self.cpu.emu_start(BRUSH, CALL_END, count=5000)
        assert self.cpu.reg_read(UC_X86_REG_EIP) == CALL_END
        result = self.cpu.reg_read(UC_X86_REG_EAX)
        assert result in (0, 1)
        return result, centered_start, centered_end, extents


def cases():
    standard = ((-1, -1, -1), (1, 1, 1))
    short = ((-1, -1, -1), (1, 1, 5))
    wide = ((-2, -3, -1), (4, 1, 7))
    brush = ((-10, -10, -10), (10, 10, 10))
    diagonal = ((0.6, 0.8, 0), 1.6)
    ramp = ((0, 0.6, 0.8), 1.6)
    zero = (0, 0, 0)
    for name, start, end, hull, local, planes in (
        ("simple", (20, 0, 0), (0, 0, 0), standard, zero, ()),
        ("miss", (20, 12, 0), (0, 12, 0), standard, zero, ()),
        ("boundary_parallel", (20, 11, 0), (0, 11, 0), standard, zero, ()),
        ("boundary_end_only", (20, 0, 0), (11, 0, 0), standard, zero, ()),
        ("stationary_inside", (0, 0, 0), (0, 0, 0), standard, zero, ()),
        ("stationary_outside", (12, 0, 0), (12, 0, 0), standard, zero, ()),
        ("diagonal_separates_box", (4, 4, 0), (2, 2, 0), standard, zero, (diagonal,)),
        ("negative_corner", (-4, -4, 0), (-2, -2, 0), standard, zero, (((-0.6, -0.8, 0), 1.6),)),
        ("variable_top", (0, 4, 4), (0, 2, 2), short, zero, (ramp,)),
        ("offset_inline_brush", (27, -10, 9), (24, -12, 3), short, (25, -12, 3), (ramp,)),
        ("asymmetric_axes", (13.5, 14, -5), (11.5, 14, -6), wide, zero, (diagonal,)),
        ("oblique_corner_pair", (3, 5, 0), (1.25, 2, 0), standard, zero,
         (diagonal, ((-0.8, 0.6, 0), 0.25))),
    ):
        for box in (True, False):
            yield name + ("_box" if box else "_capsule"), (box, start, end, *hull, local, brush, planes)
    for height in (1.25, 2.0, 4.0, 9.0):
        for direction in (-1, 1):
            normal = (0.6 * direction, 0, 0.8)
            start = (8 * direction, 0, 3)
            end = (3 * direction, 0, -0.5)
            yield f"arc_{height}_{direction}", (True, start, end, short[0], (1, 1, height), zero, brush, ((normal, 1.6),))


def command_line(case):
    box, start, end, mins, maxs, origin, brush, planes = case
    values = (int(box), len(planes), *start, *end, *mins, *maxs, *origin, *brush[0], *brush[1],
              *(x for normal, distance in planes for x in (*normal, distance)))
    return " ".join(str(x) for x in values)


def run(engine, probe, mapper):
    retail = Retail(engine, mapper)
    samples = list(cases())
    data = "\n".join(command_line(case) for _, case in samples) + "\n"
    driver = subprocess.run([str(probe.resolve())], input=data, text=True, capture_output=True, check=True)
    records = driver.stdout.splitlines()
    assert len(records) == len(samples)
    observed = {}
    for (name, case), line in zip(samples, records):
        native = retail.brush(*case)
        cells = line.split()
        candidate = (int(cells[0]), *(tuple(float(v) for v in cells[i:i + 3]) for i in (1, 4, 7)))
        assert native[0] == candidate[0], (name, native, candidate)
        assert floats(sum(native[1:], ())) == floats(sum(candidate[1:], ())), (name, native, candidate)
        observed[name] = {"hit": native[0], "start": native[1], "end": native[2], "extents": native[3]}
    for name in ("diagonal_separates_box", "negative_corner"):
        assert observed[name + "_box"]["hit"] == 1 and observed[name + "_capsule"]["hit"] == 0
    return {"engine_memory_image_sha256": mapper.ENGINE_SHA256, "cases": observed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_memory_image", type=Path)
    parser.add_argument("probe", type=Path)
    parser.add_argument("--mapper", type=Path, default=(
        Path(__file__).resolve().parent.parent / "iteration-0341" / "verify_retail_grenade_engine_paths.py"
    ))
    args = parser.parse_args()
    print(json.dumps(run(args.engine_memory_image, args.probe, load_engine_mapper(args.mapper)), indent=2))

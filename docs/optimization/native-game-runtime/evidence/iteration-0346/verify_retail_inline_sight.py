"""Compare transformed inline box setup and brush blocking against retail ENGINE."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP,
)

TRANSFORM, MODEL, BOX_HANDLE = 0x41EF80, 1, 511
ZERO = (0, 0, 0)
UNIT = ((-1, -1, -1), (1, 1, 1))
THIN = ((-2, -10, -3), (2, 10, 3))
ASYM = ((-2, -0.75, -1.25), (4.25, 2.5, 6.75))


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("brush_fixture", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def floats_as_words(data):
    return struct.unpack("<9I", data)


def compare(engine, exe, evidence):
    base = load(evidence / "iteration-0343/verify_retail_brush_sight.py")
    mapper = base.load_engine_mapper(evidence / "iteration-0341/verify_retail_grenade_engine_paths.py")

    class Retail(base.Retail):
        def observe(self, cpu, ip, size, context):
            if ip != base.MODEL_LOOKUP:
                return super().observe(cpu, ip, size, context)
            assert cpu.reg_read(UC_X86_REG_EAX) == self.handle
            stack = cpu.reg_read(UC_X86_REG_ESP)
            cpu.reg_write(UC_X86_REG_EAX, base.INPUT + 0x600)
            cpu.reg_write(UC_X86_REG_ESP, stack + 4)
            cpu.reg_write(UC_X86_REG_EIP, self.word(stack))

        def transformed(self, start, end, bounds, origin, angles, brush, handle):
            self.handle = handle
            self.cpu.mem_write(base.BRUSH_DATA + 4, base.floats(brush[0] + brush[1]))
            self.cpu.mem_write(base.BRUSH_DATA + 0x1C, bytes(8))
            for i, vector in enumerate((start, end, *bounds, origin, angles)):
                self.cpu.mem_write(base.INPUT + 16 * i, base.floats(vector))
            self.call(TRANSFORM, base.PREPARED,
                      (0, base.INPUT, base.INPUT + 16, handle, base.CONTENTS, base.INPUT + 64, 0),
                      eax=base.INPUT + 32, ecx=base.INPUT + 48, edx=base.INPUT + 80)
            state = self.cpu.reg_read(UC_X86_REG_ESP) + 0x18
            assert self.word(state + 0xF4) == 0
            values = bytes(self.cpu.mem_read(state, 24)) + bytes(self.cpu.mem_read(state + 0x34, 12))
            stack = base.STACK - 0x2000
            self.cpu.mem_write(stack, struct.pack("<II", base.CALL_END, base.BRUSH_DATA))
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_ECX, state)
            self.cpu.emu_start(base.BRUSH, base.CALL_END, count=5000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == base.CALL_END
            return self.cpu.reg_read(UC_X86_REG_EAX), floats_as_words(values)

    cases = (
        ("unrotated_translation", (18, 8, 2), (0, 8, 2), UNIT, (2, 3, 0), ZERO, THIN, MODEL),
        ("unrotated_axis_parallel_clear", (12, 8, 0), (12, -8, 0), UNIT, ZERO, ZERO, THIN, MODEL),
        ("yaw_only_hits", (5, 20, 0), (5, 0, 0), UNIT, ZERO, (0, 90, 0), THIN, MODEL),
        ("yaw_only_misses", (20, 5, 0), (0, 5, 0), UNIT, ZERO, (0, 90, 0), THIN, MODEL),
        ("pitch_only", (20, 2, 7), (0, 0, 1), UNIT, ZERO, (90, 0, 0), THIN, MODEL),
        ("roll_only", (0, 7, 1), (-0.5, 7, 2), UNIT, ZERO, (0, 0, 90), THIN, MODEL),
        ("mixed_centered", (6, -7, 12), (-3, 4, 2), UNIT, ZERO, (17, -31, 81), THIN, MODEL),
        ("mixed_asymmetric", (19, 13, -2), (9, -1, 4), ASYM, (5, 7, 1.75), (24, 53, -11), THIN, MODEL),
        ("mixed_negative", (-32, -40, -30), (-18, -23, -8), ASYM, (-20, -35, -7), (-113, 197, -60), THIN, MODEL),
        ("settled_inside", (3, 5, 7), (3, 5, 7), UNIT, (3, 5, 7), (12, 24, 78), THIN, MODEL),
        ("settled_outside", (-3, 5, 7), (-3, 5, 7), UNIT, (3, 5, 7), (12, 24, 78), THIN, MODEL),
        ("thin_float", (0.008, -0.75, 4.25), (1.125, -0.8125, 7.25), ((-1.6, -1.6, -0.75), (1.6, 1.6, 1.25)),
         (-1.25, 1, 6), (0.001, -0.03, 0.19), THIN, MODEL),
        ("precision_recentering", (11.245, -0.123, 32.65), (13.77, -5.551, 19.6),
         ((-12.31, -1.0, -0.125), (13.15, 8.6, 26.235)), (4.8, -71.35, 40), (91.6, 123.49, -74.26), THIN, MODEL),
        ("translated_reference_scale", (2400.5, -1381, 116), (2430, -1390, 112),
         ((-1, -1, -1), (1, 1, 1)), (2420, -1400, 100), (16, -23, 63), THIN, MODEL),
        ("temporary_box_ignores_angles", (12, 5, 0), (0, 5, 0), UNIT, ZERO, (0, 90, 0), THIN, BOX_HANDLE),
    )
    lines = []
    for _, start, end, bounds, origin, angles, brush, handle in cases:
        query_angles = ZERO if handle == BOX_HANDLE else angles
        lines.append(" ".join(str(x) for x in (*start, *end, *bounds[0], *bounds[1], *origin,
                                                *query_angles, *brush[0], *brush[1])))
    result = subprocess.run([str(exe.resolve())], input="\n".join(lines) + "\n", text=True,
                            capture_output=True, check=True).stdout.splitlines()
    assert len(result) == len(cases)
    retail = Retail(engine, mapper)
    records = {}
    for case, record in zip(cases, result):
        name, *inputs = case
        hit, words = retail.transformed(*inputs)
        fields = record.split()
        candidate = tuple(int(word, 16) for word in fields[1:])
        assert hit in (0, 1) and hit == int(fields[0]), (name, hit, record)
        assert candidate == words, (name, tuple(map(hex, words)), tuple(map(hex, candidate)))
        records[name] = {"hit": bool(hit), "prepared_words": fields[1:]}
    assert records["yaw_only_hits"]["hit"] and not records["yaw_only_misses"]["hit"]
    return {"engine_memory_image_sha256": mapper.ENGINE_SHA256, "cases": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_memory_image", type=Path)
    parser.add_argument("probe", type=Path)
    parser.add_argument("--evidence-root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(json.dumps(compare(args.engine_memory_image, args.probe, args.evidence_root), indent=2))

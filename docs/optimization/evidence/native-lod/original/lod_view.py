"""Execute retail view setup and portal view save/restore on controlled inputs."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn.x86_const import UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW

HERE = Path(__file__).resolve().parent
RENDERER = HERE.parents[1] / "native-client-runtime/renderer"
sys.path.insert(0, str(RENDERER))
from lod_retail import BASE, ENTITY, LAB, SIGNED_IMAGE, STACK, RetailLOD

VIEW = 0x1536030
VIEW_SIZE = 0x98 * 4


def execute(machine, start, stop):
    machine.emu_start(start, stop, count=2048)
    if machine.reg_read(UC_X86_REG_EIP) != stop:
        raise ValueError(f"Did not reach {stop:#x} from {start:#x}")


def check_fov(engine):
    machine = engine.u
    result = []
    cases = json.loads((HERE / "lod_view.json").read_bytes())
    if len(cases) != 7:
        raise ValueError("Expected the seven recorded view setups")
    for x, y, scale, bias, stored_bias, stored_multiplier in cases:
        engine.put(STACK + 0x148, "2f", x, y)
        for address, handle, value in ((0x1534484, LAB + 0x2000, scale), (0x1534430, LAB + 0x2100, bias)):
            engine.put(address, "I", handle)
            engine.put(handle + 0x1C, "f", value)
        machine.reg_write(UC_X86_REG_ESI, ENTITY)
        machine.reg_write(UC_X86_REG_ESP, STACK)
        machine.reg_write(UC_X86_REG_FPCW, 0x027F)
        execute(machine, 0x4DF17B, 0x4DF244)
        raw = machine.mem_read(STACK + 0x150, 8)
        actual_bias, bits = struct.unpack("<fI", raw)
        if raw != struct.pack("<ff", stored_bias, stored_multiplier):
            raise ValueError(f"Unexpected view setup for {x}, {y}, {scale}, {bias}: {actual_bias}, {bits:#x}")
        multiplier, = struct.unpack("<f", struct.pack("<I", bits))
        result.append(dict(fov_x=x, fov_y=y, scale=scale, bias=bias, stored_bias=actual_bias,
                           multiplier=multiplier, multiplier_bits=f"{bits:08x}"))
    return result


def check_portal(engine, image):
    edges = {
        0x4DF265: 0x4CB270,   # main view
        0x4CAC6A: 0x4C9FF0,   # portal coordinate transform
        0x4CAD2D: 0x4CB270,   # portal view
        0x4CB1A2: 0x506980,   # composite
        0x4CB1AC: 0x4FA790,   # single model
        0x5069E8: 0x4DF2D0,   # distance, outside model loop
        0x506A06: 0x480DD0,   # select per model
        0x4FA79F: 0x4DF2D0,   # single model distance
        0x4FA7AB: 0x480DD0,   # single model selection
    }
    for call, target in edges.items():
        opcode, displacement = struct.unpack_from("<Bi", image, call - BASE)
        if opcode != 0xE8 or call + 5 + displacement != target:
            raise ValueError(f"Expected call {call:#x} to {target:#x}")
    machine = engine.u
    # Distinct data at every dword verifies both full copies, including origin, bias and multiplier.
    main_view = struct.pack("<152I", *range(1, 153))
    machine.mem_write(VIEW, main_view)
    machine.reg_write(UC_X86_REG_ESP, STACK)
    execute(machine, 0x4CABFB, 0x4CAC1E)
    for offset in (0x68, 0x2C8):
        if machine.mem_read(STACK + offset, VIEW_SIZE) != main_view:
            raise ValueError(f"Portal stack copy at {offset:#x} disagrees with the source")
    # Simulate the nested view having overwritten the global; execute only the real restore block.
    machine.mem_write(VIEW, bytes(VIEW_SIZE))
    machine.reg_write(UC_X86_REG_ESP, STACK - 4)  # caller still owns the argument to R_RenderView
    execute(machine, 0x4CAD32, 0x4CAD45)
    if machine.mem_read(VIEW, VIEW_SIZE) != main_view:
        raise ValueError("Original main view was not restored")
    return dict(view_size_bytes=VIEW_SIZE, checked_direct_calls=len(edges), saved_copies=2, restored_copies=1)


def run(path):
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != SIGNED_IMAGE:
        raise ValueError("Provide the matching flat ENGINE research image")
    oracle = RetailLOD(image)
    return dict(image_sha256=SIGNED_IMAGE, view_setup=check_fov(oracle), portal=check_portal(oracle, image))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="Path to the local flat ENGINE image")
    args = parser.parse_args()
    print(json.dumps(run(args.image), indent=2))

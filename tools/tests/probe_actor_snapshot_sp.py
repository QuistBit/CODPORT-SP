"""Exercise the original SP snapshot accessor, centity copy and origin interpolation.

Supply the decoded ENGINE image and the retail SP cgamex86.dll (or its mapped image).
Requires the Unicorn Python package. No game files are written.
"""
import argparse
import hashlib
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX,
                               UC_X86_REG_EDX,
                               UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP)

ENGINE_SHA = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
CGAME_SHA = "816a26bc520e229f6d3a1fd3fbf0b6ae747d5e9cc3e976ebf19cda544a510d75"


CGAME_DISK_SHA = "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"


def mapped_cgame(pe):
    """Rebuild this identified PE image at its preferred base without loading any DLL."""
    header = struct.unpack_from("<I", pe, 60)[0]
    optional = header + 24
    sections = optional + struct.unpack_from("<H", pe, header + 20)[0]
    image_size, headers_size = struct.unpack_from("<II", pe, optional + 56)
    result = bytearray(image_size)
    result[:headers_size] = pe[:headers_size]
    for i in range(struct.unpack_from("<H", pe, header + 6)[0]):
        address, length, offset = struct.unpack_from("<III", pe, sections + 40*i + 12)
        result[address:address+length] = pe[offset:offset+length]
    return bytes(result)


def load_image(cpu, path, base, digest):
    data = path.read_bytes()
    if digest == CGAME_SHA and hashlib.sha256(data).hexdigest() == CGAME_DISK_SHA:
        data = mapped_cgame(data)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected image at {path}")
    cpu.mem_map(base, (len(data) + 4095) & ~4095)
    cpu.mem_write(base, data)


def put(cpu, address, value):
    cpu.mem_write(address, struct.pack("<I", value))


def run(cpu, start, stop):
    cpu.emu_start(start, stop, count=40000)
    if cpu.reg_read(UC_X86_REG_EIP) != stop:
        raise ValueError(f"Instruction window {start:x} did not reach {stop:x}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("cgame", type=Path)
    args = parser.parse_args()
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    load_image(cpu, args.engine, 0x400000, ENGINE_SHA)
    load_image(cpu, args.cgame, 0x30000000, CGAME_SHA)
    scratch = 0x4000000
    cpu.mem_map(scratch, 0x50000)
    pool, command, snap, cent, sp, stop = (scratch + n for n in
                                           (0, 0x10000, 0x20000, 0x30000, 0x40000, 0x41000))
    if struct.unpack("<I", cpu.mem_read(0x403e10 + 0xf8 * 4, 4))[0] != 0x403d6f:
        raise ValueError("CGAME syscall 0xf8 table mismatch")

    # Interleave entity IDs across the end of the server snapshot ring.
    put(cpu, 0x1426e6c, 10)
    put(cpu, 0x142fe38, 1)
    put(cpu, 0x1437230, 0x7fe)
    put(cpu, 0x142f2a8, 0x801)
    put(cpu, 0x143722c, 3)
    put(cpu, 0x142fe40, 1500)
    ids = (7, 3, 12)
    for i, entity in enumerate(ids):
        put(cpu, 0x1437238 + ((0x7fe + i) & 0x7ff) * 4, entity)
    put(cpu, sp, stop)
    cpu.reg_write(UC_X86_REG_ESP, sp)
    cpu.reg_write(UC_X86_REG_EAX, 10)
    cpu.reg_write(UC_X86_REG_EBX, snap)
    run(cpu, 0x401140, stop)
    assert cpu.reg_read(UC_X86_REG_EAX) == 1
    assert struct.unpack("<4I", cpu.mem_read(snap + 0x73e8, 16)) == (3, *ids)
    assert struct.unpack("<I", cpu.mem_read(snap + 4, 4))[0] == 1500

    put(cpu, 0x152bc58, pool)
    put(cpu, 0x152bc5c, 0x2c8)
    for entity in ids:
        # Isolate the case body before the dispatcher's common epilogue.
        put(cpu, command + 4, entity)
        cpu.reg_write(UC_X86_REG_ESI, command)
        run(cpu, 0x403d6f, 0x403d7f)
        address = cpu.reg_read(UC_X86_REG_EAX)
        assert address == pool + 0x2c8 * entity
        payload = bytes((i + entity) & 0xff for i in range(0x9c))
        cpu.mem_write(address, payload)
        cpu.mem_write(cent, b"\xab" * 0x140)
        cpu.reg_write(UC_X86_REG_EDX, cent)
        run(cpu, 0x300222de, 0x300222ed)
        assert cpu.mem_read(cent + 0x9b, 0x9e) == b"\xab" + payload + b"\xab"

    # Execute both trajectory evaluations and all three x87 interpolations.
    cpu.mem_write(cent, bytes(0x178))
    for offset, position in ((0x14, (10., -4., 8.)), (0xb0, (30., 12., -8.))):
        cpu.mem_write(cent + offset + 0xc, struct.pack("<3f", *position))
    put(cpu, 0x3010b8a8, snap)
    put(cpu, 0x3010b8ac, snap + 0x100)
    put(cpu, snap + 0x104, 1550)
    for f in (0., 0.25, 0.5, 1.):
        cpu.mem_write(0x3011e098, struct.pack("<f", f))
        cpu.reg_write(UC_X86_REG_ESI, cent)
        cpu.reg_write(UC_X86_REG_ESP, sp)
        run(cpu, 0x30016340, stop)
        observed = struct.unpack("<3f", cpu.mem_read(cent + 0x150, 12))
        assert observed == (10 + 20*f, -4 + 16*f, 8 - 16*f), observed
    print("PASS SP snapshot ring wrap, 3 entity lookups and 156-byte copies, 4 client fractions")


if __name__ == "__main__":
    main()

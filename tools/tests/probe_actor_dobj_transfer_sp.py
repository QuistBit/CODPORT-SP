"""Check the two recovered retail SP hand-offs on fixed synthetic DObjs in x86 emulation."""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("engine", type=Path)
parser.add_argument("--unicorn-path", type=Path)
args = parser.parse_args()
if args.unicorn_path:
    sys.path.insert(0, str(args.unicorn_path))
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ESP

image = args.engine.read_bytes()
assert hashlib.sha256(image).hexdigest() == "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
emu = Uc(UC_ARCH_X86, UC_MODE_32)
# Only code pages with the four unmodified entry points are executable.
ranges = [(0x430F10, 0x430F2C), (0x431150, 0x4311EF),
          (0x44D8E0, 0x44D91F), (0x47B010, 0x47B088)]
for start, end in ranges:
    page = start & ~4095
    emu.mem_map(page, 4096)
    emu.mem_write(start, image[start - 0x400000:end - 0x400000])
    emu.mem_protect(page, 4096, 5)
for start, size in [(0x880000, 0x22000), (0xA6D000, 0x1000), (0x100000, 0x10000), (0x200000, 0x10000)]:
    emu.mem_map(start, size, 3)

def put(address, fmt, value):
    emu.mem_write(address, struct.pack("<" + fmt, value))

def get(address, fmt):
    return struct.unpack("<" + fmt, emu.mem_read(address, struct.calcsize(fmt)))[0]

def check_code(uc, address, size, data):
    assert any(start <= address < end for start, end in ranges), hex(address)

def call(address):
    sp = 0x20FF00
    stop = 0x13579000
    put(sp, "I", stop)
    emu.reg_write(UC_X86_REG_ESP, sp)
    emu.emu_start(address, stop, count=150000)
    assert emu.reg_read(UC_X86_REG_ESP) == sp + 4
    return emu.reg_read(UC_X86_REG_EAX)

emu.hook_add(UC_HOOK_CODE, check_code)
server, client, objects, flags, nodes = 0x886F10, 0x89FC88, 0x888020, 0x887F10, 0xA6D010
def refs(obj):
    return (get(flags + obj // 4, "B") >> (2 * (obj % 4))) & 3

def set_refs(obj, bits):
    addr = flags + obj // 4
    shift = 2 * (obj % 4)
    put(addr, "B", (get(addr, "B") & ~(3 << shift)) | bits << shift)

# Slot 3 participates in handle exchange but is below the clock-transfer loop.
# Slot 6 has a DObj without an animation tree. Slot 2047 is the last valid index.
for slot, obj, tree in [(3, 13, 0x100000), (4, 10, 0x101000), (6, 15, 0), (2047, 14, 0x102000)]:
    put(server + slot * 2, "H", obj)
    set_refs(obj, 2)
    put(objects + obj * 0x58, "I", tree)
put(client + 4 * 2, "H", 11)
set_refs(11, 3)  # Retain another reference. Destruction is outside this test.

def make_tree(tree, ids):
    definition = tree + 0x200
    put(tree, "I", definition)
    for ordinal, (info, count, first) in enumerate(ids):
        put(tree + 8 + 2 * ordinal, "H", info)
        put(definition + 8 + 8 * ordinal, "H", count)
        put(definition + 14 + 8 * ordinal, "H", first)

make_tree(0x100000, [(6, 0, 0)])
# Node 2 is absent; the nonzero entry beneath it must not be reached.
make_tree(0x101000, [(1, 2, 1), (2, 0, 0), (0, 1, 3), (3, 0, 0)])
make_tree(0x102000, [(4, 1, 1), (5, 0, 0)])
before = {}
for info in range(1, 7):
    before[info] = bytes((info * 19 + i) & 255 for i in range(0x44))
    emu.mem_write(nodes + info * 0x44, before[info])

call(0x431150)
for slot in range(2048):
    assert get(client + slot * 2, "H") == get(server + slot * 2, "H")
assert refs(11) == 2
for obj in (10, 13, 14, 15):
    assert refs(obj) == 3
emu.reg_write(UC_X86_REG_EAX, 4)
assert call(0x430F10) == objects + 10 * 0x58
call(0x44D8E0)
for info, original in before.items():
    expected = bytearray(original)
    if info in (1, 2, 4, 5):
        for source, dest, length in [(0x2C, 0x0C, 4), (0x32, 0x14, 2), (0x38, 0x1C, 4),
                                     (0x40, 0x24, 4), (0x34, 0x18, 4), (0x3C, 0x20, 4)]:
            expected[dest:dest + length] = original[source:source + length]
    assert emu.mem_read(nodes + info * 0x44, 0x44) == expected, info
print("PASS: 2048 handles, reference bits, client getter, 4 reached and 2 untouched records")

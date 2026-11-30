"""Execute the FACE provider's real source-ordinal commands on the stock x86 engine."""
import hashlib
import struct

import verify_retail_xanim_commands as engine
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn import x86_const as reg


class FaceRetail(engine.Retail):
    def __init__(self, image, definitions, clips):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        self.uc.mem_map(engine.BASE, (len(image) + 4095) & ~4095)
        self.uc.mem_write(engine.BASE, image)
        self.uc.mem_map(engine.TREE, 0x20000)
        self.uc.mem_map(engine.STACK - 0xF000, 0x10000)
        self.uc.mem_map(engine.RETURN, 4096)
        defs = engine.TREE + 0x2000
        strings = engine.TREE + 0x8000
        bank = engine.TREE + 0x10000
        self.order = [d[1] for d in definitions]
        self.source = {native: source for source, native in enumerate(self.order)}
        self.put(engine.TREE, "I", defs)
        self.put(defs + 4, "H", len(definitions))
        self.put(0xA8F648, "I", 1)
        self.put(0x8D8BF8, "I", strings)
        self.put(0xA6D000, "I", 0)
        self.put(0xA6D01A, "H", 1)
        for slot in range(1, 128):
            self.put(engine.POOL + 68 * slot + 10, "H", slot + 1)
        children = [[] for _ in definitions]
        for source, native, parent, flags in definitions[1:]:
            children[parent].append(native)
        leaves = {}
        for index, (source, phases) in enumerate(clips.items()):
            addr = bank + index * 0x800
            leaves[source] = addr
            self.put(strings + (source + 1) * 8, "H", 10)
            self.put(addr + 4, "I", addr + 0x100)
            self.put(addr + 0x114, "I", addr + 0x200)
            for i, phase in enumerate(phases):
                self.put(addr + 0x200 + i * 8, "HHf", i + 1, 0, phase)
        for source, native, parent, flags in definitions:
            addr = defs + 8 + native * 8
            self.put(addr, "HH", len(children[source]), self.order[parent])
            if children[source]:
                begin = min(children[source])
                assert sorted(children[source]) == list(range(begin, begin + len(children[source])))
                self.put(addr + 4, "HH", flags, begin)
            else:
                self.put(addr + 4, "I", leaves.get(source, 0))
        self.uc.reg_write(reg.UC_X86_REG_FPCW, 0x027F)
        self.uc.reg_write(reg.UC_X86_REG_FPTAG, 0xFFFF)
        self.uc.reg_write(reg.UC_X86_REG_MXCSR, 0x1F80)

    def rows(self):
        rows = []
        for source in range(len(self.order)):
            address = self.row_address(source)
            if address is None:
                continue
            descendant, cursor, token, client = struct.unpack("<4H", self.uc.mem_read(address, 8))
            row = [source, self.source[descendant], cursor, token, client]
            for offset in (40, 12):
                phase, old, cycle, previous, fade, goal, current, rate = struct.unpack(
                    "<IIHHIIII", self.uc.mem_read(address + offset, 28))
                row.extend((phase, old, fade, goal, current, rate, cycle, previous))
            rows.append(row)
        return rows


def verify(path, witness):
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != engine.CHECKSUM:
        raise ValueError("The original ENGINE image has a different digest")
    lines = iter(line.split() for line in witness.read_text().splitlines())
    definitions = []; clips = {}; checked = commands = 0; original = None
    for op, *rest in lines:
        if op == "D":
            definitions.append(tuple(map(int, rest)))
        elif op == "M":
            clips[int(rest[0])] = list(map(float, rest[2:]))
            assert len(clips[int(rest[0])]) == int(rest[1])
        elif op == "NEW":
            original = None
        elif op == "P":
            node, phase = int(rest[0]), float(rest[1])
            address = original.row_address(node)
            original.put(address + 40, "ffHH", phase, .25, 2, 1)
        elif op == "K":
            if not original:
                original = FaceRetail(image, definitions, clips)
            node, token = map(int, rest[:2]); weight, blend, rate = map(float, rest[2:5])
            original.execute((2, node, 0, token, weight, blend, rate, int(rest[5])))
            rows = []
            while True:
                kind, *row = next(lines)
                if kind == "END":
                    break
                assert kind == "R"
                rows.append(list(map(lambda x: int(x, 16), row)))
            expected = original.rows()
            if rows != expected:
                delta = next(((a, b) for a, b in zip(rows, expected) if a != b), ())
                raise AssertionError(f"command {commands} source {node}: {len(rows)}/{len(expected)} rows; first {delta}")
            checked += len(expected)
            commands += 1
        else:
            raise ValueError(op)
    assert commands == 23 and len(definitions) == 2078 and len(clips) == 5
    print(f"retail 0x47D8B0: {commands} committed calls, {checked} paired-clock and registration rows")

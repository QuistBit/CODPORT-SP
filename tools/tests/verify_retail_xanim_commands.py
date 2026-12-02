"""Compare materialization, registration and both clock banks against original x86.

Requires Unicorn 2 and the local fixed-up ENGINE image, which is SHA-256 checked.
Pass the compiled xanim_commands_test executable as the second argument. No
original bytes are redistributed. All game code runs inside the memory emulator.
"""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn import x86_const as reg

BASE = 0x400000
TREE = 0x3000000
DEFS = TREE + 0x200
STRINGS = TREE + 0x1000
CLIP = TREE + 0x2000
PARTS = TREE + 0x2100
NOTES = TREE + 0x2200
STACK = 0x310F000
RETURN = 0x3200000
POOL = 0xA6D010
CHECKSUM = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
PARENT = (0, 0, 0, 1, 1, 1, 2, 2, 3, 3)
FLAGS = (0, 5, 1, 1, 0, 0, 0, 0, 0, 0)
ENTRY = (0x47E5D0, 0x47E4E0, 0x47D8B0, 0x47D910, 0x47D560, 0x47D590)

# Each entry is the same command for both engines:
# kind, source ordinal, exclusive stop, note token, weight, blend, rate, restart.
COMMANDS = (
    (1, 8, 0, 0, 0, .5, 2, 0),      # absent weight zero, structural ancestors only
    (0, 8, 0, 0, 0, .5, 2, 0),      # absent weight zero, raise ancestors
    (0, 8, 0, 0, 1, 0, 1, 0),
    (0, 9, 0, 0, 1, 0, 1, 0),
    (0, 3, 0, 24, 1, 0, 1, 0),      # equally weighted children, first native child wins
    (6, 1, 0, 0, .25, .125, 2, 0),  # fixture writes distinct client and sync clocks
    (6, 3, 0, 0, .5, .25, .5, 0),
    (0, 8, 0, 21, 1, .5, 1, 0),     # sync phase .25, first equal mark
    (6, 1, 0, 0, 1, .75, 2, 0),
    (0, 3, 0, 24, 1, 0, 1, 0),      # phase exactly 1, no next mark
    (6, 9, 0, 0, .75, .5, 1.5, 0),
    (2, 5, 0, 22, .5, .25, 2, 0),  # fade and unname immediate siblings
    (3, 8, 1, 33, .5, .5, 2, 1),   # limited knob and forced sync reset
    (0, 6, 0, 0, 1, .25, 1, 0),
    (1, 7, 0, 29, .75, .25, .5, 0),
    (2, 2, 0, 14, .5, .125, 1, 0), # branch and direct sibling cancellation
    (4, 5, 0, 0, 0, .25, 0, 0),
    (5, 1, 0, 0, 0, .25, 0, 0),
    (3, 7, 0, 0, 1, .75, 1, 0),
    (4, 2, 0, 0, 0, .0005, 0, 0),
    (0, 4, 0, 0, .0005, .25, 1, 0), # unallocated sub-threshold target
    (0, 0, 0, 31, .5, .75, 2, 0),  # branch without eligibility flags keeps token
    (5, 0, 0, 0, 0, 0, 0, 0),
)


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


class Retail:
    def __init__(self, image, reverse):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        self.uc.mem_map(BASE, (len(image) + 4095) & ~4095)
        self.uc.mem_write(BASE, image)
        self.uc.mem_map(TREE, 0x4000)
        self.uc.mem_map(STACK - 0xF000, 0x10000)
        self.uc.mem_map(RETURN, 4096)
        self.order = [0, 2, 1, 5, 4, 3, 7, 6, 9, 8] if reverse else list(range(10))
        self.put(TREE, "I", DEFS)
        self.put(DEFS + 4, "H", len(PARENT))
        self.put(0xA8F648, "I", 1)  # server bank
        self.put(0x8D8BF8, "I", STRINGS)
        self.put(0xA6D000, "I", 0)
        self.put(0xA6D01A, "H", 1)
        for slot in range(1, 32):
            self.put(POOL + 68 * slot + 10, "H", slot + 1)
        for tok in (14, 21, 22, 24, 29, 31, 33):
            self.put(STRINGS + tok * 8, "H", 8)
        self.put(CLIP + 4, "I", PARTS)
        self.put(PARTS + 0x14, "I", NOTES)
        for i, phase in enumerate((.25, .25, .75, 1)):
            self.put(NOTES + i * 8, "HHf", i + 1, 0, phase)
        for source, parent in enumerate(PARENT):
            native = self.order[source]
            children = [self.order[i] for i in range(1, 10) if PARENT[i] == source]
            offset = DEFS + 8 + native * 8
            self.put(offset, "HH", len(children), self.order[parent])
            if children:
                self.put(offset + 4, "HH", FLAGS[source], min(children))
            else:
                self.put(offset + 4, "I", CLIP)
        self.uc.reg_write(reg.UC_X86_REG_FPCW, 0x027F)
        self.uc.reg_write(reg.UC_X86_REG_FPTAG, 0xFFFF)
        self.uc.reg_write(reg.UC_X86_REG_MXCSR, 0x1F80)

    def put(self, at, fmt, *args):
        self.uc.mem_write(at, struct.pack("<" + fmt, *args))

    def row_address(self, source):
        native = self.order[source]
        slot, = struct.unpack("<H", self.uc.mem_read(TREE + 8 + 2 * native, 2))
        return POOL + 68 * slot if slot else None

    def execute(self, c):
        kind, source, stop, token, weight, blend, rate, restart = c
        native = self.order[source]
        if kind == 6:
            r = self.row_address(source)
            assert r is not None
            self.put(r + 40, "ffHH", weight, blend, 31, 30)
            self.put(r + 12, "ffHH", blend, weight, 42, 41)
            self.put(r + 36, "f", rate)
            return
        w, t, speed = map(bits, (weight, blend, rate))
        calls = (
            ({"EBX": TREE, "ESI": native, "ECX": token}, (w, t, speed, 0, restart)),
            ({"EAX": TREE, "ECX": 0, "EDX": token}, (native, w, t, speed, restart)),
            ({"EAX": native, "ECX": TREE}, (w, t, speed, token, 0, restart)),
            ({"EAX": native}, (TREE, self.order[stop], w, t, speed, token, 0, restart)),
            ({"ECX": native, "EDX": TREE}, (t,)),
            ({"ECX": native}, (TREE, t)),
        )
        regs, args = calls[kind]
        for name in ("EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"):
            self.uc.reg_write(getattr(reg, "UC_X86_REG_" + name), regs.get(name, 0))
        self.put(STACK, "I" * (len(args) + 1), RETURN, *args)
        self.uc.reg_write(reg.UC_X86_REG_ESP, STACK)
        self.uc.emu_start(ENTRY[kind], RETURN, count=100_000)
        assert self.uc.reg_read(reg.UC_X86_REG_EIP) == RETURN

    def snapshot(self):
        result = []
        for source in range(len(PARENT)):
            r = self.row_address(source)
            if r is None:
                continue
            descendant, cursor, token, client = struct.unpack("<4H", self.uc.mem_read(r, 8))
            values = [source, self.order.index(descendant), cursor, token, client]
            for offset in (40, 12):
                phase, old, cycle, previous, remaining, goal, current, rate = struct.unpack(
                    "<IIHHIIII", self.uc.mem_read(r + offset, 28))
                values.extend((phase, old, remaining, goal, current, rate, cycle, previous))
            result.append(values)
        return result


def compare(image, exe, reverse, commands=COMMANDS):
    original = Retail(image, reverse)
    feed = "".join(" ".join(map(str, c)) + "\n" for c in commands)
    out = subprocess.run([exe, "--stream", str(int(reverse))], input=feed, text=True,
                         capture_output=True, check=True)
    lines = iter(out.stdout.splitlines())
    rows = 0
    for step, c in enumerate(commands):
        original.execute(c)
        expected = original.snapshot()
        actual = [[int(x, 16) for x in next(lines).split()] for _ in range(int(next(lines)))]
        if actual != expected:
            differences = [(x, y) for x, y in zip(actual, expected) if x != y]
            raise AssertionError(f"order {reverse}, command {step} {c}, live {len(actual)}/{len(expected)}, "
                                 f"first differing row (port, retail) {differences[:1]}")
        rows += len(actual)
    assert next(lines, None) is None
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("test_executable", type=Path)
    args = parser.parse_args()
    image = args.image.read_bytes()
    if hashlib.sha256(image).hexdigest() != CHECKSUM:
        parser.error("expected the fixed-up ENGINE image used in the actor architecture audit")
    rows = sum(compare(image, str(args.test_executable.resolve()), rev) for rev in (False, True))
    print(f"original x86: {len(COMMANDS)*2} transitions, {rows} sparse rows with both clock banks and registration")
    reached = ((0, 6, 0, 21, 1, 0, 1, 0), (0, 6, 0, 0, 1, .1, 1, 0))
    for reverse in (False, True):
        original = Retail(image, reverse)
        original.execute(reached[0])
        before = original.snapshot()
        original.execute(reached[1])
        after = original.snapshot()
        a = next(row for row in before if row[0] == 6)
        b = next(row for row in after if row[0] == 6)
        assert a[2:4] == [0, 21] and b[2:4] == [0xFFFF, 0]
        assert [row[0] for row in before] == [row[0] for row in after]
        assert all(x[:2] == y[:2] and x[4:] == y[4:] for x, y in zip(before, after))
        compare(image, str(args.test_executable.resolve()), reverse, reached)
        branch = (reached[0], (0, 2, 0, 0, .25, .1, 1, 0))
        original = Retail(image, reverse)
        original.execute(branch[0])
        named = next(row for row in original.snapshot() if row[0] == 6)
        original.execute(branch[1])
        assert named[2:4] == [0, 21]
        assert next(row for row in original.snapshot() if row[0] == 6) == named
        compare(image, str(args.test_executable.resolve()), reverse, branch)
    print("original x86 47E5D0: reached-weight SET cancels the token and cursor with both clock banks unchanged, both child orders")
    print("original x86 47E5D0: SET of an unsynchronized branch preserves its named child's full row, both child orders")
    for reverse in (False, True):
        for kind in (0, 2, 3):
            commands = ((kind, 6, 0, 21, .0005, .125, 1, 0),
                        (kind, 7, 0, 22, 1, 0, 1, 0),
                        (kind, 6, 0, 21, .0005, .125, 1, 0),
                        (kind, 7, 0, 24, .0005, .125, 1, 0))
            original = Retail(image, reverse)
            original.execute(commands[0])
            rows = {r[0]: r for r in original.snapshot()}
            assert 6 not in rows and rows[2][8] == bits(1)
            original.execute(commands[1])
            original.execute(commands[2])
            rows = {r[0]: r for r in original.snapshot()}
            assert 6 not in rows and rows[7][3] == (22 if kind == 0 else 0)
            original.execute(commands[3])
            rows = {r[0]: r for r in original.snapshot()}
            assert rows[7][3] == 24 and rows[7][8] == bits(0)
            compare(image, str(args.test_executable.resolve()), reverse, commands)
    print("original x86: positive subthreshold SET, KNOB, KNOB_ALL on absent and present targets, both child orders")


if __name__ == "__main__":
    main()

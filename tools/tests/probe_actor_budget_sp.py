"""Exercise the CoDSP stage, cursor and publication boundaries in x86 emulation.

Supply the decoded, virtual-address-mapped GAME and ENGINE images. Their
hashes are checked before execution. This test needs Unicorn 2.1.4. The
original game install is never opened for writing and the x86 image bytes are
not patched. Modelled services and the synthetic TSC are identified below.
"""

import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_EAX,
    UC_X86_REG_EBX,
    UC_X86_REG_EDX,
    UC_X86_REG_EIP,
    UC_X86_REG_ESP,
)


def probe(game_path, engine_path):
    game = game_path.read_bytes()
    engine = engine_path.read_bytes()
    assert (
        hashlib.sha256(game).hexdigest()
        == "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"
    )
    assert (
        hashlib.sha256(engine).hexdigest()
        == "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
    )
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for base, data in [(0x400000, engine), (0x20000000, game)]:
        cpu.mem_map(base, (len(data) + 4095) & ~4095)
        cpu.mem_write(base, data)
    stack, stub = 0x70000000, 0x70010000
    cpu.mem_map(stack, 0x20000)

    def put(address, value):
        cpu.mem_write(address, struct.pack("<I", value))

    def get(address):
        return struct.unpack("<I", cpu.mem_read(address, 4))[0]

    def go(pc, args=()):
        sp = stack + 0xF000
        put(sp, stub + 0x700)
        for i, n in enumerate(args):
            put(sp + 4 + i * 4, n)
        cpu.reg_write(UC_X86_REG_ESP, sp)
        cpu.emu_start(pc, stub + 0x700, count=1000000)
        assert cpu.reg_read(UC_X86_REG_EIP) == stub + 0x700

    phase, cursor, now, old, frame = (
        0x202DC160,
        0x202DC168,
        0x202DB258,
        0x202DB25C,
        0x202DB254,
    )
    entity = 0x2012FA80
    history = []
    events = []
    partial = [1, 1, 0, 0]
    prep = []
    cycles = 10000
    full_tail = []
    published = []
    draw_slices = []
    residual = []

    def boundary(_cpu, addr, _size, _user_data):
        nonlocal cycles
        sp = cpu.reg_read(UC_X86_REG_ESP)
        if cpu.mem_read(addr, 2) == b"\x0f\x31":
            cycles += 100
            cpu.reg_write(UC_X86_REG_EDX, 0)
            cpu.reg_write(UC_X86_REG_EAX, cycles)
            cpu.reg_write(UC_X86_REG_EIP, addr + 2)
        elif addr == 0x44F270:
            # Delegate ENGINE VM transport directly to GAME.vmMain. Both take
            # the command and its integer arguments in the same stack positions.
            cmd = get(sp + 4)
            assert cmd in (10, 11, 22), cmd
            if cmd == 11:
                draw_slices.append([get(sp + 8), get(sp + 12)])
            cpu.reg_write(UC_X86_REG_EIP, 0x2001CD70)
        elif addr in (stub, stub + 0x10, stub + 0x20, 0x44DA50):
            if addr == stub:
                cmd = get(sp + 4)
                assert cmd in (122, 123), cmd
                assert get(sp + 12) == 0x3D4CCCCD
                if cmd == 123:
                    prep.append(get(sp + 8))
                else:
                    assert get(sp + 16) == 1
                    events.append(("step", get(sp + 8)))
                    cpu.reg_write(UC_X86_REG_EAX, partial.pop(0))
            elif addr == stub + 0x10:
                events.append(("current", get(cursor)))
            elif addr == stub + 0x20:
                events.append(("advance", get(sp + 4)))
            elif addr == 0x44DA50:
                published.append([get(frame), get(now), len(full_tail)])
            cpu.reg_write(UC_X86_REG_EIP, get(sp))
            cpu.reg_write(UC_X86_REG_ESP, sp + 4)
        elif addr == 0x2001F801:
            full_tail.append([get(frame), get(now)])
            # End scope before GAME's finalizer. Return through its real epilogue.
            cpu.reg_write(UC_X86_REG_EIP, 0x2001F2E6)

    cpu.hook_add(UC_HOOK_CODE, boundary)
    put(0x200A4834, stub)
    put(0x200E9AB8, stub + 0x10)
    put(0x200E9AB4, stub + 0x20)
    put(now, 1950)
    put(frame, 40)
    go(0x2001F090)
    assert (get(frame), get(old), get(now), get(phase)) == (41, 1950, 2000, 0)
    for slot in (4, 5):
        cpu.mem_write(entity + slot * 0x2C8 + 0x118, b"\x01")
        cpu.mem_write(entity + slot * 0x2C8 + 6, struct.pack("<H", slot))
    put(0x202DB22C, 6)
    put(phase, 2)
    put(cursor, 4)

    def take(expected):
        go(0x2001F0C0, [0, cycles + 50])
        result = [get(phase), get(cursor), get(frame), get(old), get(now)]
        history.append(result)
        assert result == [*expected, 41, 1950, 2000], (result, expected)

    take((2, 5))
    take((2, 6))
    take((3, 4))
    assert prep == [4, 5]

    # Actual CGAME trap target, with the outer server tick already open.
    # Omit rendering and the event loop and control the timebase and budgets.
    put(0x0152E934, 1)
    put(0x014F484C, 0)
    for a in (0x0152E938, 0x014E441C):
        put(a, stub + 0x500)
        put(stub + 0x520, 1)
    put(0x013F9E38, 0)

    def sv_outer(msec):
        # Execute the normal SV block after pause, before the 50ms threshold.
        cpu.reg_write(UC_X86_REG_EBX, 0)
        cpu.reg_write(UC_X86_REG_ESP, stack + 0xE000)
        # SV has pushed three registers and allocated one word at this branch.
        put(stack + 0xE010, stub + 0x700)
        put(stack + 0xE014, msec)
        cpu.emu_start(0x44D0F9, stub + 0x700, count=1500)
        assert cpu.reg_read(UC_X86_REG_EIP) == stub + 0x700
        residual.append(get(0x014F484C))

    for _ in range(2):
        sv_outer(10)
        for i in range(10):
            put(0x0152BC84 + 4 * i, 20)
            put(0x0152BCAC + 4 * i, 0)
        # Positive prior budget. Expire at first GAME partial return.
        put(0x0152BC78, cycles - 50)
        go(0x44D200)
        assert draw_slices[-1] == [0, cycles - 150], (draw_slices, cycles)
        assert (get(phase), get(cursor), get(frame), get(now)) == (3, 4, 41, 2000)
    assert get(0x014F484C) == 20
    take((4, 6))
    take((5, 6))
    assert events == [
        ("step", 4),
        ("current", 4),
        ("step", 4),
        ("current", 4),
        ("step", 4),
        ("step", 5),
        ("advance", 2000),
    ], events
    # Independent phase 6 boundary. Mark both entity frames as already
    # serviced. GAME's genuine lastFrame guard then returns immediately.
    for slot in (4, 5):
        put(entity + slot * 0x2C8 + 0x140, get(frame))
    put(phase, 6)
    put(cursor, 4)
    take((6, 5))
    take((6, 6))
    take((7, 6))
    assert not full_tail
    go(0x2001F0C0, [0, 0])
    assert not full_tail
    sv_outer(29)
    assert get(0x014F484C) == 49 and not published and not full_tail
    sv_outer(1)
    assert full_tail == [[41, 2000]]
    assert published == [[41, 2000, 1]]
    assert draw_slices[-1] == [1, 0] and get(0x014F484C) == 0
    assert residual == [10, 20, 49, 0]
    return dict(
        phase_cursor_frame_previous_current=history,
        animation=events,
        prepare=prep,
        case11_full_deadline=draw_slices,
        residual_msec=residual,
        full_tail=full_tail,
        publication=published,
        tsc="controlled +100 cycles per RDTSC",
        scope="original control flow, controlled external services, no rendering or timing measurement",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="GAME-decoded.bin")
    parser.add_argument("engine", type=Path, help="ENGINE-final-fixups.bin")
    paths = parser.parse_args()
    print(json.dumps(probe(paths.game, paths.engine), indent=2))

"""Exercise retail SP clock producers at lifecycle boundaries without starting the game."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EIP, UC_X86_REG_ESP

IMAGES = (
    ("ENGINE-final-fixups.bin", 0x400000, "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"),
    ("GAME-decoded.bin", 0x20000000, "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"),
)
CLOCK, RESIDUAL, OPEN, GAME_TIME = 0x152E930, 0x14F484C, 0x152E934, 0x202DB258
CL_CURRENT, CL_PREVIOUS = 0x142E260, 0x142E264
FRAME_MSEC, DRAW_STEP = 0x1439380, 0x1439384
PAUSE, SERVER, SAVE = 0x14E440C, 0x14E441C, 0x152DCD8
ARENA, STACK, STOP = 0x70000000, 0x70008000, 0x70009000


def need(test, detail):
    if not test:
        raise ValueError(str(detail))


def observe(directory):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for name, base, digest in IMAGES:
        data = (directory / name).read_bytes()
        need(hashlib.sha256(data).hexdigest() == digest, name)
        cpu.mem_map(base, (len(data) + 4095) & ~4095)
        cpu.mem_write(base, data)
    cpu.mem_map(ARENA, 0x10000)

    def read(address):
        return struct.unpack("<i", cpu.mem_read(address, 4))[0]

    def write(address, value):
        cpu.mem_write(address, struct.pack("<i", value))

    def ret(value=0):
        sp = cpu.reg_read(UC_X86_REG_ESP)
        cpu.reg_write(UC_X86_REG_EAX, value)
        cpu.reg_write(UC_X86_REG_EIP, read(sp))
        cpu.reg_write(UC_X86_REG_ESP, sp+4)

    calls = []
    transition = 0
    def hook(_, pc, size, context):
        if pc == 0x44F270:
            op = read(cpu.reg_read(UC_X86_REG_ESP)+4)
            need(op in (9, 10, 11, 22, 24), op)
            calls.append([op, read(GAME_TIME), read(CLOCK)])
            if op in (10, 22):
                cpu.reg_write(UC_X86_REG_EIP, 0x2001CD70)
            else:
                ret()
        elif pc == 0x448520:
            ret(transition)
        elif pc == 0x4103E0:  # Active scene (the caller can test/set cl_paused).
            ret(1)
        elif pc in (0x40F5E0, 0x44D960, 0x42E300):
            ret()  # opener service, packet transfer, text console
    cpu.hook_add(UC_HOOK_CODE, hook)

    def run(entry, limit=STOP, msec=0):
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        write(STACK, STOP)
        write(STACK+4, msec)
        cpu.emu_start(entry, limit, count=4000)
        need(cpu.reg_read(UC_X86_REG_EIP) == limit, hex(entry))

    def state():
        return [read(a) for a in (GAME_TIME, CLOCK, RESIDUAL, OPEN, FRAME_MSEC, DRAW_STEP)]

    def initialize(game, clock, residual, opened):
        nonlocal transition
        transition = 0
        for address, value in (
            (GAME_TIME, game), (CLOCK, clock), (RESIDUAL, residual), (OPEN, opened),
            (PAUSE, ARENA), (SERVER, ARENA+0x100), (0x152E920, ARENA), (SAVE, 0),
            (0x14E55E8, 0), (0x13F9E38, 0), (FRAME_MSEC, 0), (DRAW_STEP, 0),
        ):
            write(address, value)
        calls.clear()

    write(ARENA+0x120, 1)
    results = {}

    def frame(name, msec, expected, expected_ops):
        calls.clear()
        run(0x44CF10, msec=msec)
        need(state() == expected, (name, state(), expected))
        need([c[0] for c in calls] == expected_ops, (name, calls))
        results[name] = dict(elapsed_ms=msec, after=state(), game_calls=list(calls))

    for name, time, writer, stop, cl_writer, cl_end in (
        ("map", 250, 0x44C7E6, 0x44C801, 0x44C845, 0x431CF0),
        ("restart", 500, 0x44B8CC, STOP, 0x4484C6, 0x431CF0),
    ):
        initialize(time, 9000, 8, 0)
        write(CL_CURRENT, 9000)
        write(CL_PREVIOUS, 8984)
        run(writer, stop)
        run(cl_writer, cl_end)
        need([read(CLOCK), read(RESIDUAL), read(CL_CURRENT), read(CL_PREVIOUS)] ==
             [time, 49, time, time] and [c[0] for c in calls] == [22], name)
        sp = cpu.reg_read(UC_X86_REG_ESP)
        need(bytes(cpu.mem_read(read(sp+4), 10)) == b"cl_paused\0", name)
        pause_value = bytes(cpu.mem_read(read(sp+8), 2))
        need(pause_value == (b"1\0" if name == "map" else b"0\0"), name)
        results[name+"_seed"] = dict(previous_client_ms=9000, seeded_client_ms=read(CL_CURRENT),
                                     residual_ms=read(RESIDUAL), requested_cl_paused=int(pause_value[:1]),
                                     game_calls=list(calls))

    frame("zero_elapsed_after_restart", 0, [550, 499, 49, 1, 0, 0], [10, 22])
    frame("first_due", 1, [550, 500, 0, 0, 1, 0], [22, 11, 24])

    initialize(2000, 1985, 35, 0)
    frame("three_due", 125, [2150, 2110, 10, 0, 125, 10], [10, 22, 11, 10, 11, 10, 11, 24])
    need(all(c[2] == 2110 for c in calls if c[0] in (11, 24)), calls)

    initialize(2050, 1988, 38, 1)
    write(PAUSE, ARENA+0x100)
    frame("paused_open_before_due", 8, [2050, 1996, 46, 1, 8, 8], [22])
    frame("paused_open_due", 6, [2050, 2002, 2, 0, 6, 2], [22, 11, 24])
    frame("paused_closed", 17, [2050, 2002, 2, 0, 17, 0], [])

    initialize(2050, 1968, 18, 1)
    transition = 1
    frame("transition_handled", 9, [2050, 1968, 18, 1, 0, 0], [])

    initialize(2050, 1970, 20, 1)
    write(SAVE, 1)
    frame("pending_save_align", 16, [2050, 2050, 49, 1, 80, 80], [22])
    need(read(SAVE) == 1, "save retained for the following frame")
    frame("aligned_save_then_due", 16, [2050, 2015, 15, 0, 16, 15], [22, 9, 22, 11, 24])
    need(read(SAVE) == 0, "save request consumed")

    return dict(after_fields=["GAME_ms", "ENGINE_clock_ms", "residual_ms", "open",
                              "frame_ms", "CG_draw_step_ms"],
                game_call_fields=["op", "GAME_ms_on_entry", "ENGINE_clock_on_entry"], cases=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path)
    parser.add_argument("--print", action="store_true", dest="show", help="Print the verified observations")
    args = parser.parse_args()
    actual = observe(args.images)
    expected = json.loads(Path(__file__).with_name("observations.json").read_text(encoding="utf-8"))
    need(actual == expected, "Published observations differ")
    if args.show:
        print(json.dumps(actual, indent=2))
    else:
        print(f"Verified {len(actual['cases'])} retail SP lifecycle clock cases.")


if __name__ == "__main__":
    main()

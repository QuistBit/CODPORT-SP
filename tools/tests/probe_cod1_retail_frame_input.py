"""Run retail SP ENGINE/GAME instructions for the frame and usercmd boundary."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDX, UC_X86_REG_EBP,
    UC_X86_REG_ESP, UC_X86_REG_EIP,
)


IMAGES = [
    ("ENGINE-final-fixups.bin", 0x400000, "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"),
    ("GAME-decoded.bin", 0x20000000, "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"),
]
REFERENCE = (Path(__file__).resolve().parents[2] / "docs/optimization/evidence/"
             "native-actor-runtime/stage-6/retail/frame-input.json")
FRAME, GAME_TIME, PREVIOUS = 0x202DB254, 0x202DB258, 0x202DB25C
PHASE, CURSOR = 0x202DC160, 0x202DC168
ENGINE_TIME, OPEN, RESIDUAL = 0x152E930, 0x152E934, 0x14F484C
MEMORY = 0x70000000
STOP, SYSCALL, LOCALS = MEMORY+0x8000, MEMORY+0x8010, MEMORY+0x10000
STACK, SV_CLIENT, GCLIENT = LOCALS-0x1000, MEMORY+0x20000, MEMORY+0x30000
USERCMD_SIZE = 44


def measure(directory):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for name, base, digest in IMAGES:
        data = (directory / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name}: expected SHA-256 {digest}")
        cpu.mem_map(base, (len(data)+4095) & ~4095)
        cpu.mem_write(base, data)
    cpu.mem_map(MEMORY, 0x40000)

    def word(address):
        return struct.unpack("<I", cpu.mem_read(address, 4))[0]

    def set_word(address, number):
        cpu.mem_write(address, struct.pack("<I", number & 0xffffffff))

    def native_return():
        sp = cpu.reg_read(UC_X86_REG_ESP)
        cpu.reg_write(UC_X86_REG_EAX, 0)
        cpu.reg_write(UC_X86_REG_EIP, word(sp))
        cpu.reg_write(UC_X86_REG_ESP, sp+4)

    frames, commands, admitted = [], [], []
    tsc, capture = 10000, False

    def frame(label):
        frames.append(dict(event=label, opened=word(OPEN), frame=word(FRAME),
                           game=word(GAME_TIME), previous=word(PREVIOUS), phase=word(PHASE),
                           cursor=word(CURSOR), engine=word(ENGINE_TIME), residual=word(RESIDUAL)))

    def observe(_cpu, address, _size, _user):
        nonlocal tsc
        sp = cpu.reg_read(UC_X86_REG_ESP)
        if bytes(cpu.mem_read(address, 2)) == b"\x0f\x31":
            tsc += 100
            cpu.reg_write(UC_X86_REG_EAX, tsc)
            cpu.reg_write(UC_X86_REG_EDX, 0)
            cpu.reg_write(UC_X86_REG_EIP, address+2)
        elif address == 0x44F270:
            cmd = word(sp+4)
            commands.append(cmd)
            if cmd in (6, 10, 22):
                cpu.reg_write(UC_X86_REG_EIP, 0x2001CD70)
            elif cmd in (11, 24):
                native_return()  # Phase work is covered by probe_actor_budget_sp.py.
            else:
                raise AssertionError(f"Unexpected GAME export {cmd}")
        elif address == 0x44D960:
            frame("send entry")
            native_return()
        elif address == SYSCALL:
            assert word(sp+4) == 0x46 and word(sp+8) == 0
            cpu.mem_write(word(sp+12), bytes(cpu.mem_read(SV_CLIENT+0x30, USERCMD_SIZE)))
            native_return()
        elif capture and address in (0x200124A5, 0x200129B5, 0x44918A):
            admitted.append(dict(
                branch=hex(address), open=word(OPEN), phase=word(PHASE), cursor=word(CURSOR),
                level_time=word(GAME_TIME), engine_last=word(SV_CLIENT+0x30),
                game_last=word(GCLIENT+0x73E4), previous_cmd=word(GCLIENT+0x7410),
                server_receipt=word(GCLIENT+0x7450), ps_command_time=word(GCLIENT)))
            cpu.emu_stop()

    cpu.hook_add(UC_HOOK_CODE, observe)

    def run(address, return_offset=0):
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        set_word(STACK+return_offset, STOP)
        cpu.emu_start(address, STOP, count=6000)
        if not capture and cpu.reg_read(UC_X86_REG_EIP) != STOP:
            raise AssertionError("Original frame handler did not return")

    def normal_sv(msec):
        cpu.reg_write(UC_X86_REG_EBX, 0)
        set_word(STACK+0x14, msec)
        run(0x44D0F9, 0x10)

    for address in (0x152E938, 0x14E441C):
        set_word(address, LOCALS+0x100)
    set_word(LOCALS+0x120, 1)
    set_word(0x14E440C, LOCALS+0x200)
    set_word(LOCALS+0x220, 0)
    set_word(0x152E8E8, SV_CLIENT)
    set_word(OPEN, 1)
    set_word(GAME_TIME, 2000)
    set_word(PREVIOUS, 1950)
    set_word(FRAME, 41)
    set_word(PHASE, 7)
    set_word(CURSOR, 6)
    set_word(ENGINE_TIME, 1950)
    run(0x44DA50)
    frame("publication returned")
    assert word(OPEN) == 0 and commands == [24]
    run(0x44D200)
    frame("same host frame CG trap FC returned, nonpositive budget")
    assert word(OPEN) == 1 and word(GAME_TIME) == 2050 and commands == [24, 10]
    normal_sv(8)
    frame("next normal SV partial")
    assert word(RESIDUAL) == 8 and word(ENGINE_TIME) == 1958 and commands == [24, 10, 22]

    # Re-enter the independent control from the same published frame.
    for address, number in [(OPEN, 0), (GAME_TIME, 2000), (PREVIOUS, 1950),
                            (FRAME, 41), (PHASE, 7), (RESIDUAL, 0), (ENGINE_TIME, 1950)]:
        set_word(address, number)
    normal_sv(0)
    frame("control: next normal SV with zero elapsed")
    assert word(OPEN) == 1 and word(GAME_TIME) == 2050 and commands[-2:] == [10, 22]

    # Start after decoding an individual command and before its admission.
    # The observed native branches stop before physics or the next packet record.
    capture = True
    set_word(PHASE, 3)
    set_word(CURSOR, 4)
    set_word(0x2012FA80+0x104, GCLIENT)
    set_word(0x200A4834, SYSCALL)
    cases = [(2033, 2033, 2000), (2033, 2033, 2033), (2099, 2050, 2000),
             (2999, 2999, 2000), (1, 1, 2000)]
    for index, (incoming, latest, previous_ps) in enumerate(cases, 1):
        for address, number in [(GCLIENT+0x73E0, 2), (GCLIENT, previous_ps),
                                (GCLIENT+0x73E4, 1999), (GCLIENT+0x7410, 0),
                                (GCLIENT+0x7450, 0), (SV_CLIENT+0x30, 1999),
                                (LOCALS+0x500, incoming), (STACK+0x14, latest)]:
            set_word(address, number)
        cpu.reg_write(UC_X86_REG_EBP, SV_CLIENT)
        cpu.reg_write(UC_X86_REG_EBX, LOCALS+0x500)
        run(0x449140)
        assert len(admitted) == index
        admitted[-1].update(incoming=incoming, latest=latest)
    return dict(frames=frames, commands=commands, input=admitted)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary_directory", type=Path, help="Directory of the two named memory images")
    parser.add_argument("--output", type=Path, help="Also write the verified observations to a JSON file")
    args = parser.parse_args()
    measured = measure(args.binary_directory)
    reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
    if measured != reference:
        raise ValueError("Unexpected frame/input observations:\n" + json.dumps(measured, indent=2))
    if args.output:
        args.output.write_text(json.dumps(measured, indent=2)+"\n", encoding="utf-8")
    print(f"{len(measured['frames'])} frame records, {len(measured['input'])} usercmd records"
          f" and {len(measured['commands'])} GAME dispatches match the checked-in reference.")


if __name__ == "__main__":
    main()

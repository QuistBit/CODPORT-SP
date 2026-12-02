"""Execute the original SP scheduler and verify its countdown and cooperative boundary."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_EDX,
    UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP,
)

HASHES = {
    "CoDSP.exe": "af73842df4612ac8ea0163d0d65def6f1052733d1765ec1a4c093c4cf771d79b",
    "gamex86.dll": "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577",
    "ENGINE-final-fixups.bin": "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9",
    "GAME-decoded.bin": "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9",
}
ENGINE, GAME = 0x400000, 0x20000000
LAST, H_INDEX, E_INDEX, H_RING, E_RING = 0x152BC78, 0x152BC7C, 0x152BC80, 0x152BC84, 0x152BCAC
OPEN, RESIDUAL = 0x152E934, 0x14F484C
FRAME, GAME_TIME, PREVIOUS, PHASE, CURSOR = 0x202DB254, 0x202DB258, 0x202DB25C, 0x202DC160, 0x202DC168
ARENA, STACK, STOP, GSC = 0x70000000, 0x70008000, 0x70009000, 0x70009010
MASK = 0xFFFFFFFF


def need(condition, detail):
    if not condition:
        raise ValueError(str(detail))


def signed(word):
    return (word + 0x80000000) % (1 << 32) - 0x80000000


def pe_at(image, address, length):
    pe, = struct.unpack_from("<I", image, 0x3C)
    sections, = struct.unpack_from("<H", image, pe+6)
    optional, = struct.unpack_from("<H", image, pe+20)
    base, = struct.unpack_from("<I", image, pe+52)
    for index in range(sections):
        offset = pe+24+optional+40*index
        rva, count, raw = struct.unpack_from("<III", image, offset+12)
        start = address-base-rva
        if 0 <= start and start+length <= count:
            return image[raw+start:raw+start+length]
    raise ValueError(f"No on-disk PE section for {address:#x}")


def observe(directory, install):
    blobs = {}
    for filename, digest in HASHES.items():
        root = install if filename in ("CoDSP.exe", "gamex86.dll") else directory
        blobs[filename] = (root / filename).read_bytes()
        need(hashlib.sha256(blobs[filename]).hexdigest() == digest, f"Unexpected SHA-256 for {filename}")
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for filename, base in (("ENGINE-final-fixups.bin", ENGINE), ("GAME-decoded.bin", GAME)):
        data = blobs[filename]
        cpu.mem_map(base, (len(data)+4095) & ~4095)
        cpu.mem_write(base, data)
    cpu.mem_map(ARENA, 0x10000)
    # GAME is available directly in the installed DLL. Check both used functions in full.
    for lo, hi in ((0x2001F090, 0x2001F0B3), (0x2001F0C0, 0x2001F805)):
        need(pe_at(blobs["gamex86.dll"], lo, hi-lo) == bytes(cpu.mem_read(lo, hi-lo)), hex(lo))
    need(bytes(cpu.mem_read(0x552CC0, 23)).split(b"\0")[0] == b"sv_framerate_smoothing", "cvar")
    need(bytes(cpu.mem_read(0x55B17C, 2)) == b"1\0", "cvar default")
    anchors = {}
    for addr, count in ((0x44D130, 7), (0x44D18B, 4), (0x44D205, 5), (0x44D31D, 16),
                        (0x44D33F, 4), (0x44D348, 3), (0x44D379, 5), (0x44D3AF, 7),
                        (0x44D41A, 10), (0x44D44F, 7), (0x44D469, 6), (0x2001F0A0, 8),
                        (0x2001F41F, 22), (0x43081C, 5), (0x430893, 5), (0x430966, 3)):
        anchors[hex(addr)] = bytes(cpu.mem_read(addr, count)).hex(" ")

    def word(address):
        return struct.unpack("<I", cpu.mem_read(address, 4))[0]

    def put(address, value):
        cpu.mem_write(address, struct.pack("<I", value & MASK))

    def native_return(retval=0):
        esp = cpu.reg_read(UC_X86_REG_ESP)
        cpu.reg_write(UC_X86_REG_EAX, retval)
        cpu.reg_write(UC_X86_REG_EIP, word(esp))
        cpu.reg_write(UC_X86_REG_ESP, esp+4)

    stamps, calls, boundaries = {}, [], []

    def hook(_, address, size, __):
        esp = cpu.reg_read(UC_X86_REG_ESP)
        if address in (0x44D205, 0x44D379, 0x2001F42A):
            cpu.reg_write(UC_X86_REG_EAX, stamps[address] & MASK)
            cpu.reg_write(UC_X86_REG_EDX, 0)
            cpu.reg_write(UC_X86_REG_EIP, address+2)
            if address == 0x2001F42A:
                boundaries.append("read TSC")
        elif address == 0x44F270:
            cmd = word(esp+4)
            if cmd == 11:
                calls.append([cmd, word(esp+8), word(esp+12)])
                native_return()
            else:
                need(cmd in (10, 22), cmd)
                cpu.reg_write(UC_X86_REG_EIP, 0x2001CD70)
        elif address in (0x44DA50, 0x40F5E0):
            if address == 0x44DA50:
                calls.append(["publication"])
            native_return()
        elif address == GSC:
            boundaries.append("current scripts")
            native_return()
        elif address in (0x2001F2E6, 0x2001F435):
            boundaries.append("yield" if address == 0x2001F2E6 else "continue")
            cpu.emu_stop()

    cpu.hook_add(UC_HOOK_CODE, hook)

    def run(entry, return_offset=0, stop_at_checkpoint=False):
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        put(STACK+return_offset, STOP)
        cpu.emu_start(entry, STOP, count=4000)
        if not stop_at_checkpoint:
            need(cpu.reg_read(UC_X86_REG_EIP) == STOP, f"Unexpected return for {entry:#x}")

    for address in (0x152E938, 0x14E441C):
        put(address, ARENA+0x100)
    put(ARENA+0x120, 1)
    put(0x14E440C, ARENA+0x200)   # running, unpaused SP
    put(0x13F9E38, 0)
    put(0x200E9AB8, GSC)

    ticks = []
    for residual, elapsed, due in [(0, 49, 0), (49, 1, 1), (0, 50, 1), (35, 125, 3)]:
        put(RESIDUAL, residual)
        put(OPEN, 0)
        put(GAME_TIME, 2000)
        put(FRAME, 40)
        calls.clear()
        cpu.reg_write(UC_X86_REG_EBX, 0)
        put(STACK+0x14, elapsed)
        run(0x44D0F9, 0x10)
        expected = [[11, 1, 0]] * due + ([["publication"]] if due else [])
        opened = max(1, due)
        need(calls == expected and word(RESIDUAL) == (elapsed+residual) % 50, (calls, expected))
        need((word(FRAME), word(GAME_TIME), word(PREVIOUS)) ==
             (40+opened, 2000+50*opened, 1950+50*opened), "GAME opener")
        ticks.append(dict(residual_in_ms=residual, elapsed_ms=elapsed, residual_out_ms=word(RESIDUAL),
                          game_time_ms=word(GAME_TIME), full_calls=due, publications=int(bool(due))))

    grants = []
    # last_end, begin, end, interval contributions, error contributions, initial open flag.
    cases = [
        ("room", 1000, 1180, 1340, [30]*10, [0]*10, 1),
        ("more-history", 1000, 1180, 1340, [70]*10, [0]*10, 1),
        ("positive-error", 1000, 1180, 1230, [30]*10, list(range(1, 11)), 1),
        ("negative-error-clamped", 1000, 1180, 1225, [30]*10, [-5]*10, 1),
        ("overdue", 1000, 1180, 1192, [10]*10, [0]*10, 1),
        ("cancelled-by-error", 1000, 1180, 1192, [20]*10, [3]*10, 1),
        ("exact-zero", 1000, 1180, 1192, [18]*10, [0]*10, 1),
        ("first-slot-after-publication", 1000, 1180, 1340, [30]*10, [0]*10, 0),
        ("low-word-wrap", 0xffffffc0, 0xfffffff0, 0x45, [12]*10, [0]*10, 1),
    ]
    for name, prev, start, end, hist, error, opened in cases:
        calls.clear()
        stamps.update({0x44D205: start, 0x44D379: end})
        for addr, value in [(LAST, prev), (H_INDEX, 28), (E_INDEX, 19), (OPEN, opened)]:
            put(addr, value)
        for i in range(10):
            put(H_RING+4*i, hist[i])
            put(E_RING+4*i, error[i])
        run(0x44D200)
        clamp = max(0, signed(sum(error)))
        grant = signed(prev-start+signed(sum(hist))-clamp)
        deadline = (start+grant) & MASK
        need(calls == ([[11, 0, deadline]] if grant > 0 else []), (name, calls))
        error_new = (abs(signed(deadline-end))//10 if grant > 0
                     else -(abs(min(0, signed(grant+clamp)))//10))
        need(signed(word(E_RING+4*9)) == error_new and word(E_INDEX) == 20, name)
        interval_write = opened == 0 or grant < 0
        interval = signed(end-prev)
        interval_new = (1 if interval >= 0 else -1) * (abs(interval)//10)
        need(word(H_INDEX) == 28+int(interval_write) and word(LAST) == end, name)
        need([signed(word(H_RING+4*i)) for i in range(10)] ==
             [interval_new if interval_write and i == 8 else hist[i] for i in range(10)], name)
        need([signed(word(E_RING+4*i)) for i in range(10)] ==
             [error_new if i == 9 else error[i] for i in range(10)], name)
        grants.append(dict(case=name, previous_end=prev, begin=start, end=end, open_in=opened,
                           sum_interval=sum(hist), sum_error=sum(error), grant=grant,
                           passed_deadline=deadline if calls else None, next_error=error_new,
                           next_interval=interval_new if interval_write else None))

    checkpoints = []
    for full, deadline, current in [(0, 1300, 1299), (0, 1300, 1300), (0, 1300, 1340),
                                   (0, 8, 0xfffffffe), (0, 0xfffffffe, 8), (1, 0, 1340)]:
        boundaries.clear()
        put(CURSOR, 4)
        cpu.reg_write(UC_X86_REG_EBX, full)
        cpu.reg_write(UC_X86_REG_EDI, deadline)
        cpu.reg_write(UC_X86_REG_ESI, ARENA+0x400)
        stamps[0x2001F42A] = current
        run(0x2001F41F, stop_at_checkpoint=True)
        branch = "yield" if not full and signed(current-deadline) >= 0 else "continue"
        expected = ["current scripts"] + ([] if full else ["read TSC"]) + [branch]
        need(boundaries == expected and word(CURSOR) == 4, (boundaries, expected))
        checkpoints.append(dict(full=full, deadline=deadline, tsc_low=current, order=boundaries.copy()))
    return dict(sha256=HASHES, instruction_bytes=anchors, tick_cases=ticks,
                controlled_tsc_cases=grants, checkpoint_cases=checkpoints)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory of the two archived original runtime images")
    parser.add_argument("--install", type=Path, help="Directory of the two stock PE files (default: directory)")
    parser.add_argument("--output", type=Path, help="Write a copy of the verified observations")
    args = parser.parse_args()
    actual = observe(args.directory, args.install or args.directory)
    reference = Path(__file__).with_name("observations.json")
    need(actual == json.loads(reference.read_text(encoding="utf-8")), "Published observations differ")
    if args.output:
        args.output.write_text(json.dumps(actual, indent=2)+"\n", encoding="utf-8")
    print("4 tick cases, 9 adaptive grants and 6 cooperative checkpoints verified on original x86.")


if __name__ == "__main__":
    main()

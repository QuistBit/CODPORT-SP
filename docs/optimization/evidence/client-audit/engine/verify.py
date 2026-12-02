"""Check the retail client clock, command timestamp, limiter and renderer boundaries."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from zipfile import ZipFile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX as AX, UC_X86_REG_EBX as BX, UC_X86_REG_ECX as CX,
    UC_X86_REG_ESI as SI, UC_X86_REG_EDI as DI, UC_X86_REG_EIP as IP,
    UC_X86_REG_ESP as SP, UC_X86_REG_EBP as BP,
)

ENGINE_SHA = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
BASE, ARENA, STOP, BEGIN, END = 0x400000, 0x70000000, 0x70001000, 0x70001010, 0x70001020
ZERO, ONE, CG, UI, STACK = ARENA+0x2000, ARENA+0x2100, ARENA+0x3000, ARENA+0x3010, ARENA+0xF000
CLOCK, CG_TIME, CG_PREV = 0x152E930, 0x142E260, 0x142E264


def check(condition, detail):
    if not condition:
        raise ValueError(str(detail))


def observe(image_path):
    data = image_path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == ENGINE_SHA, "Unexpected retail ENGINE SHA-256")
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(BASE, (len(data)+4095) & ~4095)
    cpu.mem_write(BASE, data)
    cpu.mem_map(ARENA, 0x10000)

    def word(address):
        return struct.unpack("<I", cpu.mem_read(address, 4))[0]

    def put(address, value):
        cpu.mem_write(address, struct.pack("<I", value & 0xFFFFFFFF))

    def string(address):
        return data[address-BASE:].split(b"\0", 1)[0].decode("ascii")

    def ret(value=0):
        sp = cpu.reg_read(SP)
        cpu.reg_write(SP, sp+4)
        cpu.reg_write(AX, value)
        cpu.reg_write(IP, word(sp))

    def run(entry, last):
        cpu.emu_start(entry, last, count=4000)
        check(cpu.reg_read(IP) == last, f"Did not reach {last:#x}")

    # Original GDI import descriptor (the packed PE also has a loader import table).
    oft, _, _, dll, first_thunk = struct.unpack_from("<IIIII", data, 0x560938-BASE)
    check(string(BASE+dll).lower() == "gdi32.dll", "GDI import descriptor")
    ordinal = (0x53302c-BASE-first_thunk)//4
    api = string(BASE+word(BASE+oft+4*ordinal)+2)
    check(api == "SwapBuffers" and word(0x4FFBA5) == 0x53302c, api)
    check(string(0x5564e8) == "com_maxfps" and string(0x55b190) == "0", "cap default")

    marks, sinks = [], []
    old_cmd = game_time = 0
    timer = iter([])

    def hook(_, pc, size, __):
        sp = cpu.reg_read(SP)
        if pc == 0x42F180:   # Clock returned by the ordinary event pump.
            t = next(timer)
            marks.append(t)
            ret(t)
        elif pc == 0x44F270:
            op = word(sp+4)
            if op == 22:   # Isolate normal SV's clock writer.
                ret(game_time)
            elif op == 6 and cpu.reg_read(AX) == UI:  # No fullscreen UI.
                ret()
            elif op == 3 and cpu.reg_read(AX) == CG:
                sinks.append(["CG draw", word(sp+8), word(sp+12), word(sp+28)])
                ret()
            else:
                raise ValueError(f"Unexpected VM call {op}")
        elif pc == 0x40AF50:
            # Use the real command finalizer's timestamp load/store. Omit view,
            # buttons and axes. The surrounding command allocation/copy is real.
            cpu.reg_write(SI, cpu.reg_read(BX))
            cpu.reg_write(IP, 0x40AE90)
        elif pc == 0x40AEA0:
            ret(cpu.reg_read(SI))
        elif pc == 0x40B190:
            number = word(0x142FE18)
            actual = word(0x142F318+(number & 63)*44)
            check(actual == old_cmd, ("cmd", actual, old_cmd))
            sinks.append(["write packet", number, actual])
            ret()
        elif pc == BEGIN:
            sinks.append(["begin field", word(sp+4)])
            ret()
        elif pc == END:
            sinks.append(["end frame"])
            ret()
        elif pc == 0x4099B0:   # Console overlay after CG draw.
            ret()

    cpu.hook_add(UC_HOOK_CODE, hook)
    put(ONE+0x20, 1)
    for a in (0x14E43FC, 0x14E55A4, 0x14BD630, 0x14BD63C, 0x14BD618):
        put(a, ZERO)
    for a, v in ((0x1439260, 2), (0x14E441C, ONE), (0x14BD644, 1), (0x14BD648, UI),
                 (0x14BD620, CG), (0x1426E60, 1), (0x1426DE8, BEGIN), (0x1426DEC, END)):
        put(a, v)
    caps = []
    for rate, expected, ticks in ((0, 1, [100, 101]), (60, 16, [108, 115, 116]),
                                  (85, 11, [101, 110, 111]), (125, 8, [107, 108])):
        put(0x14E55C8, ZERO)
        put(ZERO+0x20, rate)
        put(0x89E028, 100)
        cpu.reg_write(BP, ARENA+0x6000)
        cpu.reg_write(SP, STACK)
        cpu.reg_write(SI, 0)
        timer = iter(ticks)
        marks.clear()
        run(0x43077A, 0x4307C5)
        check(word(ARENA+0x6000-8) == expected and marks == ticks, rate)
        caps.append(dict(rate=rate, threshold_ms=expected, pump_returns_ms=list(marks)))
    put(ZERO+0x20, 0)

    cycles = []
    for old_cmd, game_time, residual, elapsed, stereo, paused in (
        (1938, 2050, 0, 8, 0, 0),
        (1958, 2050, 8, 16, 0, 0),
        (1960, 2050, 0, 17, 1, 0),
        (1938, 2050, 0, 8, 0, 1),
    ):
        # In the pause case lock the already published ENGINE clock, as the
        # active client's send path observes it. Do not run or simulate SV pause.
        if not paused:
            cpu.reg_write(SP, STACK)
            put(0x14F484C, residual)
            put(STACK+0x14, elapsed)
            run(0x44D11A, 0x44D151)
        else:
            put(CLOCK, 1950)
        current = word(CLOCK)
        check(current == (1950 if paused else game_time+residual+elapsed-100), current)
        put(0x14E440C, ONE if paused else ZERO)
        put(0x1439440, stereo)
        put(0x1439384, 8)
        put(0x142FE18, 63)  # Wrap the command ring at slot 64.
        put(CG_TIME, old_cmd)
        put(CG_PREV, old_cmd-10)
        cpu.reg_write(BX, 0)
        cpu.reg_write(SP, STACK)
        sinks.clear()
        run(0x40E0F6, 0x40E148)
        eyes = [1, 2] if stereo else [0]
        expected = [] if paused else [["write packet", 64, old_cmd]]
        for eye in eyes:
            expected.extend([["begin field", eye], ["CG draw", current, eye, 8]])
        expected.append(["end frame"])
        check(sinks == expected and word(CG_TIME) == word(CG_PREV) == current, (expected, sinks))
        cycles.append(dict(game_time_ms=game_time, residual_in_ms=residual, elapsed_ms=elapsed,
                           old_cg_ms=old_cmd, server_clock_ms=current, stereo=bool(stereo),
                           paused_client_send=bool(paused), events=sinks.copy()))
    return dict(engine_sha256=ENGINE_SHA, swap_import=api, cap=caps, active_client=cycles)


def configs(main):
    cg = (main.parent / "cgamex86.dll").read_bytes()
    digest = hashlib.sha256(cg).hexdigest()
    check(digest == "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b", "CGAME")
    pe, = struct.unpack_from("<I", cg, 0x3c)
    optional, = struct.unpack_from("<H", cg, pe+20)
    first = pe+24+optional
    check(cg[first:first+5] == b".text", "first CGAME section")
    base, = struct.unpack_from("<I", cg, pe+52)
    rva, _, raw = struct.unpack_from("<III", cg, first+12)
    def code(va, n):
        offset = va-base-rva+raw
        return cg[offset:offset+n]

    for va, target in ((0x30018D09, 0x30026B10), (0x30026B9F, 0x30022460)):
        data = code(va, 5)
        check(data[0] == 0xE8 and va+5+struct.unpack("<i", data[1:])[0] == target, hex(va))
    predicate = code(0x30026BA4, 25)
    check(predicate == bytes.fromhex("8b 15 a8 b8 10 30 3b 15 ac b8 10 30 74 0e "
                                     "68 fc 00 00 00 ff 15 e8 57 06 30"), "CGAME draw admission")
    results = {"cgame_sha256": digest, "trap_predicate_and_call": predicate.hex(" ")}
    for pak in ("pak0.pk3", "pak8.pk3"):
        with ZipFile(main / pak) as z:
            data = z.read("configure.cfg")
        settings = {}
        for line in data.decode("latin1").splitlines():
            fields = line.strip().split()
            if len(fields) >= 3 and fields[0].lower() == "set" and fields[1].lower() in (
                    "com_maxfps", "r_swapinterval", "sv_framerate_smoothing"):
                settings[fields[1].lower()] = fields[2].strip('"')
        check(settings == {"com_maxfps": "0", "r_swapinterval": "0",
                           "sv_framerate_smoothing": "1"}, settings)
        results[pak] = dict(configure_cfg_sha256=hashlib.sha256(data).hexdigest(), settings=settings)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_image", type=Path)
    parser.add_argument("--main", type=Path, help="Optionally verify the two retail SP configure.cfg files")
    args = parser.parse_args()
    expected = json.loads(Path(__file__).with_name("observations.json").read_text(encoding="utf-8"))
    check(observe(args.engine_image) == expected["runtime"], "Unexpected runtime observations")
    if args.main:
        check(configs(args.main) == expected["defaults"], "Unexpected installation defaults")
    print("Verified four limiter cases and four active-client command/clock/draw traces"
          + (" and both shipped SP configs." if args.main else "."))


if __name__ == "__main__":
    main()

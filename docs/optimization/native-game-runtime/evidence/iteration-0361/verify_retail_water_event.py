"""Compare the original GAME water receipt with its CGAME snapshot consumer."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
                               UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP)

IMAGE = 0x30000000
CGAME_SHA256 = "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"
FIXTURE = 0x40000000
CENT = FIXTURE + 0x1000
STACK = FIXTURE + 0x8000
STOP = FIXTURE + 0x9000
FX = FIXTURE + 0xa000
ENTRY = 0x300178A0
MAIN_EVENTS = 0x300177A0
EVALUATE_POSITION = 0x30016450
DECODE_DIR = 0x3002D650
IMPACT = 0x3002D2B0
POSITIONAL_ALIAS = 0x30019DB0
REACTION = 0x3002D200
SMALL_SOUND = 0x00121001
SMALL_NORMAL = 0x00121002
SMALL_REFLECT = 0x00121003
LARGE_SOUND = 0x00122001


def run(cgame, water_receipt):
    binary = cgame.read_bytes()
    assert hashlib.sha256(binary).hexdigest() == CGAME_SHA256
    medium = json.loads(water_receipt.read_text(encoding="utf-8"))
    case = medium["cases"]["water_surface_entry"]
    source_event = next(row for row in case["calls"] if row[0] == "water_event")
    event, origin = source_event[1:]
    material, normal, direction, low, high = case["event_bytes_2_4_5_8_9"]
    owner = low | (high << 8)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    pe, = struct.unpack_from("<I", binary, 0x3c)
    sections, = struct.unpack_from("<H", binary, pe + 6)
    optional_size, = struct.unpack_from("<H", binary, pe + 20)
    optional = pe + 24
    image_size, = struct.unpack_from("<I", binary, optional + 56)
    cpu.mem_map(IMAGE, image_size)
    section = optional + optional_size
    for index in range(sections):
        va, size, offset = struct.unpack_from("<III", binary, section + index * 40 + 12)
        if size:
            cpu.mem_write(IMAGE + va, binary[offset:offset + size])
    cpu.mem_map(FIXTURE, 0x10000)

    def put(address, value):
        cpu.mem_write(address, struct.pack("<I", value))

    def get(address):
        return struct.unpack("<I", cpu.mem_read(address, 4))[0]

    def vector(address):
        return list(struct.unpack("<3f", cpu.mem_read(address, 12)))

    def return_from(stack, result=0):
        cpu.reg_write(UC_X86_REG_EAX, result)
        cpu.reg_write(UC_X86_REG_ESP, stack + 4)
        cpu.reg_write(UC_X86_REG_EIP, get(stack))

    event_names = get(0x30068238)
    name = bytes(cpu.mem_read(get(event_names + 4 * event), 32)).split(b"\0", 1)[0].decode("ascii")
    assert name == "EV_BULLET_HIT_SMALL"
    assert get(0x300174CC + 4 * (event - 139)) == 0x300174C2

    # Authored opaque handles identify the material/category resource lookups.
    for address, handle in ((0x30101ACC, SMALL_SOUND), (0x30101D60, SMALL_NORMAL),
                            (0x30101DBC, SMALL_REFLECT), (0x30101B28, LARGE_SOUND)):
        put(address + material * 4, handle)
    put(0x300657E8, FX)
    calls = []

    def observe(uc, ip, _size, _context):
        stack = uc.reg_read(UC_X86_REG_ESP)
        eax = uc.reg_read(UC_X86_REG_EAX)
        ecx = uc.reg_read(UC_X86_REG_ECX)
        ebx = uc.reg_read(UC_X86_REG_EBX)
        if ip == EVALUATE_POSITION:
            assert get(stack + 4) == CENT
            uc.mem_write(CENT + 0x150, struct.pack("<3f", *origin))
            calls.append(["position_sample", origin])
            return_from(stack)
        elif ip == DECODE_DIR:
            calls.append(["decode", eax])
        elif ip == IMPACT:
            calls.append(["impact", eax, ebx, get(stack + 4), vector(ecx)])
        elif ip == POSITIONAL_ALIAS:
            calls.append(["alias", eax, get(stack + 4), vector(get(stack + 8))])
            return_from(stack)
        elif ip == FX:
            calls.append(["fx", get(stack + 4), get(stack + 8),
                          vector(get(stack + 12)), vector(get(stack + 16))])
            return_from(stack)
        elif ip == REACTION:
            calls.append(["secondary_reaction", eax, get(stack + 4)])
            return_from(stack)

    cpu.hook_add(UC_HOOK_CODE, observe)

    def prepare_state(state_offset, event_number):
        cpu.mem_write(CENT, bytes(0x178))
        state = bytearray(10)
        state[0], state[2], state[4], state[5] = 17 + event_number, material, normal, direction
        struct.pack_into("<H", state, 8, owner)
        cpu.mem_write(CENT + state_offset, bytes(state))

    def consume(entry):
        calls.clear()
        put(STACK, STOP)
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        cpu.reg_write(UC_X86_REG_ESI, CENT)
        cpu.emu_start(entry, STOP, count=2000)
        assert cpu.reg_read(UC_X86_REG_EIP) == STOP
        return calls.copy()

    prepare_state(0x9c, event)
    received = consume(ENTRY)
    assert [row[0] for row in received] == [
        "position_sample", "decode", "decode", "impact", "alias", "fx", "fx", "secondary_reaction"]
    assert received[1:4] == [["decode", normal], ["decode", direction], ["impact", event, material, owner, origin]]
    assert received[4] == ["alias", SMALL_SOUND, 2046, origin]
    assert [row[:4] for row in received[5:7]] == [
        ["fx", 236, SMALL_NORMAL, origin], ["fx", 236, SMALL_REFLECT, origin]]
    assert received[5][4] != received[6][4]
    assert received[-1] == ["secondary_reaction", owner, material]

    duplicate = consume(ENTRY)
    assert not duplicate
    prepare_state(0, event)
    general = consume(MAIN_EVENTS)
    assert general == [["position_sample", origin]]
    prepare_state(0x9c, 175)
    large = consume(ENTRY)
    assert large[3:5] == [["impact", 175, material, owner, origin], ["alias", LARGE_SOUND, 2046, origin]]
    assert all(row[0] != "fx" for row in large)

    return {
        "original_game_sha256": medium["original_game_sha256"],
        "original_cgame_sha256": CGAME_SHA256,
        "controlled_input": "GAME event bytes from the E0362 water-entry case; interpolated origin and resource handles supplied by fixture",
        "event_name": name,
        "e_type": 17 + event,
        "snapshot_dispatch": hex(ENTRY),
        "snapshot_impact_consumer": hex(IMPACT),
        "game_event_allocator": "0x20046530",
        "cases": {"next_state_water_small": received, "already_consumed": duplicate,
                  "current_state_general": general, "next_state_water_large_control": large},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cgame", type=Path)
    parser.add_argument("water_receipt", type=Path)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))

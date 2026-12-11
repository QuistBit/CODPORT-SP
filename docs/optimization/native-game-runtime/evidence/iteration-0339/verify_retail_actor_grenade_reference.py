"""Exercise the retail Actor reference writer and held-entity transitions."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDI,
    UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP,
)

GAME_SHA256 = "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"
ACQUIRE, PICKUP, RELEASE = 0x2005DC20, 0x2005DDB0, 0x2005DE30
RESET_ASSOCIATIONS, REMOVE_ACTOR_REFERENCE = 0x2005DD70, 0x2004DA70
AI_EVENT_DISPATCH, AI_EVENT_BROADCAST = 0x20059C60, 0x20059790
MISSILE_EVENT_PREFIX, MISSILE_EVENT_END = 0x20024940, 0x2002499C
ENTITIES = 0x2012FA80
STACK, SHIM, ACTORS, SENTIENT = 0x70000000, 0x70010000, 0x70020000, 0x70050000
ACTOR_SIZE = 0x122C
SHOT, OTHER, WEAPONS, MODEL = 0x70060000, 0x70061000, 0x70062000, 0x70063000
STOP, TRAP, ARG_ENTITY, NOTIFY = SHIM + 0x100, SHIM, SHIM + 0x10, SHIM + 0x20
DRAW, ESTIMATE, CHECK_POSITION = 0x20074D05, 0x2005D3C0, 0x2005D4C0
DETACH_MODEL, ATTACH_MODEL, TAG_ORIGIN, OWNER_TEAM = 0x20044A90, 0x20044A40, 0x20045B40, 0x20011960
TAG_WEAPON_RIGHT = 0x20095014
POSITION = (96.25, 32.5, 64.75)
SLOT = 19
TICK = 550


class Fixture:
    def __init__(self, data, *, draw=100, check=0, friend=False):
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        pe = struct.unpack_from("<I", data, 60)[0]
        base = struct.unpack_from("<I", data, pe + 52)[0]
        image_size = struct.unpack_from("<I", data, pe + 80)[0]
        assert base == 0x20000000 and not image_size % 4096
        self.cpu.mem_map(base, image_size)
        count = struct.unpack_from("<H", data, pe + 6)[0]
        headers = struct.unpack_from("<H", data, pe + 20)[0]
        for index in range(count):
            _, _, rva, size, offset = struct.unpack_from(
                "<8sIIII", data, pe + 24 + headers + index * 40
            )
            if size:
                self.cpu.mem_write(base + rva, data[offset:offset + size])
        self.cpu.mem_map(STACK, 0x70000)
        self.cpu.hook_add(UC_HOOK_CODE, self.observe)
        self.draw = draw
        self.check = check
        self.calls = []
        self.checked_actor_indices = []
        self.missile_broadcasts = []
        self.observe_missile_prefix = False
        self.entity = ENTITIES + SLOT * 0x2C8
        self.put(self.entity + 6, SLOT)
        self.put(self.entity + 0x108, ACTORS)
        self.put(0x202DB23C, ACTORS)
        self.put(0x202DB258, TICK)
        for index in range(32):
            actor = ACTORS + index * ACTOR_SIZE
            self.put(actor, self.entity + index * 0x2C8)
            sentient = SENTIENT + index * 0x100
            self.put(actor + 4, sentient)
            self.put(sentient, self.get(actor))
            self.put(sentient + 4, 2)
            self.put(actor + 0x11AC, 0xFFFFFFFF)
        self.put(ACTORS + 0x11AC, 0)
        self.put(0x200A4834, TRAP)
        self.put(0x200E998C, ARG_ENTITY)
        self.put(0x200E9A98, NOTIFY)
        self.put(0x202E05D2, 0x190)
        self.put(0x20125650, WEAPONS)
        self.cpu.mem_write(SHOT + 3, b"\x03")
        self.cpu.mem_write(SHOT + 6, struct.pack("<H", 99))
        self.put(WEAPONS + 12, MODEL)
        self.put(MODEL + 0x188, MODEL + 0x800)
        self.cpu.mem_write(ACTORS + 0x1160, struct.pack("<f", 0.5))
        self.vector(self.entity + 0xE0, (5, 6, 7))
        if friend:
            self.put(SHOT + 0x144, OTHER)
            self.put(OTHER + 0x10C, SENTIENT + 0x2800)
            self.put(SENTIENT + 0x2804, 2)

    def put(self, address, value):
        self.cpu.mem_write(address, struct.pack("<I", value))

    def get(self, address):
        return struct.unpack("<I", self.cpu.mem_read(address, 4))[0]

    def vector(self, address, value=None):
        if value is not None:
            self.cpu.mem_write(address, struct.pack("<3f", *value))
        return struct.unpack("<3f", self.cpu.mem_read(address, 12))

    def stop_after_call(self, pop_bytes=0, result=None):
        stack = self.cpu.reg_read(UC_X86_REG_ESP)
        self.cpu.reg_write(UC_X86_REG_EIP, self.get(stack))
        self.cpu.reg_write(UC_X86_REG_ESP, stack + 4 + pop_bytes)
        if result is not None:
            self.cpu.reg_write(UC_X86_REG_EAX, result)

    def observe(self, _cpu, ip, _size, _context):
        stack = self.cpu.reg_read(UC_X86_REG_ESP)
        if ip == AI_EVENT_BROADCAST and self.observe_missile_prefix:
            assert self.cpu.reg_read(UC_X86_REG_EAX)==0xFFFFFFFF
            assert self.get(stack+4)==SHOT and self.get(stack+12)==SHOT+0xE0 and self.get(stack+16)==0
            self.missile_broadcasts.append(self.get(stack+8))
            self.stop_after_call(pop_bytes=16)
        elif ip == DRAW:
            self.calls.append("draw")
            self.stop_after_call(result=self.draw)
        elif ip == ESTIMATE:
            assert self.cpu.reg_read(UC_X86_REG_ESI) == SHOT
            self.calls.append("estimate")
            self.stop_after_call()
        elif ip == CHECK_POSITION:
            actor = self.cpu.reg_read(UC_X86_REG_ESI)
            assert ACTORS<=actor<ACTORS+32*ACTOR_SIZE and (actor-ACTORS)%ACTOR_SIZE==0
            assert self.vector(self.cpu.reg_read(UC_X86_REG_EDX)) == self.vector(self.get(actor)+0xE0)
            assert self.get(actor + 0x1164) == SHOT
            self.checked_actor_indices.append((actor-ACTORS)//ACTOR_SIZE)
            self.calls.append("check_position")
            self.stop_after_call(result=self.check)
        elif ip == OWNER_TEAM:
            assert self.get(stack + 4) == 2
            self.calls.append("owner_team")
            self.stop_after_call(result=2)
        elif ip == ARG_ENTITY:
            assert self.get(stack + 4) == 99 and self.get(stack + 8) == 0
            assert self.get(ACTORS + 0x1164) == SHOT
            self.calls.append("push_entity")
            self.stop_after_call()
        elif ip == NOTIFY:
            assert [self.get(stack + i) for i in (4, 8, 12, 16)] == [SLOT, 0, 0x190, 1]
            self.calls.append("notify")
            self.stop_after_call()
        elif ip in (DETACH_MODEL, ATTACH_MODEL):
            if ip == DETACH_MODEL:
                assert self.cpu.reg_read(UC_X86_REG_EDI) == self.entity
                assert self.cpu.reg_read(UC_X86_REG_EAX) == TAG_WEAPON_RIGHT
                assert self.get(stack + 4) == MODEL + 0x800
                self.calls.append("detach_model")
            else:
                assert self.cpu.reg_read(UC_X86_REG_EBX) == self.entity
                assert [self.get(stack + i) for i in (4, 8)] == [MODEL + 0x800, TAG_WEAPON_RIGHT]
                self.calls.append("attach_model")
            self.stop_after_call(result=1)
        elif ip == TRAP:
            assert [self.get(stack + i) for i in (4, 8, 12)] == [0x83, SLOT, TAG_WEAPON_RIGHT]
            self.calls.append("tag_index")
            self.stop_after_call(result=7)
        elif ip == TAG_ORIGIN:
            assert [self.get(stack + i) for i in (4, 8)] == [self.entity, 7]
            self.vector(self.get(stack + 12) + 0x30, POSITION)
            self.calls.append("tag_matrix")
            self.stop_after_call()

    def call(self, entry, event=None, radius_squared=None):
        stack = STACK + 0xF000
        self.put(stack, STOP)
        self.cpu.reg_write(UC_X86_REG_ESP, stack)
        self.cpu.reg_write(UC_X86_REG_EAX, SHOT if entry == ACQUIRE else ACTORS)
        self.cpu.reg_write(UC_X86_REG_EBX, SHOT)
        self.cpu.reg_write(UC_X86_REG_ESI, SHOT if entry == REMOVE_ACTOR_REFERENCE else ACTORS)
        self.cpu.reg_write(UC_X86_REG_EDI, ACTORS)
        arguments = 0
        if entry == AI_EVENT_DISPATCH:
            self.cpu.reg_write(UC_X86_REG_EAX,event)
            self.cpu.reg_write(UC_X86_REG_ECX,SHOT)
            self.cpu.reg_write(UC_X86_REG_EDX,ACTORS)
            for displacement in (4,8,12):
                self.put(stack+displacement,0)
            arguments = 12
        if entry == AI_EVENT_BROADCAST:
            self.cpu.reg_write(UC_X86_REG_EAX,1<<2)
            center=OTHER+0x800
            self.vector(center,(5,6,7))
            for offset,value in ((4,SHOT),(8,event),(12,center)):
                self.put(stack+offset,value)
            self.cpu.mem_write(stack+16,struct.pack("<f",radius_squared))
            arguments = 16
        self.cpu.emu_start(entry, STOP, count=2000)
        assert self.cpu.reg_read(UC_X86_REG_EIP) == STOP
        assert self.cpu.reg_read(UC_X86_REG_ESP) == stack + 4 + arguments

    def missile_prefix(self, missile_class, previous_tick):
        self.observe_missile_prefix = True
        self.put(SHOT+0x1F0,missile_class)
        self.put(SHOT+0x178,previous_tick)
        stack=STACK+0xF000
        self.put(stack,STOP)
        self.put(stack+4,SHOT)
        self.cpu.reg_write(UC_X86_REG_ESP,stack)
        self.cpu.emu_start(MISSILE_EVENT_PREFIX,MISSILE_EVENT_END,count=200)
        assert self.cpu.reg_read(UC_X86_REG_EIP)==MISSILE_EVENT_END
        return dict(events=self.missile_broadcasts[:],last_broadcast_ms=self.get(SHOT+0x178))

    def owns_shot(self, index=0):
        return self.get(ACTORS + index * ACTOR_SIZE + 0x1164) == SHOT


def verify(data):
    cases = {}
    for name, missile_class, previous, events, last in (
        ("missile_499ms_no_broadcast",3,51,[],51),
        ("missile_500ms_broadcast",3,50,[8],TICK),
        ("missile_class_other_branch",2,51,[9],51),
    ):
        result=Fixture(data).missile_prefix(missile_class,previous)
        assert result==dict(events=events,last_broadcast_ms=last),(name,result)
        cases[name]=result

    for name, draw, check, friend, occupied, expected, calls in (
        ("observed_reference_committed", 100, 0, False, False, SHOT, ["draw","estimate","check_position"]),
        ("rejected_later_path_clears_reference", 100, 1, False, False, 0, ["draw","estimate","check_position"]),
        ("excluded_before_publication", 32767, 0, False, False, 0, ["draw"]),
        ("existing_reference_avoids_draw", 100, 0, False, True, OTHER, []),
        ("same_team_notification_before_path_check", 100, 1, True, False, 0,
         ["draw","owner_team","push_entity","notify","estimate","check_position"]),
    ):
        f = Fixture(data, draw=draw, check=check, friend=friend)
        if occupied:
            f.put(ACTORS + 0x1164, OTHER)
        f.call(ACQUIRE)
        candidate = f.get(ACTORS + 0x1164)
        assert candidate == expected and f.calls == calls, (name, candidate, f.calls)
        cases[name] = dict(calls=calls, reference={SHOT:"observed",OTHER:"previous",0:"null"}[candidate])

    for event in (8,9,11):
        f = Fixture(data)
        f.call(AI_EVENT_DISPATCH,event)
        assert f.owns_shot() == (event in (8,9))
        expected = ["draw","estimate","check_position"] if event in (8,9) else []
        assert f.calls == expected
        cases[f"direct_ai_event_{event}"] = dict(calls=expected,reference_committed=f.owns_shot())

    f = Fixture(data)
    for index, position, team in (
        (1,(8,10,7),2), (2,(16,8,7),2), (3,(6,6,7),1), (4,(6,6,7),2),
    ):
        actor = ACTORS+index*ACTOR_SIZE
        f.put(actor+0x11AC,0)
        f.put(f.get(actor+4)+4,team)
        f.cpu.mem_write(actor+0x1160,struct.pack("<f",0.5))
        f.vector(f.get(actor)+0xE0,position)
    f.call(AI_EVENT_BROADCAST,8,radius_squared=25)
    assert f.calls == ["draw","estimate","check_position"]*3,(f.calls,f.checked_actor_indices)
    assert f.checked_actor_indices == [0,1,4]
    assert [f.owns_shot(i) for i in range(5)] == [True,True,False,False,True]
    cases["broadcast_slot_order_and_filters"] = dict(confirmed_indices=[0,1,4],exact_boundary_included=True,
        outside_range_excluded=True,other_team_excluded=True,draws=3,shared_projectile_observation=True)

    f = Fixture(data)
    f.put(ACTORS + 0x1164, SHOT)
    f.put(SHOT + 0x14, 5)
    f.put(SHOT + 0xA0, 8)
    f.put(SHOT + 0x204, OTHER)
    f.put(SHOT + 0x1A4, 780)
    f.call(PICKUP)
    assert f.calls == ["detach_model","attach_model"]
    assert f.owns_shot() and f.get(ACTORS + 0x120) == 3
    assert (f.get(SHOT + 0x14),f.get(SHOT + 0xA0),f.get(SHOT + 0x144),f.get(SHOT + 0x204)) == (0,9,f.entity,OTHER)
    cases["pick_up_existing"] = dict(calls=f.calls[:], trajectory=0, presentation=9, gameplay_fuse_tick=f.get(SHOT + 0x1A4))
    f.calls.clear()
    f.call(RELEASE)
    assert f.calls == ["detach_model","tag_index","tag_matrix"]
    assert f.owns_shot() and f.get(SHOT + 0x144) == f.entity and f.get(SHOT + 0x204) == 0
    assert (f.get(SHOT + 0x14),f.get(SHOT + 0xA0),f.get(SHOT + 0x18)) == (5,8,TICK)
    assert f.vector(SHOT + 0xE0) == f.vector(SHOT + 0x20) == POSITION
    assert f.vector(SHOT + 0x2C) == (0,0,0)
    assert f.get(SHOT + 0x1A4) == 780
    cases["release_preserves_projectile_identity"] = dict(calls=f.calls[:], trajectory=5, presentation=8,
        reference_retained=True, secondary_association_cleared=True, timestamp=TICK, gameplay_fuse_tick=780)

    f = Fixture(data)
    for index in range(4):
        f.put(ACTORS + index * ACTOR_SIZE + 0x11AC, 0 if index != 3 else 0xFFFFFFFF)
        f.put(ACTORS + index * ACTOR_SIZE + 0x1164, OTHER if index == 2 else SHOT)
    f.put(SHOT + 0x204, f.entity)
    f.call(RESET_ASSOCIATIONS)
    refs = [f.get(ACTORS + index * ACTOR_SIZE + 0x1164) for index in range(4)]
    assert refs == [0,0,OTHER,SHOT] and f.get(SHOT + 0x204) == 0 and not f.calls
    cases["reset_projectile_associations"] = dict(exact_active_references_cleared=2,
        unrelated_reference_retained=True, inactive_slot_outside_scan=True, secondary_association_cleared=True)

    for name, ref in (("entity_invalidation_matching",SHOT),("entity_invalidation_unrelated",OTHER)):
        f = Fixture(data)
        f.put(ACTORS + 0x1164, ref)
        f.call(REMOVE_ACTOR_REFERENCE)
        current=f.get(ACTORS + 0x1164)
        assert current == (0 if ref == SHOT else OTHER) and not f.calls
        cases[name] = dict(reference="null" if current == 0 else "previous")
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    data = opt.game.read_bytes()
    assert hashlib.sha256(data).hexdigest() == GAME_SHA256
    cases = verify(data)
    result = dict(game_sha256=GAME_SHA256, cases=cases, scope=(
        "Retail GAME instructions for AI broadcast and dispatch, the reference writer, held states and reference invalidation. "
        "The missile prefix supplies a recorded broadcast intent. Random, position estimation, the late path check, script events and DObj services are controlled."
    ))
    opt.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {len(cases)} retail actor reference and held-state cases")


if __name__ == "__main__":
    main()

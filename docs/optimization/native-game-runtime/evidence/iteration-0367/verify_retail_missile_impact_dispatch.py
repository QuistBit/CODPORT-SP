"""Exercise the retail missile-impact dispatch before explosion publication."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                               UC_X86_REG_ESP, UC_X86_REG_FPCW, UC_X86_REG_ESI)

IMPACT, BOUNCE, SEGMENT_AI, ADD_EVENT, DIRECT_DAMAGE = 0x20024020, 0x20023d90, 0x20059890, 0x20046610, 0x20018800
BOUNCE_EXIT, EXPLODE = 0x2002447f, 0x200241fc
OWNER, TARGET, NONE = 43, 23, 2047
ORIGIN, CONTACT = (10.0, 20.0, 30.0), (12.0, 25.0, 30.0)


def verify(game, evidence):
    data = game.read_bytes()
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", evidence)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    assert hashlib.sha256(data).hexdigest() == ref.GAME_SHA256
    target = ref.ENTITIES + TARGET * 0x2c8
    trace = ref.OTHER
    class_id, special_class_id = 101, 102

    class Fixture(ref.Fixture):
        def __init__(self, *, cause=3, owner=OWNER, takedamage=False, flags=0x03000000,
                     bounce_result=1, startsolid=False, special=False, impact=False, damage=250):
            super().__init__(data)
            self.log = []
            self.exit = None
            self.bounce_result = bounce_result
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027f)
            self.cpu.mem_write(trace, bytes(48))
            self.vector(trace+4, CONTACT)
            self.put(trace+0x1c, 7<<20)
            self.cpu.mem_write(trace+0x28, struct.pack("<H", TARGET))
            self.cpu.mem_write(trace+0x2f, bytes([startsolid]))
            self.cpu.mem_write(target+0x129, bytes([takedamage]))
            self.put(ref.SHOT+0x10, flags)
            self.put(ref.SHOT+0x14, 2)
            self.put(ref.SHOT+0x18, 450)
            self.vector(ref.SHOT+0x20, ORIGIN)
            self.vector(ref.SHOT+0x2c, (100, 0, 0))
            self.vector(ref.SHOT+0xe0, CONTACT)
            self.put(ref.SHOT+0xf8, owner)
            self.put(ref.SHOT+0x12e, special_class_id if special else class_id)
            self.put(0x202e05c2, special_class_id)
            self.put(ref.SHOT+0x1e0, damage)
            self.put(ref.SHOT+0x1f0, cause)
            self.put(ref.MODEL+0x32c, int(impact))
            self.owner = 0 if owner == NONE else ref.ENTITIES + owner * 0x2c8
            if self.owner:
                self.vector(self.owner+0x20, ORIGIN)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == SEGMENT_AI:
                owner, event, start, end, extra = [self.get(stack + 4*i) for i in range(1, 6)]
                assert owner == self.owner and self.vector(start) == ORIGIN and self.vector(end) == CONTACT
                assert cpu.reg_read(UC_X86_REG_EAX) == 0 and not extra
                self.log.append(["ai_segment", event])
                self.stop_after_call(pop_bytes=20)
            elif ip == BOUNCE:
                assert cpu.reg_read(UC_X86_REG_EAX) == ref.SHOT and cpu.reg_read(UC_X86_REG_EDI) == trace
                self.log.append(["bounce"])
                self.stop_after_call(result=self.bounce_result)
            elif ip == ADD_EVENT:
                assert cpu.reg_read(UC_X86_REG_EAX) == ref.SHOT
                self.log.append(["surface_event", self.get(stack+4), self.get(stack+8)])
                self.stop_after_call()
            elif ip == DIRECT_DAMAGE:
                row = [self.get(stack + 4*i) for i in range(1, 10)]
                assert row[:3] == [target, ref.SHOT, self.owner]
                assert self.vector(row[3]) == (100, 0, 0) and row[4] == ref.SHOT+0xe0
                assert not any(row[i] for i in (6, 8))
                self.log.append(["direct_damage", row[5], row[7]])
                self.stop_after_call()
            elif ip in (BOUNCE_EXIT, EXPLODE):
                self.exit = "bounce_exit" if ip == BOUNCE_EXIT else "explosion_entry"
                cpu.emu_stop()
            else:
                return super().observe(cpu, ip, size, context)

        def run(self):
            stack = ref.STACK + 0xf000
            self.put(stack, ref.STOP)
            self.put(stack+4, ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EBX, trace)
            self.cpu.emu_start(IMPACT, ref.STOP, count=10000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) in (BOUNCE_EXIT, EXPLODE, ref.STOP)
            return {"calls": self.log, "exit": self.exit or "return"}

    cases = {
        "grenade_brush": ({}, [["bounce"], ["surface_event", 178, 7]], "bounce_exit"),
        "grenade_brush_startsolid": ({"startsolid": True}, [["bounce"]], "bounce_exit"),
        "grenade_brush_quiet": ({"bounce_result": 0}, [["bounce"]], "bounce_exit"),
        "grenade_special_class": ({"special": True}, [["bounce"], ["surface_event", 195, 0]], "bounce_exit"),
        "other_projectile_with_owner": ({"cause": 4}, [["ai_segment", 17], ["bounce"], ["surface_event", 178, 7]], "bounce_exit"),
        "other_projectile_no_owner": ({"cause": 4, "owner": NONE}, [["bounce"], ["surface_event", 178, 7]], "bounce_exit"),
        "damageable_nonimpact": ({"takedamage": True}, [["direct_damage", 250, 3], ["bounce"]], "return"),
        "damageable_zero_direct": ({"takedamage": True, "damage": 0}, [["bounce"]], "return"),
        "damageable_force_impact": ({"takedamage": True, "impact": True}, [["direct_damage", 250, 3]], "explosion_entry"),
        "nondamageable_no_bounce": ({"flags": 0}, [], "explosion_entry"),
    }
    output = {}
    for name, (args, calls, edge) in cases.items():
        result = Fixture(**args).run()
        assert result == {"calls": calls, "exit": edge}, (name, result)
        output[name] = result
    class ExpireFixture(Fixture):
        def __init__(self, *, kind=0, wet=False, special=False, splash=120, floor_fraction=0.5):
            super().__init__(special=special)
            self.wet = wet
            self.floor_fraction = floor_fraction
            self.cpu.mem_write(ref.SHOT, b"\x03")
            self.put(ref.SHOT+0x144, self.owner)
            self.put(ref.SHOT+0x1e4, splash)
            self.put(ref.SHOT+0x1e8, 24)
            self.put(ref.SHOT+0x1ec, 256)
            self.put(ref.SHOT+0x1f4, 4)
            self.put(ref.MODEL+0x320, kind)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == 0x2005dd70:
                assert cpu.reg_read(UC_X86_REG_EBX) == ref.SHOT
                assert self.get(ref.SHOT+0x14) == 0 and self.vector(ref.SHOT+0x20) == self.vector(ref.SHOT+0xe0)
                assert cpu.mem_read(ref.SHOT, 1) == b"\x03"
                self.log.append(["reset_actor_refs", self.vector(ref.SHOT+0xe0)])
                self.stop_after_call()
            elif ip == ref.TRAP:
                cmd = self.get(stack+4)
                assert cpu.mem_read(ref.SHOT, 1) == b"\x00"
                assert self.get(ref.SHOT+0x10) & 0x100 and self.get(ref.SHOT+0x134) & 0x400
                if cmd == 0x32:
                    out, start, mins, maxs, end, skip, mask = [self.get(stack + 4*i) for i in range(2, 9)]
                    assert self.vector(mins) == self.vector(maxs) == (0, 0, 0)
                    assert start == ref.SHOT+0xe0 and skip == 99 and mask == 0x11
                    self.log.append(["floor", self.vector(start), self.vector(end)])
                    cpu.mem_write(out, bytes(48))
                    cpu.mem_write(out, struct.pack("<f", self.floor_fraction))
                    self.vector(out+0x10, (0, 0, 1))
                    self.put(out+0x1c, 7<<20)
                    self.stop_after_call()
                elif cmd == 0x3c:
                    assert [self.get(stack + 4*i) for i in range(2, 5)] == [ref.SHOT+0xe0, 0xffffffff, 0x20]
                    self.log.append(["water", self.wet])
                    self.stop_after_call(result=0x20 if self.wet else 0)
                elif cmd == 0x42:
                    assert self.get(stack+8) == ref.SHOT and self.get(ref.SHOT+0xfc)&1
                    self.log.append(["link"])
                    self.stop_after_call()
                else:
                    raise AssertionError(cmd)
            elif ip == 0x20018f80:
                owner, inner, outer, radius, ignore, cause = [self.get(stack+4*i) for i in range(1, 7)]
                size = struct.unpack("<3f", struct.pack("<3I", inner, outer, radius))
                assert owner == self.owner and ignore == ref.SHOT and cause == 4
                self.log.append(["radius", self.vector(cpu.reg_read(UC_X86_REG_ESI)), *size])
                self.stop_after_call(result=0)
            else:
                return super().observe(cpu, ip, size, context)

        def run(self):
            stack = ref.STACK + 0xf000
            self.put(stack, ref.STOP)
            self.put(stack+4, ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.emu_start(0x20024590, ref.STOP, count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP and self.cpu.reg_read(UC_X86_REG_ESP) == stack+4
            return {"calls": self.log, "material": self.cpu.mem_read(ref.SHOT+2, 1)[0],
                    "direction": self.cpu.mem_read(ref.SHOT+5, 1)[0]}

    expiry = {
        "type0_dry": {}, "type1_wet": {"kind": 1, "wet": True},
        "type2_floor": {"kind": 2}, "type2_no_floor": {"kind": 2, "floor_fraction": 1.0},
        "type3_without_splash": {"kind": 3, "splash": 0}, "special": {"special": True},
    }
    expiry = {name: ExpireFixture(**args).run() for name, args in expiry.items()}
    class ImpactFinish(Fixture):
        adjusted = (12.0, 25.0, 30.75)

        def __init__(self, *, kind=0, damage=250, splash=120, hit_marker=0, takedamage=False):
            super().__init__(flags=0, impact=True, damage=damage, takedamage=takedamage)
            self.cpu.mem_write(ref.SHOT, b"\x03")
            self.cpu.mem_write(trace, struct.pack("<f", .5))
            self.vector(trace+0x10, (0, 0, 1))
            self.cpu.mem_write(trace+0x2a, struct.pack("<H", hit_marker))
            self.put(ref.SHOT+0x144, self.owner)
            self.put(ref.SHOT+0x1e4, splash)
            self.put(ref.SHOT+0x1e8, 24)
            self.put(ref.SHOT+0x1ec, 256)
            self.put(ref.SHOT+0x1f4, 4)
            self.put(ref.MODEL+0x320, kind)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == 0x20044170:
                owner, end, damage, cause = [self.get(stack+4*i) for i in range(1, 5)]
                start = cpu.reg_read(UC_X86_REG_EDI)
                assert owner == self.owner and start == ref.SHOT+0xe0 and end == trace+4
                self.log.append(["terminal_brush_damage", self.vector(start), self.vector(end), damage, cause])
                self.stop_after_call()
            elif ip == 0x20018f80:
                owner, inner, outer, radius, ignore, cause = [self.get(stack+4*i) for i in range(1, 7)]
                size = struct.unpack("<3f", struct.pack("<3I", inner, outer, radius))
                assert owner == self.owner and ignore == target and cause == 4
                assert cpu.mem_read(ref.SHOT, 1) == b"\x00"
                self.log.append(["radius", self.vector(cpu.reg_read(UC_X86_REG_ESI)), *size])
                self.stop_after_call(result=0)
            elif ip == ref.TRAP:
                assert self.get(stack+4) == 0x42 and self.get(stack+8) == ref.SHOT and self.get(ref.SHOT+0xfc)&1
                self.log.append(["link"])
                self.stop_after_call()
            elif ip not in (EXPLODE, BOUNCE_EXIT):
                super().observe(cpu, ip, size, context)

        def run(self):
            stack = ref.STACK + 0xf000
            self.put(stack, ref.STOP)
            self.put(stack+4, ref.SHOT)
            self.put(stack+12, trace+0x30)
            self.vector(trace+0x30, ORIGIN)
            self.vector(ref.SHOT+0xe0, self.adjusted)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EBX, trace)
            self.cpu.emu_start(IMPACT, ref.STOP, count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP and self.cpu.reg_read(UC_X86_REG_ESP) == stack+4
            assert self.vector(ref.SHOT+0xe0) == CONTACT and self.get(ref.SHOT+0x14) == 0
            return {"calls": self.log, "material": self.cpu.mem_read(ref.SHOT+2, 1)[0],
                    "direction": self.cpu.mem_read(ref.SHOT+5, 1)[0]}

    committed = {
        "type0": {}, "type1_marked": {"kind": 1, "hit_marker": 2},
        "type2": {"kind": 2}, "type3_without_damage": {"kind": 3, "damage": 0, "splash": 0},
        "direct_and_brush": {"takedamage": True},
    }
    committed = {name: ImpactFinish(**args).run() for name, args in committed.items()}
    timed_events = {"type0_dry": (179, 7, 0), "type1_wet": (180, 20, 0),
                    "type2_floor": (182, 7, 54), "type2_no_floor": (182, 7, 5),
                    "type3_without_splash": (184, 7, 0)}
    for name, result in expiry.items():
        labels = [row[0] for row in result["calls"]]
        expected = ["reset_actor_refs", "floor", "surface_event", "water", "radius", "link"]
        if name == "special":
            assert labels == ["reset_actor_refs", "link"]
            assert result["material"] == result["direction"] == 0
            continue
        if name == "type3_without_splash":
            expected.remove("radius")
        assert labels == expected, (name, labels)
        event, material, direction = timed_events[name]
        assert result["calls"][2] == ["surface_event", event, 5]
        assert result["calls"][1][1:] == [(20, 20, 30), (20, 20, 14)]
        assert (result["material"], result["direction"]) == (material, direction)

    impact_events = {"type0": (179, 0), "type1_marked": (181, 0), "type2": (182, 39),
                     "type3_without_damage": (184, 0), "direct_and_brush": (179, 0)}
    for name, result in committed.items():
        labels = [row[0] for row in result["calls"]]
        expected = ["terminal_brush_damage", "surface_event", "radius", "link"]
        if name == "type3_without_damage":
            expected = ["surface_event", "link"]
        elif name == "direct_and_brush":
            expected.insert(0, "direct_damage")
        assert labels == expected, (name, labels)
        event, direction = impact_events[name]
        assert ["surface_event", event, 5] in result["calls"]
        assert (result["material"], result["direction"]) == (7, direction)
        if "terminal_brush_damage" in labels:
            assert ["terminal_brush_damage", ImpactFinish.adjusted, CONTACT, 250, 3] in result["calls"]
    return {"original_game_sha256": ref.GAME_SHA256, "cases": output, "timed_expiry": expiry, "impact_finish": committed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))

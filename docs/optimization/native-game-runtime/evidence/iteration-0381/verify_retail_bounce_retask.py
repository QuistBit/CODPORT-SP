"""Exercise original bounce retask, signed route acceptance, and the actual safety predicate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EIP,
                               UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW)

BOUNCE, RETASK, PATH, ARC = 0x2005DB80, 0x2005D8C0, 0x20052160, 0x2005CCA0
SAFETY, RETREAT = 0x2005D4C0, 0x2005D5B0
ASSIGN_SLOT, MORTAR_SLOT, CLOCK = 0x200E9A90, 0x202E05E8, 0x202DB258


def verify(game, evidence):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", evidence)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256

    initial = (5., 6., 7.)
    forecast = (10., 6., 20.)
    path_goal = (19., 6., 20.)
    active_goal = (21., 6., 20.)
    launch, velocity = (-22., 6., 80.), (35., 36., 37.)
    mode = 0x163
    assign = ref.SHIM + 0x40
    timer_cells = (0x28, 0x2C, 0x34)

    class Fixture(ref.Fixture):
        def __init__(self, *, secondary=None, ready=False, length=0, active=None,
                     current=initial, predicted=forecast, route_goal=path_goal,
                     radius=100, blocked=False, tick=550):
            super().__init__(raw)
            self.secondary = {None: 0, "self": self.entity, "other": ref.OTHER}[secondary]
            self.length = length
            self.blocked = blocked
            self.predicted = predicted
            self.position = None
            self.put(CLOCK, tick)
            self.put(ref.ACTORS + 0x1164, ref.SHOT)
            self.put(ref.ACTORS + 0x1170, int(ready))
            self.put(ref.SHOT + 0x204, self.secondary)
            self.put(ref.SHOT + 0x1A4, 780)
            self.put(ref.SHOT + 0x1EC, radius)
            self.put(ref.SHOT + 0x144, ref.OTHER)
            self.put(ref.OTHER + 0x10C, ref.SENTIENT + 0x2800)
            self.put(ref.SENTIENT + 0x2800, ref.OTHER)
            self.put(ref.SENTIENT + 0x2804, 1)
            self.put(ASSIGN_SLOT, assign)
            self.cpu.mem_write(MORTAR_SLOT, struct.pack("<H", mode))
            self.cpu.mem_write(0x2012F968, struct.pack("<f", 800.0))
            self.vector(self.entity + 0xE0, current)
            self.vector(ref.OTHER + 0xE0, (25., 26., 27.))
            self.vector(ref.SHOT + 0x150, predicted)
            self.vector(ref.ACTORS + 0x700, route_goal)
            self.set_path_length(length)
            if active is not None:
                movement = ref.OTHER + 0x100
                self.put(ref.SENTIENT + 0x40, movement)
                self.vector(movement + 0x38, active)
            self.calls = []

        def set_path_length(self, length):
            self.cpu.mem_write(ref.ACTORS + 0x6F4, struct.pack("<h", length))

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            if ip == RETASK:
                assert self.get(sp + 4) == ref.ACTORS
                self.calls.append("retask")
            elif ip == ARC:
                assert self.vector(cpu.reg_read(UC_X86_REG_EDX)) == launch
                assert self.get(sp + 4) == 0
                self.vector(cpu.reg_read(UC_X86_REG_EAX), velocity)
                self.calls.append("arc")
                self.stop_after_call(pop_bytes=4, result=1)
            elif ip == PATH:
                assert self.get(sp + 4) == ref.ACTORS
                assert self.vector(self.get(sp + 8)) == (launch[0], launch[1], launch[2] - 60)
                assert [self.get(sp + i) for i in (12, 16)] == [0, 1]
                self.set_path_length(self.length)
                self.calls.append("route")
                self.stop_after_call(pop_bytes=16)
            elif ip == assign:
                assert [self.get(sp + i) for i in (4, 8)] == [ref.ACTORS + 0x116C, mode]
                assert self.get(ref.ACTORS + 0x1170) == 1
                assert self.vector(ref.ACTORS + 0x1178) == (0., 0., 0.)
                assert self.get(ref.SHOT + 0x204) == self.secondary
                assert self.get(ref.SHOT + 0x1A4) == 780
                self.cpu.mem_write(ref.ACTORS + 0x116C, struct.pack("<H", mode))
                self.calls.append("publish_mode")
                self.stop_after_call()
            elif ip == SAFETY:
                assert cpu.reg_read(UC_X86_REG_ESI) == ref.ACTORS
                self.position = self.vector(cpu.reg_read(UC_X86_REG_EDX))
                self.calls.append("position")
            elif ip == ref.TRAP:
                assert self.get(sp + 4) == 0x34
                for offset, point in ((12, self.predicted), (24, self.position)):
                    assert point is not None
                    assert self.vector(self.get(sp + offset)) == (*point[:2], point[2] + 36), (offset, point, self.vector(self.get(sp + offset)))
                assert self.vector(self.get(sp + 16)) == self.vector(self.get(sp + 20)) == (0., 0., 0.)
                assert [self.get(sp + i) for i in (28, 32, 36)] == [ref.SLOT, 2047, 0x11]
                self.put(self.get(sp + 8), int(self.blocked))
                self.calls.append("sight")
                self.stop_after_call()
            elif ip == RETREAT:
                assert [self.get(sp + i) for i in (4, 8)] == [ref.ACTORS, 1]
                self.calls.append("forced_retreat")
                self.stop_after_call(pop_bytes=8, result=1)
            else:
                super().observe(cpu, ip, size, context)

        def run(self):
            sp = ref.STACK + 0xF000
            self.put(sp, ref.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP, sp)
            self.cpu.reg_write(UC_X86_REG_EAX, ref.ACTORS)
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027F)
            self.cpu.emu_start(BOUNCE, ref.STOP, count=16000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == sp + 4
            assert self.get(ref.ACTORS + 0x1164) == ref.SHOT
            return {
                "calls": self.calls,
                "position": self.position,
                "ready": self.get(ref.ACTORS + 0x1170),
                "secondary": {0: "none", self.entity: "self", ref.OTHER: "other"}[self.get(ref.SHOT + 0x204)],
                "deadline": self.get(ref.SHOT + 0x1A4),
                "timers": [self.get(ref.ACTORS + i) for i in timer_cells],
                "selected_mode": self.get(ref.ACTORS + 0x116C),
                "launch": self.vector(ref.ACTORS + 0x1178),
                "velocity": self.vector(ref.ACTORS + 0x1190),
            }

    accepted = ["retask", "arc", "route", "publish_mode"]
    refused = ["retask", "arc", "route", "position", "sight", "forced_retreat"]
    magnitude = 5033165.
    cases = (
        ("fresh_owner", {"length": 1, "tick": 1700}, accepted, None, "self", 1780, [605, 1750, 2250]),
        ("same_owner", {"secondary": "self", "length": 1}, accepted, None, "self", 780, [0, 0, 0]),
        ("zero_clears_self_and_checks_actual_position", {"secondary": "self"}, refused, initial, "none", 780, [0, 0, 0]),
        ("negative_path_clears_self_and_is_not_a_goal", {"secondary": "self", "length": -1},
         refused, initial, "none", 780, [0, 0, 0]),
        ("foreign_retains_owner_and_prefers_active_movement", {"secondary": "other", "length": 1, "active": active_goal},
         ["position", "sight", "forced_retreat"], active_goal, "other", 780, [0, 0, 0]),
        ("blocked_sight_keeps_existing_goal", {"ready": True, "length": 1, "blocked": True},
         ["position", "sight"], path_goal, "none", 780, [0, 0, 0]),
        ("outside_sphere_uses_no_sight", {"ready": True, "current": (131., 6., 20.)},
         ["position"], (131., 6., 20.), "none", 780, [0, 0, 0]),
        ("exact_sphere_boundary_still_traces", {"ready": True, "predicted": (0., 0., 0.),
         "current": (magnitude, 0., 0.), "radius": 4194304},
         ["position", "sight", "forced_retreat"], (magnitude, 0., 0.), "none", 780, [0, 0, 0]),
    )
    out = {}
    for name, setup, calls, position, secondary, deadline, timers in cases:
        observed = Fixture(**setup).run()
        assert (observed["calls"], observed["position"], observed["secondary"], observed["deadline"], observed["timers"]) == (
            calls, position, secondary, deadline, timers
        ), (name, observed)
        has_plan = calls == accepted
        assert observed["ready"] == int(has_plan or setup.get("ready", False)), observed
        assert observed["selected_mode"] == (mode if has_plan else 0), observed
        assert observed["launch"] == (launch if has_plan else (0., 0., 0.)), observed
        assert observed["velocity"] == (velocity if has_plan else (0., 0., 0.)), observed
        out[name] = observed
    class HeldRecompute(Fixture):
        def __init__(self, *, allow_held, solved):
            super().__init__(secondary="self")
            self.allow_held, self.solved = allow_held, solved
            self.input = ref.OTHER + 0x300
            self.output = ref.OTHER + 0x340
            self.put(ref.SENTIENT + 0x34, ref.SENTIENT + 0x2800)
            self.put(ref.OTHER + 0x108, ref.ACTORS + ref.ACTOR_SIZE)
            self.put(ref.ACTORS + 0x1168, 77)
            self.vector(self.input, initial)
            self.vector(self.input + 12, (0., 0., 60.))

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            if ip == 0x2005D2D0:
                assert self.get(sp + 4) == ref.ACTORS
                assert cpu.reg_read(ref.UC_X86_REG_ECX) == 77
                self.calls.append("check_weapon")
                self.stop_after_call(pop_bytes=4, result=1)
            elif ip == ARC:
                assert self.get(sp + 4) == 0
                assert cpu.reg_read(UC_X86_REG_EAX) == self.output + 12
                assert cpu.reg_read(UC_X86_REG_EDX) == self.output
                self.calls.append("mortar_arc")
                if self.solved:
                    self.vector(self.output + 12, velocity)
                self.stop_after_call(pop_bytes=4, result=int(self.solved))
            elif ip == 0x2005CE20:
                assert [self.get(sp + offset) for offset in (4, 8, 16)] == [
                    ref.ACTORS, self.output, self.output + 12
                ]
                self.calls.append("standard_fallback")
                self.stop_after_call(pop_bytes=16, result=0)
            else:
                super().observe(cpu, ip, size, context)

        def run(self):
            sp = ref.STACK + 0xF000
            for index, value in enumerate((ref.STOP, self.input, self.input + 12, mode,
                                           self.output + 12, self.allow_held)):
                self.put(sp + index * 4, value)
            self.cpu.reg_write(UC_X86_REG_ESP, sp)
            self.cpu.reg_write(UC_X86_REG_EAX, self.output)
            self.cpu.reg_write(UC_X86_REG_ESI, ref.ACTORS)
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027F)
            self.cpu.emu_start(0x2005D190, ref.STOP, count=16000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == sp + 24
            assert self.get(ref.ACTORS + 0x1164) == ref.SHOT
            assert self.get(ref.SHOT + 0x204) == self.entity
            assert self.get(ref.SHOT + 0x1A4) == 780
            return {"calls": self.calls, "accepted": self.cpu.reg_read(UC_X86_REG_EAX),
                    "velocity": self.vector(self.output + 12)}

    held = {}
    for name, allow, solve, calls in (
        ("held_without_permission", False, False, []),
        ("held_mortar_primary", True, True, ["check_weapon", "mortar_arc"]),
        ("held_mortar_uses_standard_fallback", True, False, ["check_weapon", "mortar_arc", "standard_fallback"]),
    ):
        result = HeldRecompute(allow_held=allow, solved=solve).run()
        assert result["calls"] == calls and result["accepted"] == int(solve), result
        assert result["velocity"] == (velocity if solve else (0., 0., 0.)), result
        held[name] = result

    return {"original_game_sha256": ref.GAME_SHA256, "cases": out, "held_recompute": held}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("evidence", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))

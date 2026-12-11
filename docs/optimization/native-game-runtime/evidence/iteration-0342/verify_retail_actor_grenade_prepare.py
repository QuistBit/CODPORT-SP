"""Execute original GAME's script grenade preparation, trajectory selection and recompute."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
    UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP,
)

CHECK, RECOMPUTE = 0x200685A0, 0x2005D190
MOTION_SETUP, TARGET_SAFETY, TARGET_OFFSET = 0x2005CBE0, 0x2005D2D0, 0x20073210
HINT_SPAWN, FREE_MAP_ENTITY = 0x2005C7C0, 0x20046200
MIN_ENERGY, TIME_CHOICES, ROUTE_FALLBACK, VALIDATE = 0x2005CD80, 0x2005CCA0, 0x2005CE20, 0x2005C830
MODE_TOKENS = {"min_energy": 23, "min_time": 24, "max_time": 25}
MODE_LABELS = {23: "min_energy", 24: "min_time", 25: "max_time"}
GRENADE_MASK, GRAVITY = 0x0280E091, 800.0


def load_reference(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    reference = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference)
    return reference


def run(game, reference):
    assert hashlib.sha256(game).hexdigest() == reference.GAME_SHA256
    shooter = reference.ACTORS
    target_actor = shooter + reference.ACTOR_SIZE
    target_ent = reference.ENTITIES + (reference.SLOT + 1) * 0x2C8
    sentients = reference.SENTIENT
    friendly_ent = target_ent + 0x2C8
    hint_cells = 0x200E9F68
    shot_origin, shot_velocity, script_offset = (reference.OTHER + i for i in (0x100, 0x120, 0x140))
    get_vector, get_mode, set_token, push_vector = (reference.SHIM + i for i in (0x30, 0x40, 0x50, 0x60))

    class Fixture(reference.Fixture):
        def __init__(
            self, *, mode="min_energy", target=(384, 0, 0), target_offset=(0, 0, 0),
            offset=(0, 0, 0), friendly_distance=None, hints=(), sight_blocks=0, impact=1.0,
            impact_slot=2047, gravity=GRAVITY, holding=False,
        ):
            super().__init__(game)
            self.mode = MODE_TOKENS[mode]
            self.offset = offset
            self.sight_blocks = sight_blocks
            self.impact = impact
            self.impact_slot = impact_slot
            self.records = []
            self.put(shooter + 4, sentients)
            self.put(sentients + 0x34, sentients + 0x60)
            self.put(0x202DB238, sentients)
            self.put(0x202DC12C, 0)
            self.put(0x202DB224, reference.ENTITIES)
            self.put(target_ent + 0x108, target_actor)
            self.put(friendly_ent + 0x108, 0)
            for i in range(36):
                self.put(sentients + i * 0x60 + 0x5C, 0xFFFFFFFF)
            self.sentient(0, self.entity, 1)
            self.sentient(1, target_ent, 2)
            if friendly_distance is not None:
                self.sentient(2, friendly_ent, 1)
                point = tuple(a + b for a, b in zip(target, target_offset))
                self.vector(friendly_ent + 0xE0, (point[0] + friendly_distance, *point[1:]))
            self.vector(self.entity + 0xE0, (0, 0, 0))
            self.vector(target_ent + 0xE0, target)
            self.vector(target_actor + 0x278, target_offset)
            self.put(reference.MODEL + 0x308, 120)
            self.put(shooter + 0x1164, reference.SHOT if holding else 0)
            self.put(shooter + 0x1168, 3)
            self.put(shooter + 0x116C, 13)
            self.put(shooter + 0x1170, 1)
            self.put(shooter + 0x1174, 4)
            self.vector(shooter + 0x1184, (-1, -2, -3))
            self.vector(script_offset, offset)
            self.cpu.mem_write(0x2012F968, struct.pack("<f", gravity))
            for address, token in ((0x202E05E2, 25), (0x202E05E6, 23), (0x202E05E8, 24)):
                self.cpu.mem_write(address, struct.pack("<H", token))
            for address, destination in (
                (0x200E9960, get_vector), (0x200E9950, get_mode),
                (0x200E9A90, set_token), (0x200E99A0, push_vector),
            ):
                self.put(address, destination)
            assert self.get(0x2008A524) == HINT_SPAWN
            for i, hint in enumerate(hints):
                hint_ent = reference.ENTITIES + (reference.SLOT + 3 + i) * 0x2C8
                self.vector(hint_ent + 0xE0, hint)
                self.invoke(HINT_SPAWN, [hint_ent])
                assert self.get(0x202DC12C) == i + 1 and self.vector(hint_cells + i * 12) == hint

        def sentient(self, index, entity, team):
            address = sentients + index * 0x60
            self.put(address, entity)
            self.put(address + 4, team)
            self.put(address + 0x5C, 0)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == FREE_MAP_ENTITY:
                entity = self.get(stack + 4)
                self.records.append(["consume_hint_entity", self.vector(entity + 0xE0)])
                self.stop_after_call()
            elif ip == get_vector:
                assert self.get(stack + 4) == 0
                self.vector(self.get(stack + 8), self.offset)
                self.stop_after_call()
            elif ip == get_mode:
                assert self.get(stack + 4) == 1
                self.stop_after_call(result=self.mode)
            elif ip == set_token:
                field, value = self.get(stack + 4), self.get(stack + 8)
                assert field == shooter + 0x116C and value == self.mode
                self.put(field, value)
                self.records.append(["store_mode", MODE_LABELS[value]])
                self.stop_after_call()
            elif ip == push_vector:
                assert self.get(stack + 4) == shooter + 0x1190
                self.records.append(["publish", self.vector(shooter + 0x1190)])
                self.stop_after_call()
            elif ip == TARGET_OFFSET:
                assert cpu.reg_read(UC_X86_REG_ECX) == sentients + 0x60
                self.records.append(["target_offset"])
            elif ip == TARGET_SAFETY:
                assert cpu.reg_read(UC_X86_REG_ECX) == 3 and self.get(stack + 4) == shooter
                self.records.append(["safety", self.vector(cpu.reg_read(UC_X86_REG_EBX))])
            elif ip == MOTION_SETUP:
                self.records.append(["set_up_launch"])
            elif ip == MIN_ENERGY:
                self.records.append(["select", "min_energy"])
            elif ip == TIME_CHOICES:
                label = "max_time" if self.get(stack + 4) else "min_time"
                self.records.append(["select", label])
            elif ip == ROUTE_FALLBACK:
                self.records.append(["fallback"])
            elif ip == VALIDATE:
                launch, velocity = [self.vector(cpu.reg_read(r)) for r in (UC_X86_REG_EAX, UC_X86_REG_EDI)]
                self.records.append(["validate", launch, velocity, self.vector(self.get(stack + 4))])
            elif ip == reference.TRAP:
                command, output, start, mins, maxs, end, skip = [
                    self.get(stack + i) for i in (4, 8, 12, 16, 20, 24, 28)
                ]
                assert skip == reference.SLOT
                if command == 0x34:
                    assert self.get(stack + 32) == 2047 and self.get(stack + 36) == GRENADE_MASK
                    blocked = 23 if self.sight_blocks else 0
                    self.sight_blocks = max(0, self.sight_blocks - 1)
                    self.put(output, blocked)
                    self.records.append(["sight", self.vector(start), self.vector(end), self.vector(mins), self.vector(maxs), blocked])
                else:
                    assert command == 0x32 and self.get(stack + 32) == GRENADE_MASK
                    self.cpu.mem_write(output, bytes(48))
                    self.cpu.mem_write(output, struct.pack("<f", self.impact))
                    self.cpu.mem_write(output + 0x28, struct.pack("<H", self.impact_slot))
                    self.records.append(["box", self.vector(start), self.vector(end), self.vector(mins), self.vector(maxs), self.impact, self.impact_slot])
                self.stop_after_call()
            else:
                return super().observe(cpu, ip, size, context)

        def invoke(self, entry, arguments, *, eax=0):
            stack = reference.STACK + 0xF000
            self.put(stack, reference.STOP)
            for i, argument in enumerate(arguments, 1):
                self.put(stack + i * 4, argument)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EAX, eax)
            self.cpu.reg_write(UC_X86_REG_ESI, shooter)
            self.cpu.emu_start(entry, reference.STOP, count=12000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == reference.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == stack + (24 if entry == RECOMPUTE else 4)
            return self.cpu.reg_read(UC_X86_REG_EAX)

        def check_script(self):
            self.invoke(CHECK, [reference.SLOT])
            assert self.get(shooter + 0x1174) == 4
            return {
                "accepted": self.get(shooter + 0x1170) == 1,
                "mode_token": self.get(shooter + 0x116C),
                "stored_launch": self.vector(shooter + 0x1178),
                "stored_offset": self.vector(shooter + 0x1184),
                "stored_velocity": self.vector(shooter + 0x1190),
                "calls": self.records,
            }

        def recompute(self, allow_held):
            result = self.invoke(RECOMPUTE, [
                self.entity + 0xE0, script_offset, self.mode, shot_velocity, int(allow_held),
            ], eax=shot_origin)
            return {
                "accepted": result == 1, "launch": self.vector(shot_origin),
                "velocity": self.vector(shot_velocity), "calls": self.records,
            }

    cases = {}
    for mode in MODE_TOKENS:
        observed = Fixture(mode=mode).check_script()
        assert observed["accepted"], (mode, observed)
        assert observed["mode_token"] == MODE_TOKENS[mode]
        assert [row[0] for row in observed["calls"]][-6:] == [
            "sight", "sight", "sight", "box", "store_mode", "publish",
        ]
        distance = 288
        if mode == "min_energy":
            seconds = math.sqrt(2 * distance / GRAVITY)
        else:
            speed_squared = 600 ** 2
            discriminant = math.sqrt(speed_squared ** 2 - (GRAVITY * distance) ** 2)
            numerator = speed_squared + discriminant if mode == "max_time" else speed_squared - discriminant
            seconds = math.sqrt(2 * numerator) / GRAVITY
        expected = (distance / seconds, 0, GRAVITY * seconds / 2)
        assert all(abs(a - b) < 0.0001 for a, b in zip(observed["stored_velocity"], expected))
        assert observed["calls"][4][-1] == (288, 0, 0)
        observed["independent_velocity"] = expected
        cases[mode] = observed

    observed = Fixture(target=(380, 8, 2), target_offset=(4, -8, -2), offset=(4, 8, 6)).check_script()
    assert observed["accepted"] and observed["stored_offset"] == (4, 8, 6)
    assert observed["calls"][1] == ["safety", (384, 0, 0)]
    assert observed["stored_launch"] == (-4, -8, 6)
    assert observed["calls"][4][-1] == (287, -2, 1.5)
    cases["actor_target_offset_and_rotated_launch"] = observed

    for distance in (11.875, 12.0, 12.125):
        observed = Fixture(friendly_distance=distance).check_script()
        assert observed["accepted"] == (distance > 12), (distance, observed)
        cases[f"friendly_distance_{distance}"] = observed

    observed = Fixture(sight_blocks=1).check_script()
    assert not observed["accepted"] and observed["calls"][-1] == ["fallback"]
    assert sum(row[0] == "sight" for row in observed["calls"]) == 1
    cases["first_obstruction_without_hint"] = observed

    observed = Fixture(target=(1200, 0, 0)).check_script()
    assert not observed["accepted"] and [row[0] for row in observed["calls"]][-2:] == ["select", "fallback"]
    cases["unreachable_energy_without_hint"] = observed

    observed = Fixture(sight_blocks=1, hints=((-50, 0, 48), (144, 0, 48))).check_script()
    assert observed["accepted"] and observed["calls"][:2] == [
        ["consume_hint_entity", (-50, 0, 48)], ["consume_hint_entity", (144, 0, 48)],
    ]
    validates = [row for row in observed["calls"] if row[0] == "validate"]
    assert len(validates) == 2 and validates[1][2] != validates[0][2]
    assert all(abs(a - b) < 0.0001 for a, b in zip(
        validates[1][2], (math.sqrt(172800), 0, 115200 / math.sqrt(172800)),
    ))
    cases["routes_through_matching_hint"] = observed

    observed = Fixture(impact=0.5, impact_slot=17).check_script()
    assert not observed["accepted"] and observed["calls"][-1] == ["fallback"]
    cases["terminal_box_rejects_nonworld_hit"] = observed

    observed = Fixture(impact=0.5, impact_slot=2046).check_script()
    assert not observed["accepted"] and observed["calls"][-1] == ["fallback"]
    cases["terminal_box_rejects_world_without_opponent"] = observed

    for allowed in (False, True):
        observed = Fixture(holding=True, mode="min_time").recompute(allowed)
        assert observed["accepted"] == allowed
        if allowed:
            assert observed["velocity"] == cases["min_time"]["stored_velocity"]
            assert all(row[0] != "publish" for row in observed["calls"])
        else:
            assert observed["calls"] == []
        cases[f"held_recompute_{allowed}"] = observed

    return {"game_sha256": reference.GAME_SHA256, "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--reference", type=Path, default=(
        Path(__file__).resolve().parent.parent / "iteration-0339" / "verify_retail_actor_grenade_reference.py"
    ))
    args = parser.parse_args()
    print(json.dumps(run(args.game.read_bytes(), load_reference(args.reference)), indent=2))

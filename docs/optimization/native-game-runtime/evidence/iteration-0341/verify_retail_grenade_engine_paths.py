"""Connect original GAME grenade paths to the saved original ENGINE trace dispatcher."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP,
    UC_X86_REG_ESI, UC_X86_REG_ESP,
)

ENGINE_SHA256 = "4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02"
DISPATCH, SIGHT, MOTION = 0x44A2F0, 0x44EAB0, 0x44E6C0
WORLD_SIGHT, POINT_ENTITY_SIGHT = 0x41E960, 0x420540
WORLD_MOTION, POINT_ENTITY_MOTION, MOTION_WORLD_EXTRA = 0x41CD60, 0x420390, 0x41FDB0
FLIGHT_RETIRE_PREFIX, FLIGHT_RETIRE_END = 0x20024590, 0x200246DB
TRAJECTORY_BOUNCE, ACTOR_RELEASE_EXIT = 0x20024DE0, 0x2005DF60
CLIPMASK, OWNER = 0x0280E091, 43


def load_reference(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    reference = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference)
    return reference


def map_engine(cpu, engine):
    pe = struct.unpack_from("<I", engine, 60)[0]
    assert engine[pe:pe + 4] == b"PE\0\0"
    base = struct.unpack_from("<I", engine, pe + 52)[0]
    size = struct.unpack_from("<I", engine, pe + 80)[0]
    assert base == 0x400000 and size % 4096 == 0
    cpu.mem_map(base, size)
    count = struct.unpack_from("<H", engine, pe + 6)[0]
    headers = struct.unpack_from("<H", engine, pe + 20)[0]
    for index in range(count):
        _, _, rva, raw_size, offset = struct.unpack_from("<8sIIII", engine, pe + 24 + headers + index * 40)
        if raw_size:
            cpu.mem_write(base + rva, engine[offset:offset + raw_size])


def run(game, engine, reference):
    assert hashlib.sha256(game).hexdigest() == reference.GAME_SHA256
    assert hashlib.sha256(engine).hexdigest() == ENGINE_SHA256
    shot, actor = reference.SHOT, reference.ACTORS
    bridge_return = reference.SHIM + 0x40
    position_ptr = reference.OTHER + 0x800
    extents = 0x2008B34C
    priority_map = 0x200A5AEC

    class Fixture(reference.Fixture):
        def __init__(self, *, world_sight=0, entity_sight=0, wall_impact=False):
            super().__init__(game)
            map_engine(self.cpu, engine)
            assert self.get(0x44B310 + 0x34 * 4) == 0x44A713
            assert self.get(0x44B310 + 0x3B * 4) == 0x44A828
            self.world_sight = world_sight
            self.entity_sight = entity_sight
            self.wall_impact = wall_impact
            self.world_motion_calls = 0
            self.bridge_stack = None
            self.records = []
            self.put(0x152BC58, reference.ENTITIES)
            self.put(0x152BC5C, 0x2C8)
            self.put(self.entity + 0xF8, 42)
            self.put(reference.ENTITIES + OWNER * 0x2C8 + 0xF8, 50)
            self.put(shot + 0x14, 2)
            self.put(shot + 0x18, reference.TICK)
            self.vector(shot + 0x20, (10, 20, 30))
            self.vector(shot + 0x2C, (100, 0, 0))
            self.vector(shot + 0xE0, (90, 60, 30))
            self.put(shot + 0xF8, OWNER)
            self.put(shot + 0x13C, CLIPMASK)
            self.put(shot + 0x1A4, 651)
            self.put(shot + 0x1EC, 4)
            self.put(shot + 0x274, 2001)
            self.put(shot + 0x278, 2002)

        def float_at(self, address):
            return struct.unpack("<f", self.cpu.mem_read(address, 4))[0]

        def observe(self, cpu, ip, size, context):
            if ip in (reference.ESTIMATE, reference.CHECK_POSITION):
                return
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == reference.TRAP and self.get(stack + 4) in (0x34, 0x3B):
                assert self.bridge_stack is None
                self.bridge_stack = stack
                self.put(stack - 8, bridge_return)
                self.put(stack - 4, stack + 4)
                cpu.reg_write(UC_X86_REG_ESP, stack - 8)
                cpu.reg_write(UC_X86_REG_EIP, DISPATCH)
            elif ip == reference.TRAP and self.get(stack + 4) == 0x42:
                assert self.get(stack + 8) == shot
                assert self.get(shot + 0x204) == 0 and self.vector(shot + 0x150) == (0, 0, 0)
                self.records.append(["link_released_missile"])
                self.stop_after_call()
            elif ip == bridge_return:
                original = self.bridge_stack
                assert stack == original - 4
                self.bridge_stack = None
                output = self.get(original + 8)
                if self.get(original + 4) == 0x34:
                    self.records.append(["engine_sight_output", self.get(output)])
                else:
                    slot = struct.unpack("<H", cpu.mem_read(output + 0x28, 2))[0]
                    self.records.append(["engine_motion_output", self.float_at(output), slot])
                assert cpu.reg_read(UC_X86_REG_EAX) == 0
                cpu.reg_write(UC_X86_REG_EIP, self.get(original))
                cpu.reg_write(UC_X86_REG_ESP, original + 4)
            elif ip == SIGHT:
                assert cpu.reg_read(UC_X86_REG_ECX) == extents
                assert self.get(stack + 8) == extents
                start = self.vector(cpu.reg_read(UC_X86_REG_EDX))
                end = self.vector(cpu.reg_read(UC_X86_REG_EAX))
                assert [self.get(stack + i) for i in (12, 16, 20, 24)] == [reference.SLOT, 0x7FF, 0x11, 0]
                self.records.append(["engine_sight", start, end])
            elif ip == WORLD_SIGHT:
                assert [self.get(stack + i) for i in (4, 12, 20, 24, 28)] == [0, 0, 0x11, 0, 0]
                self.records.append(["world_sight", self.world_sight])
                self.stop_after_call(result=self.world_sight)
            elif ip == POINT_ENTITY_SIGHT:
                work = self.get(stack + 4)
                slots = [self.get(work + i) for i in (0x18, 0x1C, 0x20, 0x24)]
                assert slots == [reference.SLOT, 0x7FF, 42, 0xFFFFFFFF]
                assert self.get(work + 0x28) == 0x11
                self.records.append(["entity_sight", slots, self.entity_sight])
                self.stop_after_call(result=self.entity_sight)
            elif ip == MOTION:
                assert [self.get(stack + i) for i in (12, 16, 20, 24, 28, 32, 36, 40)] == [
                    0, 0, OWNER, CLIPMASK & 0xFDFF3FFF, 0, 1, priority_map, 1,
                ]
                start = self.vector(self.get(stack + 8))
                end = self.vector(cpu.reg_read(UC_X86_REG_EAX))
                self.records.append(["engine_motion", start, end])
            elif ip == WORLD_MOTION:
                output = self.get(stack + 4)
                assert [self.get(stack + i) for i in (16, 24, 28)] == [0, CLIPMASK & 0xFDFF3FFF, 0]
                assert self.vector(cpu.reg_read(UC_X86_REG_EDX)) == (0, 0, 0)
                assert self.vector(cpu.reg_read(UC_X86_REG_ECX)) == (0, 0, 0)
                start, end = [self.vector(self.get(stack + i)) for i in (8, 12)]
                self.world_motion_calls += 1
                if self.wall_impact and self.world_motion_calls == 1:
                    cpu.mem_write(output, struct.pack("<f", 0.5))
                    self.vector(output + 4, tuple((a + b) / 2 for a, b in zip(start, end)))
                    self.vector(output + 0x10, (-1, 0, 0))
                else:
                    self.vector(output + 4, end)
                self.records.append(["world_motion"])
                self.stop_after_call()
            elif ip == MOTION_WORLD_EXTRA:
                self.records.append(["motion_world_extra"])
                self.stop_after_call()
            elif ip == POINT_ENTITY_MOTION:
                work = self.get(stack + 4)
                assert [self.get(work + i) for i in (0x48, 0x4C, 0x50, 0x54, 0x58)] == [
                    OWNER, 50, CLIPMASK & 0xFDFF3FFF, 1, priority_map,
                ]
                self.records.append(["entity_motion", OWNER, 50])
                self.stop_after_call()
            elif ip == TRAJECTORY_BOUNCE:
                self.records.append(["bounce_at", cpu.reg_read(UC_X86_REG_EDI)])
            else:
                return super().observe(cpu, ip, size, context)

        def run_entry(self, entry, receiver, arguments=(), *, end=reference.STOP, eax=0, edi=0):
            stack = reference.STACK + 0xF000
            self.put(stack, reference.STOP)
            for i, argument in enumerate(arguments, 1):
                self.put(stack + i * 4, argument)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_EAX, eax)
            self.cpu.reg_write(UC_X86_REG_EDI, edi)
            self.cpu.reg_write(UC_X86_REG_ESI, receiver)
            self.cpu.reg_write(UC_X86_REG_EDX, position_ptr)
            self.cpu.emu_start(entry, end, count=10000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == end
            assert self.bridge_stack is None
            if end == reference.STOP:
                assert self.cpu.reg_read(UC_X86_REG_ESP) == stack + 4
            return self.cpu.reg_read(UC_X86_REG_EAX)

        def cache(self):
            return [self.vector(shot + 0x150), self.get(shot + 0x274), self.get(shot + 0x278)]

    cases = {}
    for name, world, entity, result in (
        ("clear", 0, 0, 0), ("world_block", 31, 0, 1), ("entity_block", 0, 23, 1),
    ):
        f = Fixture(world_sight=world, entity_sight=entity)
        f.put(actor + 0x1164, shot)
        f.vector(shot + 0x150, (10, 20, 30))
        f.vector(position_ptr, (11, 20, 30))
        assert f.run_entry(reference.CHECK_POSITION, actor) == result
        assert f.records[0] == ["engine_sight", (10, 20, 66), (11, 20, 66)]
        expected_calls = ["engine_sight", "world_sight"]
        if not world:
            expected_calls.append("entity_sight")
        expected_calls.append("engine_sight_output")
        assert [row[0] for row in f.records] == expected_calls
        assert f.records[-1][-1] == (world or entity)
        cases[name] = {"game_reject": result, "calls": f.records}

    f = Fixture()
    f.run_entry(reference.ESTIMATE, shot)
    assert f.cache() == [(20, 20, 30), 750, 651]
    assert f.get(shot + 0x13C) == CLIPMASK
    group = ["engine_motion", "world_motion", "motion_world_extra", "entity_motion", "engine_motion_output"]
    assert [row[0] for row in f.records] == group * 2
    assert f.records[4] == f.records[9] == ["engine_motion_output", 1.0, 0x7FF]
    assert f.records[0] == ["engine_motion", (10, 20, 30), (20, 20, 30)]
    assert f.records[5] == ["engine_motion", (20, 20, 30), (20, 20, 28.5)]
    cases["motion_and_floor_probe"] = {"forecast": f.cache(), "calls": f.records}

    f = Fixture(wall_impact=True)
    f.put(shot + 0x10, 0x01000000)
    f.put(shot + 0x1A4, 800)
    f.run_entry(reference.ESTIMATE, shot)
    cases["motion_with_wall_bounce"] = {"forecast": f.cache(), "calls": f.records}
    assert [row for row in f.records if row[0] == "bounce_at"] == [["bounce_at", 600]]
    motion_results = [row for row in f.records if row[0] == "engine_motion_output"]
    assert motion_results == [["engine_motion_output", 0.5, 0x7FE]] + [
        ["engine_motion_output", 1.0, 0x7FF]
    ] * 2
    forecast, returned_tick, out_tick = f.cache()
    assert abs(forecast[0] - 4.9) < 0.00001 and forecast[1:] == (20, 30)
    assert returned_tick == out_tick == 800
    assert f.vector(shot + 0x2C) == (100, 0, 0) and f.get(shot + 0x13C) == CLIPMASK

    f = Fixture()
    f.put(actor + 0x1164, shot)
    f.put(shot + 0x204, f.entity)
    f.put(shot + 0xA0, 1)
    f.put(shot + 0x1A4, 650)
    f.vector(shot + 0x150, (1, 2, 3))
    f.call(reference.RELEASE)
    after_release = f.cache()
    assert after_release == [(0, 0, 0), 2001, 2002]
    assert f.get(actor + 0x1164) == shot and f.get(shot + 0x204) == 0
    assert f.get(shot + 0x1A4) == 650
    assert f.vector(shot + 0x20) == reference.POSITION
    f.run_entry(reference.ESTIMATE, shot)
    assert f.cache() == [reference.POSITION, 650, 650]
    cases["held_release_then_recompute"] = {
        "after_release": after_release,
        "forecast_after_next_query": f.cache(),
        "same_actor_reference": True,
    }

    f = Fixture()
    f.put(actor + 0x1164, shot)
    f.put(actor + reference.ACTOR_SIZE + 0x11AC, 0)
    f.put(actor + reference.ACTOR_SIZE + 0x1164, shot)
    f.put(actor + 2 * reference.ACTOR_SIZE + 0x11AC, 0)
    f.put(actor + 2 * reference.ACTOR_SIZE + 0x1164, reference.OTHER)
    f.put(shot + 0x204, f.entity)  # associated but not held
    f.vector(shot + 0x150, (1, 2, 3))
    f.cpu.mem_write(shot, b"\x03")
    f.run_entry(FLIGHT_RETIRE_PREFIX, actor, (shot,), end=FLIGHT_RETIRE_END)
    assert f.get(actor + 0x1164) == f.get(actor + reference.ACTOR_SIZE + 0x1164) == 0
    assert f.get(actor + 2 * reference.ACTOR_SIZE + 0x1164) == reference.OTHER
    assert f.get(shot + 0x204) == 0 and f.get(shot + 0x14) == 0
    assert f.cache() == [(1, 2, 3), 2001, 2002]
    assert f.cpu.mem_read(shot, 1) == b"\0"
    cases["terminal_phase_retires_references_before_free"] = {
        "removed_matching_references": 2, "foreign_reference_preserved": True,
        "forecast_during_terminal_prefix": f.cache(), "trajectory_type": f.get(shot + 0x14),
    }

    for name, ours, held in (
        ("held_by_same_actor", True, True),
        ("associated_with_same_actor", True, False),
        ("held_by_different_actor", False, True),
    ):
        f = Fixture()
        f.put(actor + 0x1164, shot)
        association = f.entity if ours else reference.OTHER
        f.put(shot + 0x204, association)
        f.put(shot + 0xA0, int(held))
        f.vector(shot + 0x150, (1, 2, 3))
        f.run_entry(ACTOR_RELEASE_EXIT, actor, eax=actor)
        released = ours and held
        assert f.get(actor + 0x1164) == shot
        assert f.get(shot + 0x204) == (0 if ours else association)
        assert f.records == ([["link_released_missile"]] if released else [])
        assert f.cache()[0] == ((0, 0, 0) if released else (1, 2, 3))
        cases[name] = {
            "association_cleared": ours, "ref_kept": True,
            "cache": f.cache(), "calls": f.records,
        }

    for name, flags, delta, normal, stops in (
        ("wall_reflect", 0x01000000, (100, 0, 0), (-1, 0, 0), False),
        ("ground_half_stop", 0x02000000, (0, 0, -20), (0, 0, 1), True),
    ):
        f = Fixture()
        f.put(shot + 0x10, flags)
        f.vector(shot + 0x2C, delta)
        trace = reference.OTHER + 0x200
        f.vector(trace + 4, (15, 20, 30))
        f.vector(trace + 0x10, normal)
        f.run_entry(TRAJECTORY_BOUNCE, trace, (shot,), eax=shot + 0x14, edi=600)
        observed = {
            "type": f.get(shot + 0x14), "time": f.get(shot + 0x18),
            "base": f.vector(shot + 0x20), "delta": f.vector(shot + 0x2C),
        }
        if stops:
            assert observed == {"type": 0, "time": 0, "base": (15, 20, 30), "delta": (0, 0, 0)}
        else:
            assert observed["type"] == 2 and observed["time"] == 600
            assert observed["delta"] == (-100, 0, 0)
            assert abs(observed["base"][0] - 14.9) < 0.00001
        cases[name] = observed

    return {
        "game_sha256": reference.GAME_SHA256,
        "engine_memory_image_sha256": ENGINE_SHA256,
        "geometry": "controlled collision leaves beneath the original GAME and ENGINE dispatcher / query owners",
        "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("engine_memory_image", type=Path)
    parser.add_argument("--reference", type=Path, default=(
        Path(__file__).resolve().parent.parent / "iteration-0339" / "verify_retail_actor_grenade_reference.py"
    ))
    args = parser.parse_args()
    print(json.dumps(run(args.game.read_bytes(), args.engine_memory_image.read_bytes(), load_reference(args.reference)), indent=2))

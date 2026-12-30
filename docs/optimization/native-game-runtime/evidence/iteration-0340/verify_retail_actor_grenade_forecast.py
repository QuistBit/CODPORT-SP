"""Run retail GAME's shared forecast and Actor's late position gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EIP, UC_X86_REG_EDX, UC_X86_REG_ESI, UC_X86_REG_ESP,
)


def load_reference(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(data, reference):
    assert hashlib.sha256(data).hexdigest() == reference.GAME_SHA256
    predictor, trajectory = 0x20024F40, 0x20001270
    shot, actor = reference.SHOT, reference.ACTORS
    owner_slot = 43
    position_ptr = reference.OTHER + 0x800
    current_origin = (90, 60, 30)
    trajectory_origin = (10, 20, 30)
    forecast_clipmask = 0x02ABCDEF
    nextthink_offset = 0x1A4

    class Fixture(reference.Fixture):
        def __init__(self, *, duration=250, start_solid=False, impact=False, no_impact=False, path_hit=0, bounce=False):
            super().__init__(data, draw=0)
            self.start_solid = start_solid
            self.impact = impact
            self.no_impact = no_impact
            self.path_hit = path_hit
            self.samples = []
            self.predictions = []
            self.flight_traces = []
            self.path_traces = []
            self.entries = []
            self.put(shot + 0x14, 2)
            self.put(shot + 0x18, reference.TICK)
            self.vector(shot + 0x20, trajectory_origin)
            self.vector(shot + 0x2C, (100, 0, 0))
            self.vector(shot + 0xE0, current_origin)
            self.put(shot + 0x10, 0x01000000 if bounce else 0)
            self.put(shot + 0xF8, owner_slot)
            self.put(shot + 0x13C, forecast_clipmask)
            self.put(shot + nextthink_offset, reference.TICK + duration)
            self.put(shot + 0x1EC, 4)
            self.put(shot + 0x274, 2001)
            self.put(shot + 0x278, 2002)

        def float_at(self, address):
            return struct.unpack("<f", self.cpu.mem_read(address, 4))[0]

        def observe(self, cpu, ip, size, context):
            if ip in (reference.ESTIMATE, reference.CHECK_POSITION):
                self.entries.append(ip)
                return
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == predictor:
                assert self.get(stack + 4) == shot
                assert self.get(stack + 16) == 1
                assert self.get(stack + 12) != self.get(stack + 20)
                duration = struct.unpack("<i", cpu.mem_read(stack + 8, 4))[0]
                self.predictions.append([duration, self.get(shot + 0x13C)])
                return
            if ip == trajectory:
                self.samples.append(cpu.reg_read(UC_X86_REG_EAX))
                return
            if ip != reference.TRAP:
                return super().observe(cpu, ip, size, context)
            command, output, start = [self.get(stack + i) for i in (4, 8, 12)]
            if command == 0x3B:
                end, owner, mask, extents = [self.get(stack + i) for i in (16, 20, 24, 28)]
                assert owner == owner_slot and mask == forecast_clipmask & 0xFDFF3FFF
                assert extents == 0x200A5AEC
                start_vector, end_vector = self.vector(start), self.vector(end)
                self.flight_traces.append([start_vector, end_vector])
                cpu.mem_write(output, bytes(48))
                cpu.mem_write(output, struct.pack("<f", 1.0))
                self.vector(output + 4, end_vector)
                if self.impact:
                    cpu.mem_write(output, struct.pack("<f", 0.5))
                    self.vector(output + 4, tuple((start + end) / 2 for start, end in zip(start_vector, end_vector)))
                    self.put(output + 0x1C, 0x10 if self.no_impact else 0)
                if self.start_solid:
                    cpu.mem_write(output + 0x2F, b"\x01")
            else:
                assert command == 0x34
                mins, maxs, end, slot, skip, mask = [
                    self.get(stack + i) for i in (16, 20, 24, 28, 32, 36)
                ]
                assert mins == maxs == 0x2008B34C and self.vector(mins) == (0, 0, 0)
                assert slot == reference.SLOT and skip == 0x7FF and mask == 0x11
                self.path_traces.append([self.vector(start), self.vector(end)])
                self.put(output, self.path_hit)
            self.stop_after_call()

        def run_entry(self, entry, receiver, position=position_ptr):
            stack = reference.STACK + 0xF000
            self.put(stack, reference.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP, stack)
            self.cpu.reg_write(UC_X86_REG_ESI, receiver)
            self.cpu.reg_write(UC_X86_REG_EDX, position)
            self.cpu.emu_start(entry, reference.STOP, count=5000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == reference.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == stack + 4
            return self.cpu.reg_read(UC_X86_REG_EAX)

        def forecast(self, cache=(0, 0, 0)):
            self.vector(shot + 0x150, cache)
            before = self.cpu.mem_read(shot, 0x2C8)
            self.run_entry(reference.ESTIMATE, shot)
            after = self.cpu.mem_read(shot, 0x2C8)
            assert after[:0x150] == before[:0x150]
            assert after[0x15C:0x274] == before[0x15C:0x274]
            assert after[0x27C:] == before[0x27C:]
            return {
                "forecast": self.vector(shot + 0x150),
                "return_tick": self.get(shot + 0x274),
                "out_tick": self.get(shot + 0x278),
                "predictor_calls": self.predictions,
                "trajectory_samples_ms": self.samples,
                "flight_traces": self.flight_traces,
            }

        def late_gate(self, point):
            self.put(actor + 0x1164, shot)
            self.vector(shot + 0x150, trajectory_origin)
            self.vector(position_ptr, point)
            result = self.run_entry(reference.CHECK_POSITION, actor)
            assert self.get(actor + 0x1164) == shot
            return {"reject": result, "path_traces": self.path_traces}

        def acquire(self, point):
            self.vector(self.entity + 0xE0, point)
            self.call(reference.ACQUIRE)
            assert self.entries == [reference.ESTIMATE, reference.CHECK_POSITION]
            return {
                "has_missile_reference": self.get(actor + 0x1164) == shot,
                "predictions": self.predictions,
                "late_path_traces": self.path_traces,
                "rng_calls": self.calls.count("draw"),
            }

    cases = {}
    for axis, vector in enumerate(((1, 0, 0), (0, 2, 0), (0, 0, 3))):
        observed = Fixture().forecast(vector)
        assert observed["forecast"] == vector
        assert (observed["return_tick"], observed["out_tick"]) == (2001, 2002)
        assert observed["predictor_calls"] == observed["trajectory_samples_ms"] == observed["flight_traces"] == []
        cases[f"cache_axis_{axis}"] = observed

    for duration, samples, tick in ((100, [550], 650), (101, [550, 650], 750), (250, [550, 650, 750], 850)):
        observed = Fixture(duration=duration).forecast()
        assert observed["predictor_calls"] == [[duration, forecast_clipmask & 0xFDFF3FFF]]
        assert observed["trajectory_samples_ms"] == samples
        assert [observed["return_tick"], observed["out_tick"]] == [tick, reference.TICK + duration]
        assert len(observed["flight_traces"]) == 2 * (len(samples) - 1)
        assert observed["forecast"] == (10 + 10 * (len(samples) - 1), 20, 30)
        cases[f"duration_{duration}"] = observed

    observed = Fixture(bounce=True).forecast()
    assert [observed["return_tick"], observed["out_tick"]] == [800, 800]
    assert observed["trajectory_samples_ms"] == [550, 650, 750]
    cases["bounce_flag_return_tick_without_impact"] = observed

    observed = Fixture(start_solid=True).forecast()
    assert [observed["return_tick"], observed["out_tick"]] == [0, 550]
    assert observed["forecast"] == current_origin
    assert observed["trajectory_samples_ms"] == [550, 650] and len(observed["flight_traces"]) == 1
    cases["start_solid_uses_current_origin_and_tick"] = observed

    observed = Fixture(impact=True).forecast()
    assert [observed["return_tick"], observed["out_tick"]] == [650, 650]
    assert observed["forecast"] == (15, 20, 30)
    assert len(observed["flight_traces"]) == 1
    cases["non_bouncing_impact_writes_both_ticks"] = observed

    observed = Fixture(impact=True, no_impact=True).forecast()
    assert [observed["return_tick"], observed["out_tick"]] == [0, 550]
    assert observed["forecast"] == current_origin
    assert len(observed["flight_traces"]) == 1
    cases["no_impact_surface_uses_current_origin_and_tick"] = observed

    constants = Fixture()
    assert constants.vector(0x2008B34C) == (0, 0, 0)
    radius_multiplier = constants.float_at(0x20089718)
    trace_z_offset = constants.float_at(0x2009A210)
    probe_drop = constants.float_at(0x2009A2D0)
    radius = 4 * radius_multiplier
    for name, distance, path_hit, reject, visited in (
        ("inside_clear", radius - 1, 0, 0, True),
        ("inside_obstructed", radius - 1, 23, 1, True),
        ("radius_equal", radius, 0, 0, True),
        ("radius_outside", radius + 1, 0, 1, False),
    ):
        point = (10 + distance, 20, 30)
        observed = Fixture(path_hit=path_hit).late_gate(point)
        assert observed["reject"] == reject, (name, radius, observed)
        expected_trace = [(10, 20, 30 + trace_z_offset), (point[0], 20, 30 + trace_z_offset)]
        assert observed["path_traces"] == ([expected_trace] if visited else [])
        cases[name] = observed

    observed = Fixture().late_gate((10, 20, 30 + radius + 1))
    assert observed == {"reject": 1, "path_traces": []}
    cases["vertical_radius_outside"] = observed

    for name, path_hit, retained in (("retain", 0, True), ("clear", 23, False)):
        observed = Fixture(duration=100, path_hit=path_hit).acquire(trajectory_origin)
        assert len(observed["late_path_traces"]) == 1
        assert observed["has_missile_reference"] == retained
        assert observed["rng_calls"] == 1 and len(observed["predictions"]) == 1
        cases[f"writer_and_real_predictor_{name}"] = observed

    return {
        "game_sha256": reference.GAME_SHA256,
        "controlled": ["ENGINE results at GAME syscalls 0x34 and 0x3b", "RNG choice", "fixture entities, flags and times"],
        "retail_constants": {
            "radius_multiplier": radius_multiplier,
            "trace_z_offset": trace_z_offset,
            "prediction_downward_probe_delta": probe_drop,
        },
        "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--reference", type=Path, default=(
        Path(__file__).resolve().parent.parent / "iteration-0339" / "verify_retail_actor_grenade_reference.py"
    ))
    args = parser.parse_args()
    print(json.dumps(run(args.game.read_bytes(), load_reference(args.reference)), indent=2))

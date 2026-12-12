"""Witness the retail GAME Actor route request and Sentient node cache."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import UC_X86_REG_FPCW


def main(game, fixture):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", fixture)
    retail = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retail)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == retail.GAME_SHA256
    request, reset, clear_progress = 0x20052160, 0x20052A30, 0x2005F2E0
    local_start, node_query = 0x2006B4C0, 0x20071240
    ordinary, constrained, constraint_check = 0x200636E0, 0x200638D0, 0x20060010
    path = retail.ACTORS + 0x374
    start, end, goal = retail.OTHER + 0x800, retail.OTHER + 0x880, retail.OTHER + 0x900
    origin = (5, 6, 7)

    class Route(retail.Fixture):
        def __init__(self, current=2, total=2, flags=0, z=.03125, linked=False,
                     cache="present", start_query="none", have_goal=True, threshold=None, sparse=False):
            super().__init__(raw)
            self.planes = [(1., 0., threshold)] if threshold is not None else []
            if sparse:
                self.planes = [(0., 1., 0.), (1., 0., threshold)]
            slots = [1, 3] if sparse else [0]
            for slot, plane in zip(slots, self.planes):
                row = retail.ACTORS + 0x10fc + slot * 0x18
                self.put(row, 1)
                self.vector(row + 8, plane)
            self.start_query = start_query
            self.have_goal = have_goal
            self.goal = (40, 41, 42+z)
            self.vector(path + 0x38c, (40, 41, 42))
            self.vector(goal, self.goal)
            self.goal = self.vector(goal)
            self.vector(start + 0x38, (4, 0, 0))
            self.vector(end + 0x38, (8, 0, 0))
            self.cpu.mem_write(path + 0x380, struct.pack("<hh", current, total))
            self.put(path + 0x3b8, flags)
            self.put(retail.ACTORS + 0x774, 329)
            self.put(self.entity + 0x294, retail.OTHER if linked else 0)
            if cache != "absent":
                self.put(retail.SENTIENT + 0x54, start)
                self.cpu.mem_write(retail.SENTIENT + 0x58, b"\1")
                self.cpu.mem_write(start + 0x20, struct.pack("<H", int(cache == "present")))

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(retail.UC_X86_REG_ESP)
            if ip == clear_progress:
                assert cpu.reg_read(retail.UC_X86_REG_EDI) == path
                assert cpu.reg_read(retail.UC_X86_REG_EBX) == self.entity + 0xe0
                self.calls.append("clear_path_progress")
                self.stop_after_call()
            elif ip == reset:
                assert cpu.reg_read(retail.UC_X86_REG_ESI) == retail.ACTORS
                self.calls.append("discard_prior")
            elif ip == local_start:
                assert cpu.reg_read(retail.UC_X86_REG_ECX) == retail.ACTORS
                self.calls.append("local_start_query")
            elif ip == node_query:
                assert cpu.reg_read(retail.UC_X86_REG_EAX) == 0xfffffffe
                assert cpu.reg_read(retail.UC_X86_REG_ECX) == 64
                assert struct.unpack("<f", cpu.mem_read(sp + 8, 4))[0] == 192
                xyz = self.vector(cpu.reg_read(retail.UC_X86_REG_ESI))
                if xyz == origin:
                    self.calls.append("find_start_node")
                    count = int(self.start_query != "none")
                    result = start if self.start_query == "reachable" else 0
                    if count:
                        self.put(self.get(sp + 4), start)
                else:
                    assert xyz == self.goal
                    self.calls.append("find_goal_node")
                    count = int(self.have_goal)
                    result = end if self.have_goal else 0
                if self.planes:
                    assert self.get(sp + 20) == len(self.planes)
                    self.check_planes(self.get(sp + 12), self.get(sp + 16))
                elif xyz != origin:
                    assert [self.get(sp + i) for i in (12, 16, 20)] == [0, 0, 0]
                self.put(self.get(sp + 24), count)
                self.stop_after_call(result=result)
            elif ip == constraint_check:
                node = cpu.reg_read(retail.UC_X86_REG_EBX)
                assert node in (start, end)
                self.calls.append("check_start_plane" if node == start else "check_goal_plane")
            elif ip in (ordinary, constrained):
                args = [self.get(sp + i) for i in range(4, 33, 4)]
                assert args[0:2] == [path, 2]
                assert self.vector(args[2]) == origin
                assert args[3:7] == [start, goal, 1, 0]
                assert self.get(args[7]) == end
                if ip == constrained:
                    assert self.get(args[7] + 4) == len(self.planes)
                    self.check_planes(self.get(args[7] + 8), self.get(args[7] + 12))
                self.calls.append("solve_constrained" if ip == constrained else "solve_ordinary")
                self.cpu.mem_write(path + 0x380, struct.pack("<hh", 3, 6))
                self.stop_after_call(result=1)
            else:
                return super().observe(cpu, ip, size, context)

        def check_planes(self, normals, limits):
            for i, (x, y, limit) in enumerate(self.planes):
                assert struct.unpack("<2f", self.cpu.mem_read(normals + i*8, 8)) == (x, y)
                assert struct.unpack("<f", self.cpu.mem_read(limits + i*4, 4)) == (limit,)

        def run(self):
            sp = retail.STACK + 0xf000
            for i, arg in enumerate((retail.STOP, retail.ACTORS, goal, 0, 1)):
                self.put(sp + 4*i, arg)
            self.cpu.reg_write(retail.UC_X86_REG_ESP, sp)
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027f)
            self.cpu.reg_write(retail.UC_X86_REG_EAX, 0)
            self.cpu.emu_start(request, retail.STOP, count=8000)
            assert self.cpu.reg_read(retail.UC_X86_REG_EIP) == retail.STOP
            assert self.cpu.reg_read(retail.UC_X86_REG_ESP) == sp + 20
            lengths = list(struct.unpack("<hh", self.cpu.mem_read(path + 0x380, 4)))
            flags = list(self.cpu.mem_read(retail.SENTIENT + 0x58, 2))
            return lengths, flags

    local = ["local_start_query"]
    look = local + ["find_start_node"]
    ordinary_path = ["find_goal_node", "solve_ordinary"]
    planes = ["find_goal_node", "check_start_plane", "check_goal_plane"]
    discard = ["discard_prior", "clear_path_progress"]
    rows = {
        "existing_close_goal_no_search": ({}, [], [2, 2], [1, 0]),
        "z_only_change_replans": ({"z": .04}, discard + local + ordinary_path, [3, 6], [1, 0]),
        "truncated_more_than_quarter_retained": ({"current": 3, "total": 8, "flags": 4}, [], [3, 8], [1, 0]),
        "truncated_quarter_replans": ({"total": 8, "flags": 4}, discard + local + ordinary_path, [3, 6], [1, 0]),
        "linked_entity_clears_path": ({"linked": True}, ["clear_path_progress"], [0, 0], [1, 0]),
        "cold_node_search_no_result": ({"current": 0, "total": 0, "cache": "absent"}, look, [0, 0], [1, 1]),
        "cache_rebuild_finds_reachable_start": ({"current": 0, "total": 0, "cache": "inactive", "start_query": "reachable"},
                                                look + ordinary_path, [3, 6], [1, 0]),
        "cold_cache_keeps_geometric_fallback": ({"current": 0, "total": 0, "cache": "absent", "start_query": "geometric"},
                                                look + ordinary_path, [3, 6], [1, 1]),
        "cached_node_route_without_prior_path": ({"current": 0, "total": 0}, local + ordinary_path, [3, 6], [1, 0]),
        "path_replacement_has_no_reachable_goal": ({"z": .04, "have_goal": False}, discard + local + ["find_goal_node"], [0, 0], [1, 0]),
        "local_constraint_includes_goal_on_plane": ({"current": 0, "total": 0, "threshold": 8},
                                                     local + planes + ["solve_constrained"], [3, 6], [1, 0]),
        "sparse_actor_slots_still_keep_plane_order": ({"current": 0, "total": 0, "threshold": 8, "sparse": True},
                                                       local + planes + ["solve_constrained"], [3, 6], [1, 0]),
        "local_constraint_rejects_goal_beyond_plane": ({"current": 0, "total": 0, "threshold": 6}, local + planes, [0, 0], [1, 0]),
        "local_constraint_rejects_start_first": ({"current": 0, "total": 0, "threshold": 3},
                                                  local + planes[:-1], [0, 0], [1, 0]),
    }
    out = {}
    for name, (inputs, calls, lengths, flags) in rows.items():
        route = Route(**inputs)
        try:
            actual_lengths, actual_flags = route.run()
        except Exception as error:
            raise RuntimeError((name, route.calls, hex(route.cpu.reg_read(retail.UC_X86_REG_EIP)),
                                hex(route.cpu.reg_read(retail.UC_X86_REG_ESP)))) from error
        assert (actual_lengths, actual_flags, route.calls) == (lengths, flags, calls), (name, actual_lengths, actual_flags, route.calls)
        if "clear_path_progress" in calls:
            assert route.get(retail.ACTORS + 0x774) == 0
        if flags[0] and "find_start_node" in calls:
            expected_node = 0 if len(calls) == 2 else start
            assert route.get(retail.SENTIENT + 0x54) == expected_node
        out[name] = {"calls": calls, "path_lengths": lengths, "cache_flags": flags}
    return {"original_game_sha256": retail.GAME_SHA256,
            "goal_reuse_squared_epsilon": struct.unpack("<f", route.cpu.mem_read(0x2009a1d8, 4))[0],
            "scope": "Actual 52160, 61570, 52A30, 735D0, 5FF40, 60120, 601B0 and 60010. Actor plane extraction runs through actual 6B4C0. Progress clearing, geometric and reachable node selection, and the final A* path builder are controlled.",
            "cases": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("fixture", type=Path)
    print(json.dumps(main(**vars(parser.parse_args())), indent=2))

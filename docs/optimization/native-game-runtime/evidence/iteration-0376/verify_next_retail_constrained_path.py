"""Witness retail constrained graph traversal 638D0 with controlled path builder."""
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
    node_base, node_stride = 0x200EA5D0, 0x74
    graph_link_base = retail.OTHER + 0x200
    actor_path, origin, goal = retail.ACTORS + 0x374, retail.OTHER + 0x600, retail.OTHER + 0x620
    block, normals, limits = retail.OTHER + 0x640, retail.OTHER + 0x660, retail.OTHER + 0x680
    search, build = 0x200638D0, 0x2005FA70
    team = 2

    def node(index):
        return node_base + index * node_stride

    class Graph(retail.Fixture):
        def __init__(self, x_limit, inside_team_block=False, close_outside=False, two_planes=False):
            super().__init__(raw)
            self.parents = []
            self.vector(origin, (0, 0, 0))
            self.vector(goal, (8, 0, 0))
            coordinates = [(0, 0, 0), (12, 0, 0), (4, 2, 0), (8, 0, 0)]
            links = [[(1, 1, close_outside), (2, 10, inside_team_block)], [(3, 1, False)],
                     [(3, 10, False)], []]
            for i, (xyz, outgoing) in enumerate(zip(coordinates, links)):
                key = node(i)
                address = graph_link_base + i * 0x40
                self.vector(key + 0x38, xyz)
                self.cpu.mem_write(key + 0x20, struct.pack("<H", len(outgoing)))
                self.put(key + 0x58, address)
                for j, (target, cost, blocked) in enumerate(outgoing):
                    teams = [0, 0, int(blocked), 0]
                    self.cpu.mem_write(address + j*12, struct.pack("<H2x4Bf", target, *teams, cost))
            for i, word in enumerate((node(3), 2 if two_planes else 1, normals, limits)):
                self.put(block + i*4, word)
            self.cpu.mem_write(normals, struct.pack("<4f", 1, 0, 0, 1))
            self.cpu.mem_write(limits, struct.pack("<2f", x_limit, 1))

        def observe(self, cpu, ip, size, context):
            if ip == build:
                current = node(3)
                for i in range(4):
                    assert current >= node_base and (current - node_base) % node_stride == 0
                    self.parents.append((current - node_base) // node_stride)
                    if current == node(0):
                        break
                    current = self.get(current + 0x68)
                assert self.parents[-1] == 0
                self.parents.reverse()
                self.stop_after_call(pop_bytes=28, result=37)
                return
            return super().observe(cpu, ip, size, context)

        def run(self):
            sp = retail.STACK + 0xf000
            for i, arg in enumerate((retail.STOP, actor_path, team, origin, node(0), goal, 1, 0, block)):
                self.put(sp + i*4, arg)
            self.cpu.reg_write(retail.UC_X86_REG_ESP, sp)
            self.cpu.reg_write(UC_X86_REG_FPCW, 0x027f)
            self.cpu.emu_start(search, retail.STOP, count=10000)
            assert self.cpu.reg_read(retail.UC_X86_REG_EIP) == retail.STOP
            assert self.cpu.reg_read(retail.UC_X86_REG_ESP) == sp + 4
            return self.cpu.reg_read(retail.UC_X86_REG_EAX)

    cases = {
        "cheaper_outside_rejected": ((8,), 37, [0, 2, 3]),
        "cheap_node_on_plane_is_eligible": ((12,), 37, [0, 1, 3]),
        "planes_can_leave_no_route": ((8, False, False, True), 0, []),
        "team_blocks_inside_before_cost": ((8, True), 0, []),
        "team_blocks_cheapest_even_when_plane_allows": ((12, False, True), 37, [0, 2, 3]),
        "second_plane_eliminates_only_detour": ((12, False, True, True), 0, []),
    }
    receipt = {}
    for name, (inputs, expect_result, expect_path) in cases.items():
        graph = Graph(*inputs)
        try:
            result = graph.run()
        except Exception as error:
            raise RuntimeError((name, graph.parents, hex(graph.cpu.reg_read(retail.UC_X86_REG_EIP)),
                                hex(graph.cpu.reg_read(retail.UC_X86_REG_ESP)))) from error
        assert (result, graph.parents) == (expect_result, expect_path), (name, result, graph.parents)
        receipt[name] = {"builder_status": result, "selected_node_ids": graph.parents}
    return {"original_game_sha256": retail.GAME_SHA256,
            "scope": "Actual constrained graph search 638D0 on a four-node placed fixture, observing native parent pointers at the controlled 5FA70 path-builder boundary.",
            "cases": receipt}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("fixture", type=Path)
    print(json.dumps(main(**vars(parser.parse_args())), indent=2))

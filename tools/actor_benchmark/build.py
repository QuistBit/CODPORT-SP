#!/usr/bin/env python3
"""Build a finite, independent SP world for the Actor benchmark."""
import argparse
import hashlib
from pathlib import Path
from struct import pack
from typing import NamedTuple
import sys
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "render_test"))
from build_map import Range, WORLD, EXTENT

MAX_ACTORS = 32
COUNTS = (0, 1, 2, 5, 10, 16, 20, MAX_ACTORS)
CASES = ("empty", "standing", "waiting", "move", "follow", "opposing",
         "detect", "combat", "cover", "animation", "damage", "spawn")
HERE = Path(__file__).resolve().parent
PITCH = 160


def entity(kind, **fields):
    pairs = dict(classname=kind, **fields)
    return "{\n" + "".join(f'"{k}" "{v}"\n' for k, v in pairs.items()) + "}\n"


def arena():
    m = Range()
    m.parts[1].extend(bytes((110, 117, 124)) * (512 * 512))
    e = EXTENT
    m.box((-e, -e, -64), (e, e, 0), 0, visible=False)
    for axis in (0, 1):
        for sign in (-1, 1):
            lo, hi = [-e, -e, 0], [e, e, 128]
            if sign < 0:
                hi[axis] = -e + 16
            else:
                lo[axis] = e - 16
            m.box(lo, hi, 1)
            m.face(WORLD[:3], WORLD[3:], axis, sign, 4, inside=True, light=-1)
    m.face(WORLD[:3], WORLD[3:], 2, 1, 4, inside=True, light=-1)
    for i, x in enumerate(range(-e, e, 512)):
        m.face((x, -e, 0), (x + 512, e, 0), 2, 1, i % 2, tile=192)
    m.end_model(WORLD)
    soups, brushes = m.first
    m.add(20, "9i", 0, -1, -2, *WORLD)
    for i in range(brushes):
        m.add(22, "I", i)
    m.add(9, "6f2i", *WORLD, 0, soups)
    m.add(10, "I", 0)
    m.add(17, "6f7i", *WORLD, 0, 0, 0, 0, 1, 0, 0)
    for cluster in range(2):
        m.add(21, "9i", cluster, 0, 0, 0, 0, brushes, 0, 0, 0)
    m.add(28, "2i2B", 2, 1, 3, 3)
    return m


NODE_TYPES = {"node_pathnode": 1, "node_cover_crouch": 3}
PLAYER = (-12, 0)
ANCHOR = "ab_anchor"


class Node(NamedTuple):
    point: tuple
    kind: str = "node_pathnode"
    name: str = ""
    target: str = ""

    def text(self):
        x, y = self.point
        fields = {"origin": f"{x} {y} 24"}
        if self.name:
            fields["targetname"] = self.name
        if self.target:
            fields["target"] = self.target
        if self.kind == "node_cover_crouch":
            fields["angles"] = "0 0 0" if x < 0 else "0 180 0"
        return entity(self.kind, **fields)


def arena_nodes():
    # The leader is the last child. The stock [-5, -1] interval then
    # spans 3 + 5 + 7 + 9 + 11 distinct places in the preceding ranks.
    # Siblings share their parent's target, each edge stays on the grid.
    names = {PLAYER: ANCHOR}
    targets = {(PLAYER[0] + 1, 0): ANCHOR}
    for level in range(1, 6):
        x = PLAYER[0] + 6 - level
        for y in range(-level, level + 1):
            parent_y = min(level - 1, max(1 - level, y))
            label = f"ab_f{level}_{parent_y + 9}"
            names[x, y] = label
            targets[x + 1, parent_y] = label
    nodes = []
    for x in range(-13, 14):
        for y in range(-9, 10):
            kind = "node_cover_crouch" if abs(x) == 3 else "node_pathnode"
            nodes.append(Node((x * PITCH, y * PITCH), kind,
                              names.get((x, y), ""), targets.get((x, y), "")))
    return nodes


def node_keys(nodes):
    """Build the GAME sort keys for these two non-negotiation node types."""
    if not 0 < len(nodes) <= 2048:
        raise ValueError("invalid node count")
    named = {}
    for i, node in enumerate(nodes):
        if node.name:
            named.setdefault(node.name, []).append(i)
    parents = [-1] * len(nodes)
    children = {}
    for i, node in enumerate(nodes):
        if not node.target:
            continue
        if node.target not in named:
            raise ValueError("missing node destination")
        children[i] = named[node.target]
        for j in children[i]:
            if i == j or parents[j] != -1:
                raise ValueError("invalid node predecessor")
            parents[j] = i
    groups, depths = [0] * len(nodes), [0] * len(nodes)
    group = 0
    for root in children:
        if parents[root] != -1:
            continue
        group += 1
        pending = [(root, 1)]
        while pending:
            i, depth = pending.pop()
            groups[i], depths[i] = group, depth
            pending.extend((j, depth + 1) for j in children.get(i, ()))
    if any(parents[i] != -1 and not depths[i] for i in range(len(nodes))):
        raise ValueError("cyclic node chain")
    # At most 2048 nodes. The signed WORD predecessor 0xffff sorts as -1.
    return [(-groups[i], depths[i], parents[i], -NODE_TYPES[node.kind])
            for i, node in enumerate(nodes)]


def physical_order(nodes):
    """Match C1NAV14_NodeSort, including the permutation of equal keys."""
    keys = node_keys(nodes)
    order = list(range(len(nodes)))

    def key(i):
        return keys[order[i]]

    def swap(i, j):
        order[i], order[j] = order[j], order[i]

    stack = [(0, len(order) - 1)]
    while stack:
        lo, hi = stack.pop()
        if hi - lo + 1 <= 8:
            for last in range(hi, lo, -1):
                swap(max(range(lo, last + 1), key=key), last)
            continue
        mid = lo + (hi - lo + 1) // 2
        for a, b in ((lo, mid), (lo, hi), (mid, hi)):
            if key(a) > key(b):
                swap(a, b)
        left, right = lo, hi
        while True:
            if mid > left:
                left += 1
                while left < mid and key(left) <= key(mid):
                    left += 1
            if mid <= left:
                left += 1
                while left <= hi and key(left) <= key(mid):
                    left += 1
            right -= 1
            while right > mid and key(right) > key(mid):
                right -= 1
            if left > right:
                break
            swap(left, right)
            if mid == right:
                mid = left
        right += 1
        if mid < right:
            right -= 1
            while right > mid and key(right) == key(mid):
                right -= 1
        if mid >= right:
            right -= 1
            while right > lo and key(right) == key(mid):
                right -= 1
        if lo < right:
            stack.append((lo, right))
        if left < hi:
            stack.append((left, hi))
    return order


def navigation(nodes):
    # V7 adjacency and visibility refer to the physical order.
    lookup = {p: i for i, p in enumerate(nodes)}
    assert len(lookup) == len(nodes) > 8
    block = bytearray(pack("<IH", 7, len(nodes)))
    for x, y in nodes:
        links = []
        for dx in (-PITCH, 0, PITCH):
            for dy in (-PITCH, 0, PITCH):
                j = lookup.get((x + dx, y + dy))
                if j is not None and (dx or dy):
                    links.append((j, math.hypot(dx, dy)))
        block.extend(pack("<H", len(links)))
        for j, distance in links:
            block.extend(pack("<Hf", j, distance))
    # Two visibility triangles. Every pair in this open floor has LOS.
    # V7 high-bit tokens copy literal bytes. Low-bit tokens prefix zeros.
    pairs = len(nodes) * (len(nodes) - 1)
    vis = ((1 << pairs) - 1).to_bytes((pairs + 7) // 8, "little")
    for start in range(0, len(vis), 127):
        piece = vis[start:start + 127]
        block.append(255 - len(piece))
        block.extend(piece)
    return block


def build():
    m = arena()
    ents = [entity("worldspawn", message="Actor Benchmark", ambient="65", gridsize="128 128 256"),
            entity("info_player_start", origin=f"{PLAYER[0] * PITCH} {PLAYER[1] * PITCH} 24",
                   angles="0 0 0")]
    nodes = arena_nodes()
    ents.extend(node.text() for node in nodes)
    # Deferred spawners never occupy live Actor slots. Alternate sides,
    # then radiate away from the centre for the smaller samples.
    for i in range(MAX_ACTORS):
        row = i // 2
        y = (row // 2 * 2 + 1) * (PITCH // 2) * (1 if row % 2 else -1)
        x = PITCH * (4 if i % 2 else -4)
        args = dict(spawnflags=1, origin=f"{x} {y} 24", angles="0 180 0" if x > 0 else "0 0 0")
        ents.append(entity("actor_ally_airborne_garand_82nd", targetname="ab_ally",
                           model="xmodel/Airborne", export=i + 1, **args))
        ents.append(entity("actor_axis_wehrmacht_soldier_kar98k", targetname="ab_axis",
                           model="xmodel/character_german_WehrmactB", export=i + 33, **args))
    m.parts[29].extend("".join(ents).encode("ascii") + b"\0")
    m.parts[31].extend(navigation([nodes[i].point for i in physical_order(nodes)]))
    return m.serialize()


def install(main):
    maps = main / "maps"
    maps.mkdir(parents=True, exist_ok=True)
    for suffix, data in [("bsp", build()), ("gsc", (HERE / "actor_benchmark.gsc").read_bytes().replace(b"\r\n", b"\n"))]:
        path = maps / ("actor_benchmark." + suffix)
        path.write_bytes(data)
        print(path, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="output main directory")
    install(parser.parse_args().out)

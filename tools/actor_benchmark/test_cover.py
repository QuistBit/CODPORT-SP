"""Check both cover orders against the generated BSP. No game installation is needed."""
from pathlib import Path
import re
from struct import unpack_from
import unittest

import build


def arena():
    data = build.build()
    if data[:8] != b"IBSP\x3b\x00\x00\x00":
        raise ValueError("unexpected benchmark BSP")

    def lump(index):
        size, start = unpack_from("<II", data, 8 + index * 8)
        return data[start:start + size]

    records = [dict(re.findall(r'"([^"]+)" "([^"]*)"', row))
               for row in re.findall(r"\{([^{}]*)\}", lump(29).decode("ascii"))]
    nodes = [row for row in records if row["classname"] in build.NODE_TYPES]
    physical = [nodes[i] for i in build.physical_order(build.arena_nodes())]
    paths = lump(31)
    version, count = unpack_from("<IH", paths)
    if version != 7 or count != len(physical):
        raise ValueError("unexpected navigation graph")
    links, pos = [], 6
    for _ in physical:
        degree, = unpack_from("<H", paths, pos)
        pos += 2
        links.append(dict(unpack_from("<Hf", paths, pos + j * 6) for j in range(degree)))
        pos += 6 * degree
    return records, physical, links


def point(row):
    return tuple(map(float, row["origin"].split()))


def eligible(nodes, goal, radius):
    result = []
    for i, row in enumerate(nodes):
        if row["classname"] != "node_cover_crouch":
            continue
        x, y, z = (p - q for p, q in zip(point(row), goal))
        if x*x + y*y <= radius*radius and z*z <= 6400:
            result.append(i)
    return result


class CoverOrders(unittest.TestCase):
    def test_contact_pairs(self):
        script = Path(__file__).with_name("actor_benchmark.gsc").read_text(encoding="utf-8")
        self.assertIn("if (contact && i % 2 == 0)\n            first = actor;", script)
        self.assertIn("if (contact && i % 2 == 1 && isdefined(first))\n"
                      "                first thread observe(actor);", script)
        observation = script.split("observe(peer)", 1)[1].split("action(mode, slot)", 1)[0]
        self.assertIn("wait 0.5;", observation)
        self.assertIn("if (isdefined(peer) && isalive(peer))", observation)
        self.assertIn("seen = self cansee(peer);", observation)
        self.assertIn('if (seen)\n            setcvar("ab_contact", "1");', observation)
        self.assertEqual(script.count('setcvar("ab_contact", "1");'), 1)
        self.assertEqual(script.count('setcvar("ab_contact", "0");'), 1)
        for size in range(33):
            pairs = []
            for slot in range(size):
                if slot % 2 == 0:
                    first = slot
                else:
                    pairs.append((first, slot))
            self.assertEqual(pairs, list(zip(range(0, size, 2), range(1, size, 2))))

    def test_orders(self):
        script = Path(__file__).with_name("actor_benchmark.gsc").read_text(encoding="utf-8")
        self.assertIn('if (mode == "cover" && n == 2)', script)
        self.assertIn("actor = axis[28] dospawn();", script)
        self.assertIn("actor = allies[9] dospawn();", script)
        script = script.split('if (mode == "cover")', 1)[1].split("\n    }", 1)[0]
        self.assertIn('duel = getcvarint("ab_count") == 2;', script)
        self.assertIn("if (duel && slot == 1)", script)
        self.assertIn("if (duel && slot == 0)", script)
        self.assertIn("if (self.origin[0] < 0)", script)
        self.assertIn("if (firstGoal[1] < 0)", script)
        self.assertIn('if (slot > 1 || getcvarint("ab_count") == 1)', script)
        self.assertIn('while (distancesquared(self.origin, firstGoal) >= 9)', script)
        self.assertEqual(script.count('self waittill("goal");'), 2)
        self.assertLess(script.index("self.script_radius"), script.index("self setgoalpos(firstGoal)"))
        self.assertNotIn("self.goalradius", script)
        self.assertLess(script.index("wait 2.5;"), script.index("self setgoalpos(firstGoal +"))
        radius = int(re.search(r"self\.script_radius\s*=\s*(\d+);", script)[1])
        self.assertEqual(radius, 4)
        offsets = re.findall(r"(?:self\.origin|firstGoal) ([+-]) \((\d+),(\d+),(\d+)\)", script)
        self.assertEqual(offsets, [("+", "160", "0", "0"), ("-", "160", "0", "0"),
                                   ("+", "0", "80", "0"), ("-", "0", "80", "0"),
                                   ("-", "0", "80", "0"), ("+", "0", "80", "0"),
                                   ("-", "0", "160", "0"), ("+", "0", "160", "0")])
        records, nodes, links = arena()
        teams = [[point(row) for row in records if row.get("targetname") == name]
                 for name in ("ab_axis", "ab_ally")]
        self.assertEqual(list(map(len, teams)), [build.MAX_ACTORS] * 2)
        for count in range(build.MAX_ACTORS + 1):
            with self.subTest(count=count):
                first, second = [], []
                for slot in range(count):
                    if count == 2:
                        side = -1 if slot == 0 else 1
                        x, y, z = teams[slot][(28, 9)[slot]]
                        self.assertEqual((x, y), (side * 640, side * 400 - 800))
                        a = (side * 480, side * 320 - 800, z)
                    else:
                        x, y, z = teams[slot % 2][slot]
                        a = (x + (160 if x < 0 else -160), y + (-80 if y < 0 else 80), z)
                    candidates = eligible(nodes, a, radius)
                    self.assertEqual(len(candidates), 1)
                    ident = candidates[0]
                    self.assertEqual(point(nodes[ident]), a)
                    first.append(ident)
                    if slot > 1 or count == 1:
                        continue
                    b = (a[0], a[1] + (-160 if count == 2 and slot == 1 else 160), a[2])
                    self.assertEqual(b[1], side * 160 - 800 if count == 2 else 0)
                    if count == 2:
                        # The pair is symmetric around (0, -800). Keep each
                        # opponent inside the +/-45 degree arc and closer
                        # than the player at the start and at both orders.
                        player = point(next(r for r in records if r["classname"] == "info_player_start"))
                        poses = ((x, y, z), a, b)
                        for px, py, _ in poses:
                            player_sq = (px - player[0])**2 + (py - player[1])**2
                            for qx, qy, _ in poses:
                                dx, dy = px + qx, py + qy + 1600
                                self.assertLess(abs(dy), abs(dx))
                                self.assertLess(dx*dx + dy*dy, player_sq)
                    dest = eligible(nodes, b, radius)
                    self.assertEqual(len(dest), 1)
                    other = dest[0]
                    self.assertEqual(point(nodes[other]), b)
                    self.assertEqual(links[ident].get(other), 160)
                    self.assertEqual(links[other].get(ident), 160)
                    # The prior claim must fall outside the new order. The
                    # default spawn radius of 512 would retain it.
                    self.assertNotIn(ident, dest)
                    self.assertIn(ident, eligible(nodes, b, 512))
                    second.append(other)
                self.assertEqual(len(set(first)), count)
                self.assertEqual(len(second), 2 if count >= 2 else 0)
                self.assertEqual(len(set(second)), len(second))
                self.assertTrue(set(first).isdisjoint(second))
        # A radius-four goal can already notify on this last approach.
        # The script must continue waiting outside the open 3D sphere.
        self.assertLess(3.5**2, radius**2)
        self.assertGreaterEqual(3.5**2, 9)


if __name__ == "__main__":
    unittest.main()

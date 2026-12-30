"""Independent structural checks for the range. Not a visual verdict."""
import importlib.util
import struct
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("build_map", Path(__file__).parents[1] / "build_map.py")
build_map = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_map)


class MapTests(unittest.TestCase):
    def setUp(self):
        self.data = build_map.Range().world().serialize()
        self.lumps = []
        end = 272
        for n in range(33):
            size, start = struct.unpack_from("<II", self.data, 8 + n * 8)
            self.assertGreaterEqual(start, end)
            self.assertEqual(start % 4, 0)
            end = start + size
            self.assertLessEqual(end, len(self.data))
            self.lumps.append(self.data[start:end])

    def records(self, lump, fmt):
        return list(struct.iter_unpack("<" + fmt, self.lumps[lump]))

    def test_world_and_inline(self):
        self.assertEqual(self.data[:8], b"IBSP;\0\0\0")
        self.assertEqual(self.data, build_map.Range().world().serialize())
        self.assertEqual(len(self.lumps[1]), 512 * 512 * 3)
        world, inline = self.records(27, "6f6I")
        self.assertEqual(world[:6], build_map.WORLD)
        self.assertEqual(inline[6], world[7])
        self.assertEqual(inline[7], 6)
        self.assertEqual(inline[10], world[11])
        self.assertEqual(inline[11], 1)
        self.assertEqual(world[7] + 6, len(self.lumps[6]) // 16)
        self.assertEqual(len(self.lumps[4]) // 4, world[11] + 1)
        self.assertEqual(self.lumps[29].count(b'"misc_model"'), 6)
        self.assertEqual(self.lumps[29].count(b'"info_player_start"'), 1)
        self.assertTrue(self.lumps[29].endswith(b"\0"))

    def test_clockwise_faces(self):
        vertices = self.records(7, "10f4B")
        mesh = [r[0] for r in self.records(8, "H")]
        materials = self.records(0, "64sII")
        for m, lm, a, n, k, b in self.records(6, "HhIHHI"):
            self.assertLess(m, len(materials))
            self.assertIn(lm, (-1, 0))
            self.assertEqual((n, k), (4, 6))
            for j in (0, 3):
                idx = mesh[b + j:b + j + 3]
                self.assertLess(max(idx), n)
                p, q, r = (vertices[a + i] for i in idx)
                u, v = ([p2[i] - p[i] for i in range(3)] for p2 in (q, r))
                self.assertLess(sum((u[i-2] * v[i-1] - u[i-1] * v[i-2]) * p[7+i]
                                    for i in range(3)), 0)

    def test_visibility_and_floor(self):
        self.assertEqual(self.records(28, "2i2B"), [(2, 1, 3, 3)])
        leaves = self.records(21, "9i")
        self.assertEqual([leaf[0] for leaf in leaves], [0, 1])
        self.assertEqual(self.records(20, "9i")[0][:3], (0, -1, -2))
        for leaf in leaves:
            self.assertEqual(leaf[5], len(self.lumps[22]) // 4)
            self.assertEqual(leaf[6], 0)
        floor = [d for d, material in self.records(3, "fI")[:6]]
        self.assertEqual(floor[-2:], [-64, 0])
        self.assertEqual(self.records(4, "HH")[0], (6, 0))
        self.assertTrue(self.records(0, "64sII")[0][2] & 1)


if __name__ == "__main__":
    unittest.main()

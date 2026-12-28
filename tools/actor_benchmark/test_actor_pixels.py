#!/usr/bin/env python3
"""Reject incompatible reads and keep differences outside the fixed window."""
from copy import deepcopy
from unittest.mock import patch
from pathlib import Path
import struct
import tempfile
import unittest

import actor_pixels as tool


def sample():
    rows = [dict(index=i, request=f, tick=t, pixels=tool.sha(bytes([i])))
            for i, (f, t) in enumerate(tool.FRAMES)]
    return dict(schema="actor-pixels-v1", frames=rows, wave=tool.sequence(rows[tool.START:]),
                files={tool.GAME: "a"*64}, conditions=dict(count=4, owners=[203]))


class PixelPairTests(unittest.TestCase):
    def test_strict_readback(self):
        raw = struct.pack("<BBB9xHHBB", 0, 0, 2, 2, 1, 24, 0) + b"abcdef"
        self.assertEqual(tool.pixels(raw, (2, 1))[0], tool.sha(b"abcdef"))
        for bad in (raw[:-1], raw + b"x", raw[:17]+b" "+raw[18:], b"\1"+raw[1:]):
            with self.assertRaises(ValueError):
                tool.pixels(bad, (2, 1))

    def test_receipt(self):
        run = sample()
        with patch.object(tool, "inspect", return_value=run), patch.object(tool, "read", return_value=sample()):
            self.assertEqual(tool.confirm(Path("local"), 4), run)
            run["frames"][0]["pixels"] = "0"*64
            with self.assertRaisesRegex(ValueError, "receipt"):
                tool.confirm(Path("local"), 4)

    def test_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp).resolve()
            (d/"screenshots").mkdir()
            (d/"screenshots/shot0002.tga").touch()
            with self.assertRaisesRegex(ValueError, "misnumbered"):
                tool.image_rows(d, tool.FRAMES)

    def test_whole_window(self):
        left = sample()
        right = deepcopy(left)
        self.assertEqual(len(tool.FRAMES), 220)
        self.assertEqual(tool.FRAMES[122], [126, 4100])
        self.assertEqual(tool.START, 120)
        for i in [0, 119, 120, 122, 219]:
            right["frames"][i]["pixels"] = "0"*64
        with self.assertRaisesRegex(ValueError, "signature"):
            tool.compare(left, right)
        right["wave"] = tool.sequence(right["frames"][120:])
        pair = tool.compare(left, right)
        self.assertEqual(pair["changed_before"], [0, 119])
        self.assertEqual(pair["changed_wave"], [120, 122, 219])

    def test_order_and_ownership(self):
        left = sample()
        for field in ("index", "request", "tick"):
            right = deepcopy(left)
            right["frames"][2][field] += 1
            with self.assertRaisesRegex(ValueError, "sequence"):
                tool.compare(left, right)
        right = deepcopy(left)
        right["files"][tool.GAME] = "b"*64
        with self.assertRaisesRegex(ValueError, "GAME"):
            tool.compare(left, right)
        self.assertFalse(tool.compare(left, right, True)["game_identical"])
        right["conditions"]["owners"][0] += 1
        with self.assertRaisesRegex(ValueError, "inputs"):
            tool.compare(left, right, True)


if __name__ == "__main__":
    unittest.main()

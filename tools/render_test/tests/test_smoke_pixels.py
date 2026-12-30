"""Small synthetic BGR buffers. No engine, installed resources or image libraries."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import math
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smoke_pixels as pixels


def tga(width, height, data, *, bits=24, top=True, label=b""):
    """Build raw test data in the engine's BGR ordering."""
    header = struct.pack("<BBB9xHHBB", len(label), 0, 2, width, height, bits, 32 if top else 0)
    rows = [data[i:i+3*width] for i in range(0, len(data), 3*width)]
    packed = b"".join(rows if top else reversed(rows))
    if bits == 32:
        # Deliberately unrelated alpha, which must not influence the estimate.
        packed = b"".join(packed[i:i+3] + bytes([i % 256]) for i in range(0, len(packed), 3))
    return header + label + packed


def sample(shape, opacity=.75, angle=0, offset=0):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    frames = [bytearray() for _ in range(4)]
    for y in range(72):
        for x in range(72):
            dx, dy = x-35.5-offset, y-35.5
            u, v = (dx*c+dy*s)/18, (-dx*s+dy*c)/18
            a = opacity * (max(0, 1-u*u-v*v) if shape == "cloud" else int(max(abs(u), abs(v)) <= 1))
            for k, base in enumerate(((20, 25, 30), (220, 185, 160))):
                frames[k].extend(base)
                frames[k+2].extend(round(b*(1-a)+colour*a) for b, colour in zip(base, (65, 80, 54)))
    return frames


class SmokeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def capture(self, name, data):
        path = self.root/name
        path.write_bytes(data)
        return path

    def plates(self, frames):
        paths = []
        for i, buf in enumerate(frames):
            data = tga(72, 72, buf, top=i%2 == 0, bits=32 if i%3 == 0 else 24)
            paths.append(self.capture(f"plate{i}.tga", data))
        return paths

    def measure(self, *args, **kwargs):
        paths = self.plates(sample(*args, **kwargs))
        return pixels.analyze(paths[:2], paths[2:])

    def test_decode_origin_depth_label_and_roi(self):
        for top in (False, True):
            for depth in (24, 32):
                data = tga(2, 2, b"abcdefghijkl", bits=depth, top=top, label=b"123")
                path = self.capture("sample.TGA", data)
                self.assertEqual(pixels.read_tga(path)[0], b"abcdefghijkl")
                self.assertEqual(pixels.read_tga(path, (1, 1, 1, 1))[0], b"jkl")
                with self.assertRaises(ValueError):
                    pixels.read_tga(path, (1, 0, 2, 1))
                for bad in (data[:-1], data+b"x", data[:2]+b"\x0a"+data[3:],
                            data[:17]+b"\x10"+data[18:], data[:17]+b"\x05"+data[18:]):
                    with self.assertRaises(ValueError):
                        pixels.read_tga(self.capture("bad.tga", bad))

    def test_gradient_and_opaque_or_uniform_squares(self):
        cloud = self.measure("cloud")
        self.assertEqual(cloud["signal"], "graded-alpha")
        self.assertLess(abs(cloud["alpha"]["p99"]-.75), .03)
        self.assertGreater(cloud["semi"], 700)
        self.assertEqual(cloud["opaque"], 0)
        self.assertEqual(cloud["unchecked_repeats"], ["empty", "smoke"])
        self.assertEqual(cloud["status"], "NOT_TESTED")
        for angle in (0, 24, 45, 68):
            square = self.measure("square", 1, angle)
            self.assertEqual(square["signal"], "possible-opaque-square", square)
            self.assertGreater(square["opaque"], 1200)
            self.assertEqual(square["status"], "NOT_TESTED")
        uniform = self.measure("square", .6, 31)
        self.assertAlmostEqual(uniform["alpha"]["mean"], .6, delta=.005)
        self.assertEqual(uniform["signal"], "possible-filled-quad")
        self.assertEqual(uniform["opaque"], 0)

    def test_rotated_rectangle_extends_beyond_its_painted_corners(self):
        # The visible octagon ends several pixels short of all four corners
        # of its 45-degree rectangle. All those corners are measured background.
        w = h = 132
        mask = bytearray([1])*w*h
        for y in range(h):
            for x in range(w):
                u, v = abs(x+y-131), abs(x-y)
                if max(u, v) <= 48 and u+v <= 71:
                    mask[y*w+x] = 2
        n = mask.count(2)
        box = pixels._footprint(mask, w, h, n)
        self.assertAlmostEqual(box["angle_deg"], 45, delta=1)
        self.assertGreater(box["coverage"], .99)
        self.assertGreater(min(box["corner_pixels"]), .037*math.prod(box["sides"]))
        # The 20% bins include triangular painted sections occupying about
        # (71-2*29)^2 / (2*19^2) of each corner.
        for value in box["corner_occupancy"]:
            self.assertAlmostEqual(value, 13**2/(2*19**2), delta=.025)
        # Keep the identical painted support, but remove the actual controls
        # from those outer corners. Missing coverage must now be observable.
        for p in range(len(mask)):
            y, x = divmod(p, w)
            if mask[p] == 1 and (min(x, y) < 30 or max(x, y) > 101):
                mask[p] = 0
        partial = pixels._footprint(mask, w, h, n)
        self.assertLess(partial["coverage"], .93)
        self.assertLess(partial["clear_ring"], .8)

    def test_straight_cut_inside_complete_background(self):
        frames = sample("cloud", .25)
        split = 36*72*3
        for k in (0, 1):
            frames[k+2][:split] = frames[k][:split]
        p = self.plates(frames)
        result = pixels.analyze(p[:2], p[2:], roi=(4, 6, 64, 60))
        self.assertEqual(result["signal"], "inconclusive")
        self.assertIn("possible-straight-cut", result["flags"])
        edge = result["footprint"]["edge"]
        self.assertEqual((edge["side"], edge["position"]), ("top", 36))
        self.assertGreater(edge["fraction"], .85)
        self.assertEqual(result["opaque"], 0)

    def test_invalid_controls_or_missing_signal(self):
        self.assertEqual(self.measure("square", 1, 20, 20)["signal"], "inconclusive")
        self.assertIn("insufficient-alpha-signal", self.measure("cloud", 0)["flags"])
        frames = sample("cloud")
        paths = self.plates(frames)
        swapped = pixels.analyze(paths[1::-1], paths[3:1:-1])
        self.assertIn("background-order", swapped["flags"])
        self.assertEqual(swapped["signal"], "inconclusive")
        frames[1] = frames[0]
        paths = self.plates(frames)
        self.assertIn("no-stable-contrast", pixels.analyze(paths[:2], paths[2:])["flags"])

    def test_reject_inconsistent_channels_and_impossible_source(self):
        frames = sample("cloud")
        frames[3][0::3] = bytes([80])*72**2
        paths = self.plates(frames)
        result = pixels.analyze(paths[:2], paths[2:])
        self.assertIn("inconsistent-compositing", result["flags"])
        self.assertGreater(result["rejected"], 3000)
        # Identical increases on both plates give unit transmission but would
        # require a positive source contribution at zero opacity.
        frames = [bytes([v])*72**2*3 for v in (30, 190, 50, 210)]
        paths = self.plates(frames)
        impossible = pixels.analyze(paths[:2], paths[2:])
        self.assertEqual(impossible["rejected"], 72**2)
        self.assertEqual(impossible["signal"], "inconclusive")
        # Reversed foreground contrast exceeding code noise is not opacity.
        paths = self.plates([bytes([v])*72**2*3 for v in (20, 220, 106, 94)])
        reversed_fg = pixels.analyze(paths[:2], paths[2:])
        self.assertEqual(reversed_fg["rejected"], 72**2)

    def test_drift_in_either_repeat_prevents_interpretation(self):
        originals = sample("cloud")
        for index in (0, 3):
            repeat = [bytearray(buf) for buf in originals]
            repeat[index][0] += 3
            p = self.plates(originals+repeat)
            result = pixels.analyze(p[:2], p[2:4], repeat_empty=p[4:6], repeat_smoke=p[6:])
            self.assertIn("repeat-drift", result["flags"])
            self.assertEqual(result["unchecked_repeats"], [])
            self.assertEqual(result["signal"], "inconclusive")

    def test_independent_inputs_and_resolution(self):
        p = self.plates(sample("cloud"))
        with self.assertRaises(ValueError):
            pixels.analyze(p[:2], p[2:], repeat_empty=p[:2])
        bad = self.capture("small.tga", tga(1, 1, b"123"))
        with self.assertRaises(ValueError):
            pixels.analyze(p[:2], [p[2], bad], roi=(0, 0, 1, 1))

    def test_cli_json_and_no_overwrite(self):
        paths = [str(x) for x in self.plates(sample("cloud")*2)]
        args = ["--empty", *paths[:2], "--smoke", *paths[2:4], "--repeat-empty", *paths[4:6],
                "--repeat-smoke", *paths[6:], "--roi", "4", "4", "64", "64"]
        stream = io.StringIO()
        with redirect_stdout(stream):
            self.assertEqual(pixels.main(args), 0)
        result = json.loads(stream.getvalue())
        self.assertEqual(result["schema"], "render_test_smoke_pixels_v1")
        self.assertEqual(result["status"], "NOT_TESTED")
        self.assertEqual(result["roi"], [4, 4, 64, 64])
        self.assertEqual(result["repeats"]["smoke"]["dark"]["maximum"], 0)
        self.assertEqual(result["signal"], "graded-alpha")
        self.assertEqual(len(result["inputs"]["smoke"]["light"]["sha256"]), 64)
        out = self.root/"report.json"
        self.assertEqual(pixels.main([*args, "--out", str(out)]), 0)
        before = out.read_bytes()
        self.assertEqual(json.loads(before), result)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(pixels.main([*args, "--out", str(out)]), 1)
        self.assertEqual(out.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

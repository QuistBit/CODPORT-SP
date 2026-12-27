#!/usr/bin/env python3
"""Build a self-contained IBSP 59 test range. No input from any retail map."""
import argparse
import hashlib
from pathlib import Path
from struct import pack

# Only references. Textures are resolved by the original game's search path.
MATERIALS = (
    ("textures/denmark/ground/concrete@flat1", 0x500000, 1),
    ("textures/global_use/concrete@sidewalk_base", 0x500000, 1),
    ("textures/industrial/metal@blackbeam1a", 0xd00000, 1),
    ("textures/normandy/walls/concrete@dirtywhite_wallwthrd", 0x500000, 1),
    ("textures/sky/training", 0x434, 2049),
)
EXTENT = 3072
WORLD = (-EXTENT, -EXTENT, -64, EXTENT, EXTENT, 2048)
# Stencilled signs are geometry in the world. The overlay can be hidden.
LETTERS = ("25575", "65656", "34443", "65556", "74647",
           "74644", "34553", "55755", "72227")


class Range:
    def __init__(self):
        self.parts = [bytearray() for _ in range(33)]
        for name, flags, contents in MATERIALS:
            self.add(0, "64sII", name.encode("ascii"), flags, contents)
        self.add(2, "4f", 1, 0, 0, 0)
        self.add(2, "4f", -1, 0, 0, 0)
        self.first = (0, 0)

    def add(self, part, fmt, *values):
        self.parts[part].extend(pack("<" + fmt, *values))

    def face(self, lo, hi, axis, sign, material, *, inside=False, tile=128, light=0):
        """An axial quad with clockwise front winding and local mesh indices."""
        a, b = (axis + 1) % 3, (axis + 2) % 3
        facing = -sign if inside else sign
        n = [0, 0, 0]
        n[axis] = facing
        start = len(self.parts[7]) // 44
        index = len(self.parts[8]) // 2
        self.add(6, "HhIHHI", material, light, start, 4, 6, index)
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            xyz = list(lo)
            xyz[axis] = hi[axis] if sign > 0 else lo[axis]
            xyz[a] = hi[a] if u else lo[a]
            xyz[b] = hi[b] if v else lo[b]
            lm = (.08 + .84 * u, .06 + .35 * v)
            if axis == 2 and lo[0] >= 1024 and hi[1] <= -1024:
                lm = (.08 + .84 * u, .6 + .3 * v)
            self.add(7, "10f4B", *xyz, xyz[a] / tile, -xyz[b] / tile, *lm,
                     *n, 255, 255, 255, 255)
        self.add(8, "6H", *( (0, 2, 1, 0, 3, 2) if facing > 0 else (0, 1, 2, 0, 2, 3) ))

    def box(self, lo, hi, material, *, solid=True, visible=True):
        if solid:
            for a, b in zip(lo, hi):
                self.add(3, "fI", a, material)
                self.add(3, "fI", b, material)
            self.add(4, "HH", 6, material)
        if visible:
            for axis in range(3):
                for sign in (-1, 1):
                    self.face(lo, hi, axis, sign, material)

    def end_model(self, bounds):
        first, brush = self.first
        end, last = len(self.parts[6]) // 16, len(self.parts[4]) // 4
        self.add(27, "6f6I", *bounds, first, end - first, 0, 0, brush, last - brush)
        self.first = end, last

    def sign(self, x, y, letter):
        self.box((x, y - 53, 0), (x + 8, y + 53, 152), 2)
        for j, mask in enumerate(LETTERS[letter]):
            for k in range(3):
                if int(mask) & (4 >> k):
                    r, z = y + 27 - k * 18, 123 - j * 18
                    self.face((x - .5, r - 18, z - 18), (x, r, z), 0, -1, 3)

    def world(self, include_demo=True):
        # One real RGB lightmap. The I pad samples the lower half, a ramp.
        self.parts[1].extend(bytes((110, 117, 124)) * (512 * 256))
        ramp = b"".join(bytes((v,) * 3) for v in (16 + 207 * i // 511 for i in range(512)))
        self.parts[1].extend(ramp * 256)
        e = EXTENT
        self.box((-e, -e, -64), (e, e, 0), 0, visible=False)
        for axis in range(2):
            for sign in (-1, 1):
                lo, hi = [-e, -e, 0], [e, e, 128]
                if sign < 0:
                    hi[axis] = -e + 16
                else:
                    lo[axis] = e - 16
                self.box(lo, hi, 1)
                self.face(WORLD[:3], WORLD[3:], axis, sign, 4, inside=True, light=-1)
        self.face(WORLD[:3], WORLD[3:], 2, 1, 4, inside=True, light=-1)
        for letter in range(9):
            x, y = 2048 * (letter // 3 - 1), 2048 * (1 - letter % 3)
            self.face((x - 1024, y - 1024, 0), (x + 1024, y + 1024, 0),
                      2, 1, letter % 2, tile=192)
            self.sign(x - 64, y + 726, letter)
            for s in (-1, 1):
                self.face((x - 1000, y + s*980 - 5, .15), (x + 1000, y + s*980 + 5, .15), 2, 1, 2)
                self.face((x + s*980 - 5, y - 975, .15), (x + s*980 + 5, y + 975, .15), 2, 1, 2)
        # G: paired backgrounds for the same effect. I: baffles for occlusion.
        self.box((2290, 1460, 0), (2300, 2048, 320), 3)
        self.box((2290, 2048, 0), (2300, 2636, 320), 2)
        self.box((1960, -2370, 0), (1976, -2280, 112), 2)
        self.box((2310, -1820, 0), (2326, -1730, 168), 3)
        self.end_model(WORLD)
        soups, brushes = self.first
        # Both halves of this open room see one another. Keep two real PVS rows.
        self.add(20, "9i", 0, -1, -2, *WORLD)
        for i in range(brushes):
            self.add(22, "I", i)
        self.add(9, "6f2i", *WORLD, 0, soups)
        self.add(10, "I", 0)
        self.add(17, "6f7i", *WORLD, 0, 0, 0, 0, 1, 0, 0)
        for cluster in range(2):
            self.add(21, "9i", cluster, 0, 0, 0, 0, brushes, 0, 0, 0)
        self.add(28, "2i2B", 2, 1, 3, 3)
        # Local geometry, with real brush collision, supplied to GAME as *1.
        inline = (-42, -42, 0, 42, 42, 84)
        self.box(inline[:3], inline[3:], 1)
        self.end_model(inline)
        self.parts[29].extend(b'{\n"classname" "worldspawn"\n"message" "Render Test"\n'
                              b'"ambient" "65"\n"gridsize" "128 128 256"\n}\n'
                              b'{\n"classname" "info_player_start"\n"origin" "-728 0 24"\n'
                              b'"angles" "0 0 0"\n}\n\0')
        if not include_demo:
            return self
        # World-authored XModels use the renderer's native misc_model loader.
        for model, x, y, angle in (
            ("tree_pine_mid", -1740, 2620, 12), ("sandbags_long", -1700, 2380, 0),
            ("barrel_black1", -1680, 2240, 22), ("crate_misc1", -1670, 2160, 15),
            ("chair_office", -1690, 2000, 165), ("parachute_flat_a", -1420, 1450, 20),
        ):
            self.parts[29][-1:] = (
                '{\n"classname" "misc_model"\n"model" "xmodel/%s"\n'
                '"origin" "%d %d 0"\n"angle" "%d"\n}\n\0' % (model, x, y, angle)
            ).encode("ascii")
        return self

    def serialize(self):
        header = bytearray(b"IBSP" + pack("<I", 59))
        body = bytearray()
        for part in self.parts:
            header.extend(pack("<II", len(part), 272 + len(body)))
            body.extend(part)
            body.extend(bytes(-len(body) % 4))
        return bytes(header + body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directory to receive maps/render_test.bsp")
    path = parser.parse_args().out / "maps" / "render_test.bsp"
    data = Range().world().serialize()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(path, len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()

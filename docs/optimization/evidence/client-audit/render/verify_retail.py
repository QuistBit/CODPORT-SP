"""Verify retail ENGINE slices, surface-dispatch entries and Training XModel LODs."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
from zipfile import ZipFile


ENGINE_SHA = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
SLICES = (
    (0x47FEC0, 0x47FF93, "10fb3dfb7531fc96c7d086072ad8559728ca961d53d7732807fe95170b79814a"),
    (0x480532, 0x480585, "94bd63a9b4cef34f826b131d742bd677f0cae873262151dfbfb53b372b1b1c25"),
    (0x4D8910, 0x4D8A1A, "415f0d79e2daebb61dae30b85bdaa62d27c45c2e3613f3df547d6e2e026555cb"),
    (0x4D8E44, 0x4D8ECD, "11fa4f4c77e5a40db16857d1fa46b080357b4ff51416042316911ca119f18572"),
    (0x506980, 0x506A29, "5fe24cb7e3ecbb527b94cacf74c873983b4c2cab97a17a54d8b1c0bc80f519c2"),
    (0x480DD0, 0x480E3D, "462fdbac50a6e6d56bb303cdef362400f1d7ada0f0105a669f91ad7430af00cc"),
    (0x506070, 0x506189, "9737696371187f3f723a32c7289e2396de26e12426a6e5fa7679be1287441ca1"),
    (0x507D20, 0x507EF8, "17c0caf272cde165af83eadedf522b50c2f5c760667a4b49acb6114bac1741c6"),
    (0x4CC6E7, 0x4CC6F3, "85fd5a95ca35f3df460b7412e0a11ab50b655de20f8ad1c21a27c28a989f6003"),
    (0x4F2A71, 0x4F2AB6, "6c576767955332fac6b6d84e44c1396387e4640ad6f6756a64f4c40c5e823c27"),
)
MODELS = {
    "character_elder": "eed95268c8e83461dea066fa120483b2f42dd5ee0d66364da0ba40492f576389",
    "head_elder": "c4f2f112aeb0c65494508685831ce7cb8ce06530ef52b7bdc05213d1435e634a",
    "character_foley": "dee958f4a1c218d66e3d4156f78182484df50bc65af7a9978d29f17bbe3e3c70",
    "head_foley": "0e40c53648525a5cace5992d4b503b799c23eef48b4e59d8a808342d5932652d",
}
EXPECTED = {
    "Elder1": (1503, 1940, 2245), "Foley1": (1568, 2012, 2360),
    "USAirborneA_LOD11": (514, 548, 813), "USAirborneA_LOD21": (260, 172, 423),
    "FoleyHead1": (616, 992, 922), "ElderHead1": (616, 992, 922),
    "foley_head_med0": (136, 218, 136), "elder_head_med0": (136, 218, 136),
    "lowpoly0": (66, 40, 66),
}


def check(condition, description):
    if not condition:
        raise ValueError(description)


def mesh_counts(data):
    version, surfaces = struct.unpack_from("<HH", data)
    check(version == 14, "mesh version")
    offset = 4
    vertices = triangles = influences = 0
    for _ in range(surfaces):
        _, count, faces, _, bone = struct.unpack_from("<B4H", data, offset)
        offset += 9
        vertices += count
        triangles += faces
        influences += count
        weighted = bone == 65535
        if weighted:
            expected_extra, expected_single = struct.unpack_from("<HH", data, offset)
            offset += 4
        seen = 0
        while seen < faces:
            length = data[offset]
            check(length >= 3, "triangle strip length")
            strip = struct.unpack_from(f"<{length}H", data, offset + 1)
            offset += 1 + 2 * length
            check(max(strip) < count, "vertex index")
            seen += sum(a != b and b != c and a != c
                        for a, b, c in zip(strip, strip[1:], strip[2:]))
        check(seen == faces, "triangle strip count")
        if not weighted:
            offset += 32 * count
            continue
        extra = single = 0
        for _ in range(count):
            additional = struct.unpack_from("<H", data, offset + 20)[0]
            offset += 36 + (4 if additional else 0)
            extra += additional
            single += additional == 0
        check((extra, single) == (expected_extra, expected_single), "influence records")
        offset += 18 * extra
        influences += extra
    check(offset == len(data), "mesh boundary")
    return vertices, triangles, influences


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("engine", type=Path, help="flat ENGINE-final-fixups.bin, VA base 0x400000")
    arg.add_argument("pak", type=Path, help="retail Main/pak0.pk3")
    args = arg.parse_args()
    image = args.engine.read_bytes()
    check(sha256(image).hexdigest() == ENGINE_SHA, "ENGINE SHA-256")
    for start, end, digest in SLICES:
        check(sha256(image[start - 0x400000:end - 0x400000]).hexdigest() == digest, hex(start))
    table = struct.unpack_from("<7I", image, 0x564280 - 0x400000)
    check(table == (0x506FE0, 0x5070E0, 0x507230, 0x5074C0, 0x507920, 0x507B80, 0x507D20),
          "XModel backend dispatch entries 4..10")
    visited = set()
    with ZipFile(args.pak) as pak:
        names = {name.casefold(): name for name in pak.namelist()}
        for model, digest in MODELS.items():
            data = pak.read(names["xmodel/" + model])
            check(sha256(data).hexdigest() == digest, model)
            check(struct.unpack_from("<H", data)[0] == 14, "XModel version")
            bounds = struct.unpack_from("<6f", data, 2)
            print(model, "bounds", bounds)
            offset = 26
            for lod in range(3):
                distance = struct.unpack_from("<f", data, offset)[0]
                end = data.index(0, offset + 4)
                name = data[offset + 4:end].decode("ascii")
                offset = end + 1
                counts = mesh_counts(pak.read(names["xmodelsurfs/" + name.casefold()]))
                check(counts == EXPECTED[name], name)
                visited.add(name)
                print(" ", lod, distance, name, *counts)
    check(visited == set(EXPECTED), "expected mesh coverage")
    print("Verified ENGINE, 10 code slices, 7 dispatch entries, 4 models and 9 meshes.")


if __name__ == "__main__":
    main()

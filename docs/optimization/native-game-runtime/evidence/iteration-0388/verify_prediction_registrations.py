"""Read the consecutive prediction method registrations in the known original GAME."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

GAME_SHA256 = "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"
FIRST_REGISTRATION = 0x20089690
METHODS = (
    ("beginprediction", 0x200690F0),
    ("endprediction", 0x20069340),
    ("lerpposition", 0x20069590),
    ("predictoriginandangles", 0x200696E0),
    ("predictanim", 0x200697A0),
    ("gethitenttype", 0x20069870),
    ("gethityaw", 0x200698B0),
    ("getgroundenttype", 0x20069940),
    ("isdeflected", 0x20069980),
)


def verify(game):
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == GAME_SHA256
    pe = struct.unpack_from("<I",raw,0x3c)[0]
    count = struct.unpack_from("<H",raw,pe+6)[0]
    optional_size = struct.unpack_from("<H",raw,pe+20)[0]
    base = struct.unpack_from("<I",raw,pe+24+28)[0]
    sections = [struct.unpack_from("<8sIIII",raw,pe+24+optional_size+i*40) for i in range(count)]

    def offset(address):
        for _, _, virt, size, start in sections:
            if base+virt <= address < base+virt+size:
                return start+address-base-virt
        raise ValueError(f"{address:#x} is outside file-backed sections")

    registrations = []
    for index,(expected_name,expected_handler) in enumerate(METHODS):
        registration = FIRST_REGISTRATION+8*index
        name,handler = struct.unpack_from("<II",raw,offset(registration))
        pos = offset(name)
        spelling = raw[pos:raw.index(b"\x00",pos,pos+128)].decode("ascii")
        assert (spelling,handler)==(expected_name,expected_handler),(spelling,hex(handler))
        offset(handler)
        registrations.append(dict(method=spelling, entry=hex(registration), handler=hex(handler)))
    return dict(original_game_sha256=GAME_SHA256,scope="Original consecutive registrations; no handler executed.",
                registrations=registrations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.game),indent=2))

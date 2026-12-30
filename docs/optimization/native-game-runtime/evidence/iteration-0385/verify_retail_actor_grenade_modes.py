"""Read the actual grenade-method mode registration and dispatch from retail GAME."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

GAME_SHA = "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"
REGISTER_STRING = 0x200E9A94
MODES = {
    "min energy": (0x2002F367, 0x202E05E6),
    "min time": (0x2002F37A, 0x202E05E8),
    "max time": (0x2002F341, 0x202E05E2),
    "mortar": (0x2002F38D, 0x202E05EA),
}


def image_reader(path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == GAME_SHA
    pe = struct.unpack_from("<I", data, 60)[0]
    assert data[pe:pe+4] == b"PE\0\0"
    section_count = struct.unpack_from("<H", data, pe+6)[0]
    optional_size = struct.unpack_from("<H", data, pe+20)[0]
    base = struct.unpack_from("<I", data, pe+52)[0]
    sections = [struct.unpack_from("<IIII", data, pe+24+optional_size+40*i+8)
                for i in range(section_count)]

    def read(address, size):
        for _, rva, disk_size, start in sections:
            offset = address-base-rva
            if 0 <= offset and offset+size <= disk_size:
                return data[start+offset:start+offset+size]
        raise ValueError(f"{address:#x}")

    return read


def review(path):
    read = image_reader(path)

    def verify_at(address, expected):
        assert read(address, len(expected)) == expected, hex(address)

    def word(address, prefix, value):
        verify_at(address, prefix+struct.pack("<I", value))

    def direct_call(address, destination):
        verify_at(address, b"\xe8"+struct.pack("<i", destination-(address+5)))

    registrations = {}
    for mode, (push, token) in MODES.items():
        name = mode.encode("ascii")+b"\0"
        verify_at(push-2, b"\x6a\x01\x68")
        string = struct.unpack("<I", read(push+1, 4))[0]
        verify_at(string, name)
        # The store before this call belongs to the preceding registration.
        verify_at(push+5, b"\x66\xa3")
        word(push+11, b"\xff\x15", REGISTER_STRING)
        verify_at(push+17, b"\x6a\x01\x68")
        word(push+24, b"\x66\xa3", token)
        registrations[mode] = {"push_string": hex(push), "string": hex(string),
                               "register": hex(push+11), "store_token": hex(push+24),
                               "token": hex(token)}

    dispatch = {}
    for operation, points in {
        "checkGrenadeThrow": (0x200686E8, 0x20068702, 0x20068779, 0x200686FB,
                              0x2006870B, 0x20068782, 0x20068717, 0x20068728),
        "recompute": (0x2005D253, 0x2005D26D, 0x2005D2A1, 0x2005D266,
                      0x2005D276, 0x2005D2AA, 0x2005D282, 0x2005D293),
    }.items():
        energy, minimum, maximum, energy_call, zero, one, time_call, fallback = points
        for site, mode in zip((energy, minimum, maximum), ("min energy", "min time", "max time")):
            word(site, b"\x66\x3b\x05", MODES[mode][1])
        direct_call(energy_call, 0x2005CD80)
        verify_at(zero, b"\x6a\x00")
        verify_at(one, b"\x6a\x01\xeb"+struct.pack("b", zero+2-(one+4)))
        direct_call(time_call, 0x2005CCA0)
        direct_call(fallback, 0x2005CE20)
        dispatch[operation] = {"min energy": {"solver": "0x2005cd80"},
                               "min time": {"solver": "0x2005cca0", "selector": 0},
                               "max time": {"solver": "0x2005cca0", "selector": 1},
                               "fallback": hex(fallback)}

    word(0x2005DA72, b"\x66\x8b\x0d", MODES["min time"][1])
    word(0x2005DA81, b"\xff\x15", 0x200E9A90)
    word(0x200685DA, b"\xff\x15", 0x200E9960)
    word(0x200685E2, b"\xff\x15", 0x200E9950)
    word(0x20068769, b"\xff\x15", 0x200E99A0)
    verify_at(0x20068772, bytes.fromhex("5f 5d 5e 83 c4 48 c3"))
    direct_call(0x200689F8, 0x2005DDB0)
    verify_at(0x200689FD, b"\x5e\xc3")
    direct_call(0x20068863, 0x2005D190)
    direct_call(0x200688B6, 0x2005DE30)
    direct_call(0x20068983, 0x20025210)
    return {
        "original_game_sha256": GAME_SHA,
        "registrations": registrations,
        "dispatch": dispatch,
        "retask_published_mode": "min time",
        "script_contract": {
            "checkGrenadeThrow": {"parameters": ["vector", "string token"],
                                  "result": "vector on success, otherwise undefined"},
            "pickupGrenade": {"parameters_read": 0, "result": "void"},
            "throwGrenade": {"parameters_read": 0, "result": "void",
                              "existing_grenade_release": "0x2005de30",
                              "fresh_grenade_launch": "0x20025210"},
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    print(json.dumps(review(parser.parse_args().game), indent=2))

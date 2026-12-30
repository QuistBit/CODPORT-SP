"""Pin the original attachment and projectile model fields without exporting resources."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import zipfile

EXPECTED_GAME = "27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"
FIELDS = {
    "worldModel": (0x20098190, 0x200A6824, 0x188),
    "projectileModel": (0x20097D68, 0x200A6B84, 0x31C),
}


def verify(game, main):
    data = game.read_bytes()
    assert hashlib.sha256(data).hexdigest() == EXPECTED_GAME
    pe = struct.unpack_from("<I", data, 60)[0]
    count = struct.unpack_from("<H", data, pe+6)[0]
    optional = struct.unpack_from("<H", data, pe+20)[0]
    base = struct.unpack_from("<I", data, pe+52)[0]
    sections = [struct.unpack_from("<8sIIII", data, pe+24+optional+i*40) for i in range(count)]

    def read_at(address, size):
        for _, _, rva, file_size, start in sections:
            offset = address-base-rva
            if 0 <= offset and offset+size <= file_size:
                return data[start+offset:start+offset+size]
        raise ValueError(f"{address:#x}")

    field_rows = {}
    for name, (string, row, offset) in FIELDS.items():
        key = name.encode()+b"\0"
        assert read_at(string, len(key)) == key
        actual = struct.unpack("<III", read_at(row, 12))
        assert actual == (string, offset, 0), (name, actual)
        field_rows[name] = {"table_row":hex(row), "weapon_offset":offset}

    consumers = {"pickup": (0x2005DDC4,b"\x8b\x98"), "release":(0x2005DE43,b"\x8b\x88")}
    for address, prefix in consumers.values():
        assert read_at(address, 6) == prefix+struct.pack("<I",FIELDS["worldModel"][2])

    rows = {}
    for package in sorted(main.glob("pak?.pk3")):
        with zipfile.ZipFile(package) as pak:
            for name in pak.namelist():
                key = name.lower()
                if "weapons/" not in key or key.endswith("/"):
                    continue
                raw = pak.read(name)
                if raw.lower().startswith(b"weaponfile\\"):
                    parts = raw.decode("latin1").split("\\")
                    fields = {k.lower():v.strip() for k,v in zip(parts[1::2],parts[2::2])}
                    rows[key] = (fields, hashlib.sha256(raw).hexdigest())
    models = Counter()
    weapon_hashes = []
    for fields, sha in rows.values():
        if fields.get("weapontype","").lower() != "grenade":
            continue
        a, b = fields.get("worldmodel"), fields.get("projectilemodel")
        if a and b:
            category = "equal" if a.lower()==b.lower() else "different"
        else:
            category = "missing"
        models[category] += 1
        weapon_hashes.append(sha)
    assert models == {"different": 8}, models
    return {"original_game_sha256":EXPECTED_GAME, "field_rows":field_rows,
            "consumers": {name:hex(location) for name,(location,_) in consumers.items()},
            "original_base_weapon_rows":dict(models), "original_base_weapon_row_hashes":sorted(weapon_hashes)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("main",type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())),indent=2))

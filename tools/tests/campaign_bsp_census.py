"""Read the installed SP roster in archive priority order without unpacking it."""
import re
import struct
import zipfile

from run_campaign_vehicle_event_test import CAMPAIGN


def campaign_index(paths):
    features = (CAMPAIGN / "src/game/gsc_host/g_cod1_campaign_features47.h").read_text(encoding="utf-8")
    maps = re.findall(r"X\([A-Z0-9_]+,([a-z0-9_]+),(?:WORLD|BRIEFING|COURSE)\)", features)
    assert maps and len(set(maps)) == len(maps)
    lookup = {}
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key == "radiant/keys.txt" or key.endswith(".bsp"):
                    lookup[key] = path, info
    return maps, lookup


def entity_rows(lookup, name):
    """Keep raw order and duplicates. G_SpawnString returns the first matching key."""
    path, entry = lookup["maps/" + name + ".bsp"]
    with zipfile.ZipFile(path) as pack, pack.open(entry) as stream:
        header = stream.read(272)
        assert header[:8] == b"IBSP" + struct.pack("<I", 59)
        size, start = struct.unpack_from("<II", header, 8 + 29 * 8)
        assert 0 < size <= 1048576 and 272 <= start <= entry.file_size - size
        stream.seek(start)
        entities = stream.read(size)
        assert len(entities) == size
    for row in re.findall(rb"\{([^{}]*)\}", entities):
        pairs = re.findall(rb'"([^"]+)"\s*"([^"]*)"', row)
        fields = {}
        for key, value in pairs:
            fields.setdefault(key.lower(), value)
        yield pairs, fields

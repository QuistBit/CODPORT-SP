"""Verify the CoDSP view-weapon notetrack caller on unmodified Steam assets."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile


CG_SHA = "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"
ENGINE_SHA = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
BSP_SHA = "578de844172916ab49949bb3ccadd67eeaf2589e7ce800d320116d22d0aca665"
M1_SHA = "4e6d1cabe43ff82edf093def579052ca459029ef4a3df903aeaeacd28cf95317"


def checked(data, expected):
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch: {actual}, expected {expected}")
    return data


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Image:
    def __init__(self, data):
        self.data = data
        pe = struct.unpack_from("<I", data, 0x3C)[0]
        n, = struct.unpack_from("<H", data, pe + 6)
        optional_size, = struct.unpack_from("<H", data, pe + 20)
        base, = struct.unpack_from("<I", data, pe + 24 + 28)
        self.sections = {}
        for i in range(n):
            start = pe + 24 + optional_size + 40*i
            name = data[start:start+8].rstrip(b"\0").decode()
            rva, size, raw = struct.unpack_from("<III", data, start + 12)
            self.sections[name] = base+rva, data[raw:raw+size]

    def at(self, va):
        for start, block in self.sections.values():
            if 0 <= va-start < len(block):
                return block[va-start:]
        raise ValueError(f"Unmapped VA {va:#x}")

    def string(self, va):
        return self.at(va).split(b"\0", 1)[0].decode("ascii").lstrip("\x15")

    def branches_to(self, target):
        start, block = self.sections[".text"]
        # Test every byte, not just disassembler-recognized functions. No false
        # positives for these targets on the verified input. Also rule out a VA
        # held in an absolute call table or ordinary relocated address literal.
        require(struct.pack("<I", target) not in self.data, f"Address taken: {target:#x}")
        hits = []
        for m in re.finditer(b"[\xe8\xe9]", block):
            at = m.start()
            disp, = struct.unpack_from("<i", block, at+1)
            if start+at+5+disp == target:
                hits.append(start+at)
        return hits


def inspect(game, engine_path):
    image = Image(checked((game / "cgamex86.dll").read_bytes(), CG_SHA))
    calls = {0x300236A0: [], 0x30026FB0: [0x3002AE87],
             0x3002ACC0: [0x3002B33D], 0x3002B1B0: [0x30026D32]}
    for target, expected in calls.items():
        require(image.branches_to(target) == expected, f"Unexpected callers: {target:#x}")
    text_va, text = image.sections[".text"]
    # push 0x94; call [global CG syscall]. The first is the unused wrapper.
    operand = bytes.fromhex("68 94 00 00 00 ff 15 e8 57 06 30")
    traps = [text_va+m.start() for m in re.finditer(re.escape(operand), text)]
    require(traps == [0x300236A1, 0x30026FD4], "Unexpected .94 use")
    for va, pattern in {
        0x30026D2D:"bb b4 e0 11 30",          # fixed player state, not a centity
        0x3002B21F:"8b 83 a0 00 00 00",      # weapon from that state
        0x3002B239:"69 f6 9c 01 00 00",
        0x3002B23F:"81 c6 c0 92 0d 30",
        0x3002ADE7:"8b 93 c0 92 0d 30",      # weapon resource DObj
        0x3002AE03:"51 52 68 93 00 00 00",   # dt, weapon DObj, advance
        0x30026FB1:"a1 54 e1 11 30",         # fixed player state + 0xA0
        0x30014A24:"68 a2 00 00 00",         # independent snapshot lookup
        0x30014A53:"50 68 93 00 00 00",
        0x30014A6D:"47 83 c6 04 3b f9 7c ab",
    }.items():
        require(image.at(va).startswith(bytes.fromhex(pattern)), f"Unexpected code {va:#x}")
    sounds = [image.string(va) for va in (0x30057F50,0x30057F40,0x30057F30,0x30057F20)]
    strings = [image.string(va) for va in (0x30053F78,0x30053F44,0x30053F38)]
    require(strings[2] == "VIEWMODEL" and strings[0].startswith("CG_RegisterWeapon:"),
            "Wrong resource table")
    engine = checked(engine_path.read_bytes(), ENGINE_SHA)
    trap_table = {n: struct.unpack_from("<I", engine, 0x3E10+4*n)[0] for n in (0x93,0x94)}
    require(trap_table == {0x93:0x403501,0x94:0x403515}, "Wrong engine trap table")
    require(engine[0x3508] == 0xE8 and
            0x40350D + struct.unpack_from("<i", engine, 0x3509)[0] == 0x47CC90,
            "The .93 dispatcher does not call the verified clock entry")
    require(engine[0x7CC94:0x7CC9E] == bytes.fromhex("c7 05 28 f0 a8 00 00 00 00 00"),
            "Advance no longer resets the queue before the empty-tree branch")
    require(engine[0x3515:0x3523] == bytes.fromhex("8b 4e 04 a1 28 f0 a8 00 c7 01 40 f0 a8 00"),
            "The .94 dispatcher does not borrow the same queue")
    with ZipFile(game / "main/pak4.pk3") as pack:
        bsp = checked(pack.read("maps/training.bsp"), BSP_SHA)
    size, off = struct.unpack_from("<II", bsp, 8+29*8)
    actors = []
    for part in re.findall(rb"\{([^{}]*)\}", bsp[off:off+size]):
        d = {k.decode():v.decode("latin1") for k,v in re.findall(rb'"([^"]*)"\s+"([^"]*)"', part)}
        if d.get("targetname") in ("foley","runner") or d.get("script_friendname") == "Sgt. Avery":
            actors.append({k:d[k] for k in ("classname","targetname","script_friendname") if k in d})
    runners = [a for a in actors if a.get("targetname") == "runner"]
    require(len(actors) == 9 and len(runners) == 7 and
            all(a["classname"] == "actor_ally_airborne_garand" for a in runners),
            "Training actor selection changed")
    with ZipFile(game / "main/pak0.pk3") as pack:
        fields = checked(pack.read("weapons/sp/m1garand"), M1_SHA).decode("latin1").split("\\")
    weapon = dict(zip(fields[1::2], fields[2::2]))
    require(all(weapon[name] == "" for name in sounds), "Unexpected M1 sound slot")
    return dict(cgame_sha256=CG_SHA, engine_sha256=ENGINE_SHA, training_bsp_sha256=BSP_SHA,
                m1garand_sha256=M1_SHA, calls={hex(k):list(map(hex,v)) for k,v in calls.items()},
                trap94_sites=list(map(hex,traps)), engine_traps={hex(k):hex(v) for k,v in trap_table.items()},
                registration_strings=strings, stock_m1_slots={name:weapon[name] for name in sounds},
                training_actors=actors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="original Steam Call of Duty directory")
    parser.add_argument("engine", type=Path, help="unpacked ENGINE-final-fixups.bin virtual image")
    args = parser.parse_args()
    print(json.dumps(inspect(args.game, args.engine), indent=2))

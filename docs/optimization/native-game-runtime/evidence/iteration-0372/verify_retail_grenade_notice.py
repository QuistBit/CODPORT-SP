"""Run original Actor's missile-notice RNG and resolve its script event."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def main(game,base_fixture):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",base_fixture)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    pe=struct.unpack_from("<I",raw,60)[0]
    count=struct.unpack_from("<H",raw,pe+6)[0]
    base=struct.unpack_from("<I",raw,pe+52)[0]
    size=struct.unpack_from("<H",raw,pe+20)[0]
    sections=[struct.unpack_from("<8sIIII",raw,pe+24+size+i*40) for i in range(count)]
    def offset(address):
        rva=address-base
        return next(o+rva-va for _,vs,va,s,o in sections if va<=rva<va+s)

    store=raw.index(bytes.fromhex("66 a3 d2 05 2e 20"))
    prefix=raw[store-80:store]
    call=prefix.rindex(bytes.fromhex("ff 15 94 9a 0e 20"))
    push=prefix.rindex(bytes.fromhex("6a 01 68"),0,call)
    script_addr=struct.unpack_from("<I",prefix,push+3)[0]
    s=offset(script_addr)
    event=raw[s:raw.index(0,s)].decode("ascii")
    scale=struct.unpack_from("<f",raw,offset(0x2009a558))[0]
    assert event=="grenade danger" and scale==32767

    rows={
        "zero_aware_equal":(0,0,False,False,True),
        "zero_aware_above":(0,1,False,False,False),
        "half_aware_below":(.5,16383,False,False,True),
        "half_aware_above":(.5,16384,False,False,False),
        "full_aware_equal":(1,32767,False,False,True),
        "friendly":(1,123,True,False,True),
        "existing_other":(1,123,True,True,False),
    }
    out={}
    for name,(awareness,draw,friend,existing,accepted) in rows.items():
        f=ref.Fixture(raw,draw=draw,friend=friend)
        f.cpu.mem_write(ref.ACTORS+0x1160,struct.pack("<f",awareness))
        if existing:
            f.put(ref.ACTORS+0x1164,ref.OTHER)
        f.call(ref.ACQUIRE)
        expected=[] if existing else ["draw"]
        if accepted:
            if friend:
                expected+=["owner_team","push_entity","notify"]
            expected+=["estimate","check_position"]
        assert f.calls==expected and f.owns_shot()==accepted,(name,f.calls)
        out[name]={"awareness":awareness,"draw":draw,"attached":accepted,"calls":f.calls}
    return {"original_game_sha256":ref.GAME_SHA256,"awareness_scale":scale,"friendly_event":event,"cases":out}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("base_fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))

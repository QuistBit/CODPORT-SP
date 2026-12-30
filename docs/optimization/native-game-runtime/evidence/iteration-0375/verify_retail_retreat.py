"""Run the original forced retreat dispatch after a projectile bounce."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

def main(game,fixture):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",fixture)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    retreat,plan=0x2005d5b0,0x20052840

    class Retreat(ref.Fixture):
        def __init__(self, existing, route):
            super().__init__(raw)
            self.route=route
            self.put(ref.ACTORS+0x1164,ref.SHOT)
            self.put(ref.SHOT+0x204,self.entity if existing=="self" else ref.OTHER if existing=="other" else 0)
            self.put(ref.SHOT+0x1ec,100)
            self.vector(ref.SHOT+0x150,(30,6,7))
            self.vector(ref.SENTIENT+0xc,(5,6,7))

        def observe(self,cpu,ip,size,context):
            if ip==plan:
                sp=cpu.reg_read(ref.UC_X86_REG_ESP)
                assert self.get(sp+4)==ref.ACTORS and self.get(sp+8)==ref.SHOT+0x150
                assert [self.get(sp+16),self.get(sp+20)]==[1,1]
                radius=struct.unpack("<f",cpu.mem_read(sp+12,4))[0]
                assert abs(radius-120)<.001
                self.calls.append("search_path")
                self.cpu.mem_write(ref.ACTORS+0x6f4,struct.pack("<h",int(self.route)))
                self.stop_after_call(pop_bytes=20)
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            sp=ref.STACK+0xf000
            for i,arg in enumerate((ref.STOP,ref.ACTORS,1)):
                self.put(sp+4*i,arg)
            self.cpu.reg_write(ref.UC_X86_REG_ESP,sp)
            self.cpu.emu_start(retreat,ref.STOP,count=4000)
            assert self.cpu.reg_read(ref.UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(ref.UC_X86_REG_ESP)==sp+12

    out={}
    for name,existing,route in (
        ("self_association_no_route","self",False),("other_association_no_route","other",False),
        ("route_no_enemy","none",True)):
        f=Retreat(existing,route)
        f.run()
        reason=f.get(ref.ACTORS+0x28)
        times=[f.get(ref.ACTORS+i) for i in (0x2c,0x34)]
        assert f.calls==["search_path"] and reason==(600 if route else 602) and times==[600,1100],(name,f.calls,reason,times)
        assert f.get(ref.SHOT+0x204)==(ref.OTHER if existing=="other" else 0)
        assert f.get(ref.ACTORS+0x1164)==ref.SHOT
        out[name]={"calls":f.calls,"reason":reason,"timing_cells":times,"secondary_preserved":existing=="other"}
    return {"original_game_sha256":ref.GAME_SHA256,"scope":"5D5B0 forced retreat, with alternative search controlled and no danger-node or enemy-route case.", "cases":out}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))

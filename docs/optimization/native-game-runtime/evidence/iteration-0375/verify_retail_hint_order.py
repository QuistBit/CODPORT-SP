"""Capture the retail 5D100 hint-table order, including tied squared distances."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys

def main(game,fixture):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",fixture)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    hint_base,hint_count,center=0x200e9f68,0x202dc12c,ref.OTHER+0x800

    class Sort(ref.Fixture):
        def observe(self,cpu,ip,size,context):
            if ip==0x2005cca0:
                sp=cpu.reg_read(ref.UC_X86_REG_ESP)
                assert self.get(sp+4)==0 and cpu.reg_read(ref.UC_X86_REG_EDX)==center
                self.calls.append(self.vector(cpu.reg_read(ref.UC_X86_REG_ECX)))
                self.stop_after_call(pop_bytes=4,result=int(len(self.calls)==self.stop_at))
            else:
                return super().observe(cpu,ip,size,context)

        def run(self,points,origin,stop_at):
            self.stop_at=stop_at
            for i,point in enumerate(points):
                self.vector(hint_base+i*12,point)
            self.vector(center,origin)
            self.put(hint_count,len(points))
            sp=ref.STACK+0xf000
            for i,arg in enumerate((ref.STOP,ref.ACTORS,center+64)):
                self.put(sp+i*4,arg)
            self.cpu.reg_write(ref.UC_X86_REG_ESP,sp)
            self.cpu.reg_write(ref.UC_X86_REG_ESI,center)
            self.cpu.emu_start(0x2005d100,ref.STOP,count=1000000)
            assert self.cpu.reg_read(ref.UC_X86_REG_EIP)==ref.STOP
            result=self.cpu.reg_read(ref.UC_X86_REG_EAX)
            assert self.cpu.reg_read(ref.UC_X86_REG_ESP)==sp+12
            out=tuple(self.vector(hint_base+i*12) for i in range(len(points)))
            distances=[sum((x-y)**2 for x,y in zip(p,origin)) for p in out]
            assert distances==sorted(distances) and sorted(out)==sorted(points)
            assert self.calls==list(out[:stop_at]) and result==int(stop_at<=len(points))
            return {"center":origin,"authored":points,"ordered":out,"calls":len(self.calls),"accepted":bool(result)}

    rng=random.Random(733)
    choices=list(dict.fromkeys(tuple(sign*n for sign,n in zip(signs,permutation))
                 for k in range(1,7) for permutation in itertools.permutations((k,k+1,k+3))
                 for signs in itertools.product((-1,1),repeat=3)))
    rng.shuffle(choices)
    rows={}
    for count in (0,1,2,7,8,9,16,31,64,128):
        bias=(8,-9,4) if count in (7,31,128) else (0,0,0)
        points=[tuple(x+y for x,y in zip(p,bias)) for p in choices[:count]]
        rows[str(count)]=Sort(raw).run(points,bias,count+1 if count%2 else 4)
    return {"original_game_sha256":ref.GAME_SHA256,"scope":"Real retail 5D100, qsort and XYZ comparator. The min-time solver result is controlled.", "cases":rows}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args()))))

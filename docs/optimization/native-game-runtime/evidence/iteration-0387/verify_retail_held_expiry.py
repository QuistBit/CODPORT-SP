"""Execute retail held grenade expiry up to its common terminal publication."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDI,
    UC_X86_REG_EIP, UC_X86_REG_ESP,
)

ENTRY, END = 0x20024590, 0x200246DB
TAG_ORIGIN, SET_ORIGIN, EVALUATE, RESET = 0x20045B40, 0x200468F0, 0x20001270, 0x2005DD70
HAND, MOTION = (13.0,31.0,77.0), (19.0,23.0,29.0)


def compare(game, reference):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor", reference)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256

    class Trial(ref.Fixture):
        def __init__(self, flags, actor):
            super().__init__(raw)
            self.order=[]
            self.put(ref.SHOT+0xA0,flags)
            self.put(ref.SHOT+0x204,self.entity)
            if not actor:
                self.put(self.entity+0x108,0)
            self.put(ref.ACTORS+0x1164,ref.SHOT)
            self.vector(ref.SHOT+0xE0,(9,10,11))

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.TRAP:
                assert [self.get(sp+i) for i in (4,8,12)]==[0x83,ref.SLOT,ref.TAG_WEAPON_RIGHT]
                self.order.append("hand_tag")
                self.stop_after_call(result=7)
            elif ip==TAG_ORIGIN:
                assert [self.get(sp+i) for i in (4,8)]==[self.entity,7]
                self.order.append("hand_matrix")
                self.vector(self.get(sp+12)+0x30,HAND)
                self.stop_after_call()
            elif ip==SET_ORIGIN:
                assert cpu.reg_read(UC_X86_REG_EAX)==ref.SHOT
                assert self.get(ref.SHOT+0xA0)&1
                where=self.vector(cpu.reg_read(UC_X86_REG_ECX))
                assert where==HAND
                self.vector(ref.SHOT+0xE0,where)
                self.order.append("place_at_hand_before_unhide")
                self.stop_after_call()
            elif ip==ref.DETACH_MODEL:
                assert cpu.reg_read(UC_X86_REG_EDI)==self.entity
                assert self.get(sp+4)==ref.MODEL+0x800
                assert not self.get(ref.SHOT+0xA0)&1
                self.order.append("detach_after_unhide")
                self.stop_after_call(result=1)
            elif ip==EVALUATE:
                self.vector(cpu.reg_read(UC_X86_REG_ECX),MOTION)
                self.order.append("evaluate_trajectory")
                self.stop_after_call()
            elif ip==RESET:
                assert cpu.reg_read(UC_X86_REG_EBX)==ref.SHOT
                self.order.append("reset_observers")
                self.put(ref.ACTORS+0x1164,0)
                self.stop_after_call()
            else:
                super().observe(cpu,ip,size,context)

        def run(self):
            sp=ref.STACK+0xF000
            self.put(sp,ref.STOP)
            self.put(sp+4,ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP,sp)
            self.cpu.emu_start(ENTRY,END,count=1200)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==END
            return self.get(ref.SHOT+0xA0), self.vector(ref.SHOT+0xE0)

    results={}
    for name,initial,actor,expected,position,order in (
        ("held_by_live_actor",9,True,40,HAND,
         ("hand_tag","hand_matrix","place_at_hand_before_unhide","detach_after_unhide","reset_observers")),
        ("observed_but_not_held",8,True,40,MOTION,("evaluate_trajectory","reset_observers")),
        ("no_actor_in_allocation",9,False,41,MOTION,("evaluate_trajectory","reset_observers")),
    ):
        f=Trial(initial,actor)
        flags,at=f.run()
        assert (flags,at,tuple(f.order))==(expected,position,order),(name,flags,at,f.order)
        results[name]={"original_flags":initial,"terminal_flags":flags,"terminal_origin":at,"calls":f.order}
    return {"original_game_sha256":ref.GAME_SHA256,"handler":hex(ENTRY),"stop_before_effect":hex(END),
            "cases":results,"controlled":"tag import, matrix, physical origin helper, trajectory evaluation and observation retirement"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("game",type=Path)
    p.add_argument("reference",type=Path)
    print(json.dumps(compare(**vars(p.parse_args())),indent=2))

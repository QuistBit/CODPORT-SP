"""Run original Actor's body-bounce observer over one live grenade reference."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDX, UC_X86_REG_EIP,
                               UC_X86_REG_ESI, UC_X86_REG_ESP)

OBSERVE, RETASK, POSITION, RETREAT = 0x2005db80, 0x2005d8c0, 0x2005d4c0, 0x2005d5b0


def verify(game,evidence):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",evidence)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    current=(31.,32.,33.)
    scripted_goal=(51.,52.,53.)
    active_move=(71.,72.,73.)

    class Fixture(ref.Fixture):
        def __init__(self, *, holding=None, readiness=False, retask=False, safe=True, move=False, goal=False):
            super().__init__(raw)
            self.retask=retask
            self.safe=safe
            self.holding={None:0,"self":self.entity,"other":ref.OTHER}[holding]
            actor=ref.ACTORS
            self.put(actor+0x1164,ref.SHOT)
            self.put(actor+0x1170,int(readiness))
            self.put(ref.SHOT+0x204,self.holding)
            self.vector(self.entity+0xe0,current)
            self.vector(actor+0x700,scripted_goal)
            if goal:
                self.put(actor+0x6f4,1)
            if move:
                move_record=ref.OTHER+0x100
                self.put(ref.SENTIENT+0x40,move_record)
                self.vector(move_record+0x38,active_move)
            self.events=[]

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==RETASK:
                assert self.get(sp+4)==ref.ACTORS
                self.events.append(["retask"])
                self.stop_after_call(pop_bytes=4,result=int(self.retask))
            elif ip==POSITION:
                assert cpu.reg_read(UC_X86_REG_ESI)==ref.ACTORS
                position=self.vector(cpu.reg_read(UC_X86_REG_EDX))
                self.events.append(["position",position])
                self.stop_after_call(result=int(self.safe))
            elif ip==RETREAT:
                assert [self.get(sp+4),self.get(sp+8)]==[ref.ACTORS,1]
                self.events.append(["retreat",1])
                self.stop_after_call(pop_bytes=8,result=1)
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,ref.ACTORS)
            self.cpu.emu_start(OBSERVE,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP)==stack+4 and self.get(ref.ACTORS+0x1164)==ref.SHOT
            return {"calls":self.events,
                    "association":{0:"none",self.entity:"self",ref.OTHER:"other"}[self.get(ref.SHOT+0x204)]}

    cases={
        "held_retask_pass":({"holding":"self","retask":True},[["retask"]],"self"),
        "held_retask_fails":({"holding":"self"},[["retask"],["position",current]],"none"),
        "unheld_not_ready":({"safe":False},[["retask"],["position",current],["retreat",1]],"none"),
        "unheld_ready_goal":({"readiness":True,"goal":True},[["position",scripted_goal]],"none"),
        "other_held_move_over_goal":({"holding":"other","goal":True,"move":True,"safe":False},
             [["position",active_move],["retreat",1]],"other"),
        "ready_without_move_or_goal":({"readiness":True},[["position",current]],"none"),
    }
    out={}
    for name,(inputs,calls,association) in cases.items():
        out[name]=Fixture(**inputs).run()
        assert out[name]=={"calls":calls,"association":association},(name,out[name])
    actor0, actor1 = ref.ACTORS, ref.ACTORS+ref.ACTOR_SIZE

    class Selection(Fixture):
        def __init__(self):
            super().__init__()
            self.put(0x202db224,ref.ENTITIES)
            actor0_entity=self.get(actor0)
            self.put(actor0_entity+0xc4,0x4000)
            self.put(actor0+0x08,4)
            self.put(actor0+0x20,1)
            self.put(actor0+0xa4,5)
            self.put(actor0+0xa8,9)
            self.put(actor1+0x08,5)
            self.put(actor1+0xa4,4)
            self.put(actor1+0x1164,ref.SHOT)
            self.vector(ref.SHOT+0x150,(71,72,73))

        def observe(self,cpu,ip,size,context):
            if ip==0x2005d3c0:
                assert self.vector(ref.SHOT+0x150)==(0,0,0)
                self.events.append(["forecast"])
                self.stop_after_call(result=991)
            elif ip==0x2004dac0:
                self.stop_after_call(result=actor0)
            elif ip==0x2004db10:
                previous=cpu.reg_read(UC_X86_REG_EAX)
                self.stop_after_call(result=actor1 if previous==actor0 else 0)
            elif ip==OBSERVE:
                self.events.append(["selected",cpu.reg_read(UC_X86_REG_EAX)])
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,self.get(actor0))
            self.cpu.reg_write(UC_X86_REG_EBX,ref.SHOT)
            self.cpu.emu_start(0x2005dd00,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP and self.cpu.reg_read(UC_X86_REG_ESP)==stack+4
            assert self.events==[["forecast"],["selected",actor0]]
            return {"committed_bases":[4,5],"prospective_bases":[5,4],"prospective_tops":[9,4],
                    "selected":[0],"forecast_before_selection":True}
    return {"original_game_sha256":ref.GAME_SHA256,"cases":out,"selection":Selection().run()}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())),indent=2))

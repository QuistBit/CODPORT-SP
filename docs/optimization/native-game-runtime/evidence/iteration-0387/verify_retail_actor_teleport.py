"""Execute original GAME Actor teleport with controlled parameter and visibility imports."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_ESI,
    UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

ENTRY = 0x20067D20
MAP_INITIALIZING = 0x202DC138
OLD = (5.0, 6.0, 7.0)
ANGLES = (3.0, 95.0, -7.0)
OLD_ANGLES = (30.0, 60.0, 90.0)


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compare(game, reference):
    ref = load(reference)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    getter, argc_getter, integer = (ref.SHIM+i for i in (0x30, 0x40, 0x50))
    player, viewdir, see, debug = 0x20045C70, 0x200732F0, 0x2006AC50, 0x2001E640
    yaw, facing, path_origin = 0x20054AA0, 0x20054B10, 0x2005F2E0

    class Trial(ref.Fixture):
        def __init__(self, delta, *, argc=1, init=False, length=0, motion=0, visibility=(0,0)):
            super().__init__(raw)
            self.argc = argc
            self.destination = (OLD[0]+delta, *OLD[1:])
            self.visibility = list(visibility)
            self.order = []
            self.result = None
            self.put(0x200E9960,getter)
            self.put(0x200E9974,argc_getter)
            self.put(0x200E997C,integer)
            self.put(MAP_INITIALIZING,int(init))
            self.put(ref.OTHER+0x10C,ref.SENTIENT+0x2800)
            self.put(ref.OTHER+6,1)
            self.put(self.entity+0x10,0x20)
            self.vector(self.entity+0x20,OLD)
            self.vector(self.entity+0x44,OLD_ANGLES)
            self.vector(self.entity+0xEC,OLD_ANGLES)
            for cell in (0x14,0x18,0x1C,0x38,0x3C,0x40):
                self.put(self.entity+cell,17)
            for cell in (0x2C,0x50):
                self.vector(self.entity+cell,(91,92,93))
            for cell in (0x278,0x298):
                self.vector(ref.ACTORS+cell,(8,9,10))
            self.put(ref.ACTORS+0x6F4,length&0xFFFF)
            self.put(ref.ACTORS+0x748,motion)
            assert self.get(ref.ACTORS+0x6F4)&0xFFFF==length&0xFFFF
            self.put(ref.ACTORS+0x774,13)
            self.put(ref.ACTORS+0x25C,1)
            self.put(ref.SENTIENT+0x58,9)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027F)

        def observe(self, cpu, ip, size, ctx):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==getter:
                index=self.get(sp+4)
                assert index in (0,1)
                self.vector(self.get(sp+8),self.destination if index==0 else ANGLES)
                self.order.append("origin" if index==0 else "angles")
                self.stop_after_call()
            elif ip==argc_getter:
                self.order.append("argc")
                self.stop_after_call(result=self.argc)
            elif ip==integer:
                self.result=self.get(sp+4)
                self.order.append("return")
                self.stop_after_call()
            elif ip==player:
                assert cpu.reg_read(UC_X86_REG_EDX)==0x12E
                self.order.append("player")
                self.stop_after_call(result=ref.OTHER)
            elif ip==viewdir:
                self.order.append("view_direction")
                self.vector(cpu.reg_read(UC_X86_REG_ESI),(1,0,0))
                self.stop_after_call()
            elif ip==see:
                point=self.vector(cpu.reg_read(UC_X86_REG_EDI))
                assert point in (OLD,self.destination)
                self.order.append("see_goal" if point==self.destination else "see_actor")
                self.stop_after_call(result=self.visibility.pop(0))
            elif ip==debug:
                self.order.append({0x2008CF5C:"refuse_visible_goal",0x2008CF28:"refuse_visible_actor",
                                   0x2008CEF8:"refuse_active_path"}[self.get(sp+4)])
                self.stop_after_call()
            elif ip in (yaw,facing):
                assert self.vector(self.entity+0xEC)==ANGLES
                self.order.append("update_orientation" if ip==yaw else "update_facing")
                self.stop_after_call(pop_bytes=8)
            elif ip==path_origin:
                assert cpu.reg_read(UC_X86_REG_EDI)==ref.ACTORS+0x374
                assert self.vector(cpu.reg_read(UC_X86_REG_EBX))==self.destination
                self.order.append("path_origin")
                self.stop_after_call()
            else:
                super().observe(cpu,ip,size,ctx)

        def run(self):
            sp=ref.STACK+0xF000
            self.put(sp,ref.STOP)
            self.put(sp+4,ref.SLOT)
            self.cpu.reg_write(UC_X86_REG_ESP,sp)
            self.cpu.emu_start(ENTRY,ref.STOP,count=1500)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP)==sp+4
            return self.result

    cases=(
        ("zero",(0,),{},True,False,[]),
        ("exactly_10",(10,),{},True,False,[]),
        ("active_path_at_10",(10,),{"length":2,"motion":1},False,False,["refuse_active_path"]),
        ("negative_path_at_10",(10,),{"length":-1,"motion":1},True,False,[]),
        ("over_10",(11,),{},True,False,["player","view_direction","see_goal","see_actor"]),
        ("goal_visible",(11,),{"visibility":(1,0)},False,False,["player","view_direction","see_goal","refuse_visible_goal"]),
        ("actor_visible",(11,),{"visibility":(0,1)},False,False,["player","view_direction","see_goal","see_actor","refuse_visible_actor"]),
        ("exactly_128",(128,),{},True,False,["player","view_direction","see_goal","see_actor"]),
        ("over_128_two_getters",(129,),{"argc":2},True,True,["player","view_direction","see_goal","see_actor"]),
        ("initialization_skips_visibility_and_toggle",(400,),{"argc":3,"init":True,"length":2,"motion":1},True,False,[]),
    )
    out={}
    for name,args,options,accepted,toggled,middle in cases:
        f=Trial(*args,**options)
        assert f.run()==int(accepted),(name,f.order)
        both=options.get("argc",1)>1
        prefix=["origin","argc"]+(["angles"] if both else [])
        suffix=(["update_orientation","update_facing"] if both else [])+["path_origin"] if accepted else []
        assert f.order==prefix+middle+suffix+["return"],(name,f.order)
        assert f.vector(f.entity+0xE0)==f.vector(f.entity+0x20)==(f.destination if accepted else OLD)
        assert f.get(f.entity+0x10)==(0x28 if toggled else 0x20)
        assert f.vector(f.entity+0xEC)==f.vector(f.entity+0x44)==(ANGLES if accepted and both else OLD_ANGLES)
        assert f.get(ref.ACTORS+0x25C)==(7 if accepted else 1)
        assert f.get(ref.ACTORS+0x774)==(0 if accepted else 13)
        assert f.get(ref.SENTIENT+0x58)==(0 if accepted else 9)
        assert f.vector(ref.ACTORS+0x278)==f.vector(ref.ACTORS+0x298)==((0,0,0) if accepted else (8,9,10))
        assert f.vector(f.entity+0x2C)==((0,0,0) if accepted else (91,92,93))
        out[name]={"result":int(accepted),"calls":f.order,"interpolation_bit_flipped":toggled,
                   "origin":f.vector(f.entity+0xE0),"angles":f.vector(f.entity+0xEC)}
    return {"original_game_sha256":ref.GAME_SHA256,"handler":hex(ENTRY),"cases":out,
            "controlled":"argument imports, player and directional lookup, visibility answers, orientation and path helpers"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("game",type=Path)
    p.add_argument("reference",type=Path)
    print(json.dumps(compare(**vars(p.parse_args())),indent=2))

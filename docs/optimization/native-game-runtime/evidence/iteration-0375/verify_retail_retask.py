"""Execute the original grenade retask admission and publication."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import UC_X86_REG_FPCW

def main(game,fixture,port=None):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",fixture)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    retask,pickup_origin,solve,alternate,path=0x2005d8c0,0x2005cbe0,0x2005cca0,0x2005d100,0x20052160
    assign,mode=ref.SHIM+0x40,0x163
    velocity,alternate_velocity=(35.,36.,37.),(55.,56.,57.)

    class Retask(ref.Fixture):
        def __init__(self, team=1, distance=96, launcher=True, sentient=True,
                     primary=True, fallback=True, found_path=True, existing=False, enemy=False,
                     real_arc=False, blocked_traces=0, hints=()):
            super().__init__(raw)
            self.primary,self.fallback,self.found_path=primary,fallback,found_path
            self.existing=existing
            self.real_arc,self.blocked_traces,self.hints=real_arc,blocked_traces,hints
            self.traces=self.sights=0
            self.alt=False
            self.want_point=(5.+distance+(32. if enemy else -32.),6.,20.)
            self.launch=(self.want_point[0],6.,80.)
            self.aim=(self.launch[0]*.25+25*.75,21.,40.25)
            self.put(ref.ACTORS+0x1164,ref.SHOT)
            self.put(ref.SHOT+0x144,ref.OTHER if launcher else 0)
            self.put(ref.OTHER+0x10c,ref.SENTIENT+0x2000 if sentient else 0)
            self.put(ref.SENTIENT+0x2000,ref.OTHER)
            self.put(ref.SENTIENT+0x2004,team)
            self.vector(ref.OTHER+0xe0,(25,26,27))
            if enemy:
                enemy_entity,enemy_sentient=ref.OTHER+0x800,ref.SENTIENT+0x2400
                self.put(ref.SENTIENT+0x34,enemy_sentient)
                self.put(enemy_sentient,enemy_entity)
                self.vector(enemy_entity+0xe0,(60,6,7))
            self.vector(ref.SHOT+0x150,(5.+distance,6.,20.))
            self.put(ref.SHOT+0x1a4,780)
            self.put(ref.SHOT+0x204,self.entity if existing else 0)
            self.put(0x200E9A90,assign)
            self.cpu.mem_write(0x2012F968,struct.pack("<f",800))
            self.cpu.mem_write(0x202E05E8,struct.pack("<H",mode))
            self.put(0x202dc12c,len(hints))
            for i,hint in enumerate(hints):
                self.vector(0x200e9f68+i*12,hint)

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(ref.UC_X86_REG_ESP)
            if ip==pickup_origin:
                assert self.vector(self.get(sp+4))==self.want_point
                assert self.vector(self.get(sp+8))==(0,0,60)
                self.calls.append("pickup_origin")
            elif ip==solve:
                self.calls.append("primary_solver")
                assert self.vector(cpu.reg_read(ref.UC_X86_REG_EDX))==self.launch
                target=self.vector(cpu.reg_read(ref.UC_X86_REG_ECX))
                assert target in self.hints if self.alt else target==self.aim
                assert self.get(sp+4)==0
                if not self.real_arc:
                    self.vector(cpu.reg_read(ref.UC_X86_REG_EAX),velocity)
                    self.stop_after_call(pop_bytes=4,result=int(self.primary))
            elif ip==alternate:
                self.calls.append("alternate_solver")
                assert self.get(sp+4)==ref.ACTORS
                assert self.vector(cpu.reg_read(ref.UC_X86_REG_ESI))==self.launch
                if self.real_arc:
                    self.alt=True
                else:
                    self.vector(self.get(sp+8),alternate_velocity)
                    self.stop_after_call(pop_bytes=8,result=int(self.fallback))
            elif ip==path:
                self.calls.append("find_path")
                assert self.get(sp+4)==ref.ACTORS and self.get(sp+12)==0 and self.get(sp+16)==1
                assert self.vector(self.get(sp+8))==self.want_point
                self.cpu.mem_write(ref.ACTORS+0x6f4,struct.pack("<h",1 if self.found_path else 0))
                self.stop_after_call(pop_bytes=16)
            elif ip==assign:
                self.calls.append("assign_mode")
                assert self.get(sp+4)==ref.ACTORS+0x116c and self.get(sp+8)==mode
                self.cpu.mem_write(ref.ACTORS+0x116c,struct.pack("<H",mode))
                self.stop_after_call()
            elif ip==ref.TRAP and self.real_arc:
                command,report=self.get(sp+4),self.get(sp+8)
                assert self.get(sp+28)==ref.SLOT
                if command==0x34:
                    assert self.get(sp+32)==2047 and self.get(sp+36)==0x0280e091
                    self.sights+=1
                    self.put(report,0)
                else:
                    assert command==0x32 and self.get(sp+32)==0x0280e091
                    self.traces+=1
                    blocked=self.traces<=self.blocked_traces
                    self.cpu.mem_write(report,bytes(48))
                    self.cpu.mem_write(report,struct.pack("<f",0.35 if blocked else 1.0))
                    self.cpu.mem_write(report+0x28,struct.pack("<H",41 if blocked else 2047))
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            sp=ref.STACK+0xf000
            self.put(sp,ref.STOP)
            self.put(sp+4,ref.ACTORS)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.reg_write(ref.UC_X86_REG_ESP,sp)
            self.cpu.emu_start(retask,ref.STOP,count=4000)
            assert self.cpu.reg_read(ref.UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(ref.UC_X86_REG_ESP)==sp+8
            return self.cpu.reg_read(ref.UC_X86_REG_EAX)

    cases={
        "null_launcher":({"launcher":False},False,[]),
        "launcher_no_sentient":({"sentient":False},False,[]),
        "same_team_not_retasked":({"team":2},False,[]),
        "outside_96_XY":({"distance":97},False,[]),
        "fallback_refusal":({"primary":False,"fallback":False},False,["pickup_origin","primary_solver","alternate_solver"]),
        "path_refusal":({"found_path":False},False,["pickup_origin","primary_solver","find_path"]),
        "fresh_association_boundary_96":({},True,["pickup_origin","primary_solver","find_path","assign_mode"]),
        "self_association_no_fuse_extension":({"existing":True},True,["pickup_origin","primary_solver","find_path","assign_mode"]),
        "accepted_alternate_solver":({"primary":False},True,["pickup_origin","primary_solver","alternate_solver","find_path","assign_mode"]),
        "live_enemy_changes_pickup_direction":({"enemy":True},True,["pickup_origin","primary_solver","find_path","assign_mode"]),
    }
    out={}
    for name,(controls,success,order) in cases.items():
        f=Retask(**controls)
        actual=f.run()
        assert actual==success and f.calls==order,(name,actual,f.calls)
        fuse=f.get(ref.SHOT+0x1a4)
        assert f.get(ref.ACTORS+0x1170)==success
        assert fuse==780+(1000 if success and not f.existing else 0)
        if success:
            assert f.get(ref.SHOT+0x204)==f.entity
            assert f.vector(ref.ACTORS+0x1178)==f.launch
            assert f.vector(ref.ACTORS+0x1184)==(0,0,60)
            assert f.vector(ref.ACTORS+0x1190)==(velocity if f.primary else alternate_velocity)
            if not f.existing:
                assert [f.get(ref.ACTORS+i) for i in (0x28,0x2c,0x34)]==[605,600,1100]
        out[name]={"calls":order,"ready":bool(actual),"fuse":fuse,"association_is_actor":f.get(ref.SHOT+0x204)==f.entity,
                   "timing_cells":[f.get(ref.ACTORS+i) for i in (0x28,0x2c,0x34)],
                   "pickup":f.want_point if success else None,"launch":f.launch if success else None,
                   "aim":f.aim if success else None}
    registration=bytes(f.cpu.mem_read(0x2002F37A,30))
    assert registration[0]==0x68
    assert registration[5:17]==bytes.fromhex("66 a3 e6 05 2e 20 ff 15 94 9a 0e 20")
    assert registration[17:20]==bytes.fromhex("6a 01 68")
    assert registration[24:30]==bytes.fromhex("66 a3 e8 05 2e 20")
    name_pointer=struct.unpack_from("<I",registration,1)[0]
    mode_name=bytes(f.cpu.mem_read(name_pointer,9)).decode("ascii").rstrip("\0")
    assert mode_name=="min time"
    comparisons={}
    if port:
        port_cases={}
        port_vectors={}
        for line in port.read_text(encoding="utf-8-sig").splitlines():
            kind,_,*fields=line.split()
            if kind=="ACTOR_RETASK":
                parts=dict(item.split("=") for item in line.split()[1:])
                port_cases[int(parts["case"])]=parts
            if kind=="RETASK_VECTOR":
                port_vectors[int(line.split()[1].split("=")[1])]=list(map(float,fields))
        hint_a,hint_b=(77,6,58),(111,14,55)
        for number,params in ((0,{}),(1,{"enemy":True}),(3,{}),
                              (7,{"blocked_traces":1,"hints":(hint_b,hint_a)}),
                              (8,{"blocked_traces":2,"hints":(hint_b,hint_a)}),
                              (9,{"blocked_traces":3})):
            f=Retask(real_arc=True,**params)
            success=f.run()
            row=port_cases[number]
            assert (success,f.sights,f.traces)==tuple(int(row[k]) for k in ("status","sight","trace")),(number,f.calls)
            if success:
                original_vector=(*f.want_point,*f.vector(ref.ACTORS+0x1178),*f.vector(ref.ACTORS+0x1190))
                assert struct.pack("<9f",*original_vector)==struct.pack("<9f",*port_vectors[number]),(number,original_vector,port_vectors[number])
            comparisons[str(number)]={"accepted":bool(success),"sight":f.sights,"trace":f.traces}
    return {"original_game_sha256":ref.GAME_SHA256,"published_mode":mode_name,
            "scope":"Actual admission, coordinate construction and publication. Arc calculations execute for the paired cases; ENGINE replies, navigation and VM string assignment remain controlled.",
            "cases":out,"paired_real_arc_cases":comparisons}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("--port",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))

"""Run the original class-3 missile prefix, event radius and native Actor roster."""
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

    class Broadcast(ref.Fixture):
        def observe(self,cpu,ip,size,context):
            if ip==ref.DRAW:
                assert self.get(ref.SHOT+0x178)==self.initial_clock
            return super().observe(cpu,ip,size,context)

        def pass_event(self,time,previous,rng_actors):
            self.calls.clear()
            self.checked_actor_indices.clear()
            self.initial_clock=previous
            self.put(0x202DB258,time)
            self.put(ref.SHOT+0x178,previous)
            self.put(ref.SHOT+0x1f0,3)
            sp=ref.STACK+0xf000
            self.put(sp,ref.STOP)
            self.put(sp+4,ref.SHOT)
            self.cpu.reg_write(ref.UC_X86_REG_ESP,sp)
            self.cpu.emu_start(ref.MISSILE_EVENT_PREFIX,ref.MISSILE_EVENT_END,count=6000)
            assert self.cpu.reg_read(ref.UC_X86_REG_EIP)==ref.MISSILE_EVENT_END
            assert self.checked_actor_indices==rng_actors,(time,self.checked_actor_indices)
            assert self.calls==["draw","estimate","check_position"]*len(rng_actors)
            last=self.get(ref.SHOT+0x178)
            assert last==(time if time-previous>=500 else previous)
            return {"time":time,"previous":previous,"last":last,"recipients_without_prior_reference":rng_actors,
                    "draws":self.calls.count("draw")}

    f=Broadcast(raw)
    default_radius_squared=struct.unpack("<f",f.cpu.mem_read(0x20089c4c+8*8,4))[0]
    assert default_radius_squared==512**2
    f.vector(ref.SHOT+0xe0,(5,6,7))
    for index,position,team,is_active in (
        (1,(517,6,7),3,True),(2,(5,6,520),2,True),(3,(8,6,7),3,False),(4,(8,6,7),4,True)):
        actor=ref.ACTORS+index*ref.ACTOR_SIZE
        f.put(actor+0x11ac,0 if is_active else 0xffffffff)
        f.put(f.get(actor+4)+4,team)
        f.cpu.mem_write(actor+0x1160,struct.pack("<f",0.5))
        f.vector(f.get(actor)+0xe0,position)
    runs={
        "at_499ms":f.pass_event(499,0,[]),
        "first_500ms_XYZ_and_all_teams":f.pass_event(500,0,[0,1,4]),
        "second_visit_same_tick":f.pass_event(500,500,[]),
    }
    assert [f.owns_shot(i) for i in range(5)]==[True,True,False,False,True]
    f.vector(f.get(ref.ACTORS+2*ref.ACTOR_SIZE)+0xe0,(5,6,519))
    runs["next_500ms_existing_refs_and_new_Z_boundary"]=f.pass_event(1000,500,[2])
    return {"original_game_sha256":ref.GAME_SHA256,"default_radius_squared":default_radius_squared,
            "cases":runs,
            "scope":"Actual missile prefix, AI roster and acquisition dispatch; RNG, forecast and late position are controlled boundaries."}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))

"""Run the original ENGINE to GAME target-pose callback and back."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX,
    UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW)

VM_MAIN, DLL_ENTRY = 0x2001CD70, 0x20042730
SYSCALL, DISPATCH = 0x44F040, 0x44A2F0
POSE_CALLBACK, TAG_BONE, ACTOR_CONTROLLER = 0x20045A10, 0x20045B10, 0x20051A30
ALLOCATE, LOCAL_POSE, COMPOSE_POSE = 0x42AE70, 0x47CD80, 0x4766E0
TARGET, BROAD_PHASE, BOXES = 0x44E110, 0x41FAF0, 0x4776B0
SERVER_GAME_FRAME = 0x44B880
STAMP, ACTIVE_VM, GAME_VM = 0x14E43F4, 0x13F9DB4, 0x13F9DB8
WORLD_ENTITIES, GAME_TIME = 0x14F5C54, 0x202DB258
ARENA = 0x70080000
VM, WORK, PRIORITIES, MODEL, DUPLICATES, HUNK = (ARENA+i for i in
    (0x100,0x500,0x700,0x1000,0x1800,0x4000))
DOBJ = 0x888020+3*0x58

def compare(game,engine,evidence):
    sys.dont_write_bytecode=True
    sys.path[0:0]=[str(evidence/"iteration-0339"),str(evidence/"iteration-0341")]
    import verify_retail_actor_grenade_reference as game_ref
    import verify_retail_grenade_engine_paths as engine_ref
    game,engine=game.read_bytes(),engine.read_bytes()
    game_hash=hashlib.sha256(game).hexdigest()
    engine_hash=hashlib.sha256(engine).hexdigest()
    assert game_hash==game_ref.GAME_SHA256 and engine_hash==engine_ref.ENGINE_SHA256

    class Fixture(game_ref.Fixture):
        def __init__(self):
            super().__init__(game)
            engine_ref.map_engine(self.cpu,engine)
            self.cpu.mem_map(ARENA,0x14000)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.events=[]
            self.controlFrame=False
            self.controlName=False
            self.put(VM,DISPATCH)
            self.put(VM+0x48,VM_MAIN)
            self.put(GAME_VM,VM)
            self.put(ACTIVE_VM,0)
            self.put(0x202DB224,game_ref.ENTITIES)
            self.put(STAMP,12)
            self.put(0x13F9E38,HUNK)
            self.put(0x885E64,0x10000)
            self.put(0x885E78,0)
            self.put(0x885E8C,0)
            self.put(0x885E90,0)
            self.matrixWrites=set()
            self.cpu.hook_add(UC_HOOK_MEM_WRITE,self.boneWrites,begin=HUNK,end=HUNK+0xffff)
            self.invoke(DLL_ENTRY,(SYSCALL,))
            assert self.get(0x200A4834)==SYSCALL

            entity=self.entity
            self.put(0x152BC58,game_ref.ENTITIES)
            self.put(0x152BC5C,0x2C8)
            self.put(entity+0xA0,8)
            self.put(entity+0xC4,0x4000)
            self.put(entity+0xF8,2047)
            self.vector(entity+0xE0,(0,0,0))
            self.vector(entity+0xEC,(0,0,0))
            self.put(entity+0x1C8,0)
            self.cpu.mem_write(0x886F10+game_ref.SLOT*2,struct.pack("<H",3))
            self.cpu.mem_write(DOBJ,bytes(0x58))
            self.cpu.mem_write(DOBJ+0x14,struct.pack("<HBB",1,1,2))
            self.cpu.mem_write(DOBJ+0x48,b"\xff")
            self.put(0x8D8BF8,DUPLICATES-12)

            handle,mapping,wrapper,xmodel,indirect,labels,bounds,classes,quats,offsets = (
                MODEL+i for i in (0,0x100,0x200,0x300,0x380,0x3A0,0x400,0x480,0x490,0x4A0))
            self.mapping=mapping
            self.put(DOBJ+0x18,handle)
            self.put(handle+4,mapping)
            self.put(mapping,wrapper)
            self.put(wrapper+4,xmodel)
            self.put(xmodel,indirect)
            self.put(indirect,labels)
            self.cpu.mem_write(labels,struct.pack("<3H",2,201,202))
            self.cpu.mem_write(indirect+4,b"\x01")
            self.cpu.mem_write(xmodel+4,struct.pack("<H",1))
            self.put(xmodel+8,bounds)
            self.put(xmodel+0xC,quats)
            self.put(xmodel+0x10,offsets)
            self.put(xmodel+0x14,classes)
            self.cpu.mem_write(quats,struct.pack("<4h",0,0,0,32767))
            self.vector(offsets,(2,0,0))
            self.offsets=offsets
            self.cpu.mem_write(classes,bytes((2,2)))
            self.cpu.mem_write(bounds,struct.pack("<20f",
                -1,-1,-1,1,1,1,0,0,0,0, -1,-1,-1,1,1,1,0,0,0,3))
            self.cpu.mem_write(PRIORITIES,bytes((0,0,2))+bytes(253))
            self.put(WORK+0x48,2046)
            self.put(WORK+0x4C,0xFFFFFFFF)
            self.put(WORK+0x50,0x0280E091)
            self.put(WORK+0x54,1)
            self.put(WORK+0x58,PRIORITIES)

        def observe(self,cpu,ip,size,context):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if ip==VM_MAIN:
                cmd=self.get(stack+4)
                assert self.get(ACTIVE_VM)==VM
                self.events.append(["vm",cmd])
                if cmd==8 and self.controlFrame:
                    assert self.get(stack+8)==self.get(GAME_TIME)
                    self.stop_after_call()
            elif ip==POSE_CALLBACK:
                assert cpu.reg_read(UC_X86_REG_ESI)==self.entity
                self.events.append(["game_pose"])
            elif ip==DISPATCH:
                args=self.get(stack+4)
                cmd,entity=self.get(args),self.get(args+4)
                assert entity==game_ref.SLOT
                assert cmd in (0x78,0x79,0x7c,0x7d,0x7e,0x83,0x84,0x8b,0x8c)
                entry=["trap",cmd]
                if cmd in (0x79,0x7d,0x7e,0x8c):
                    entry.append(bytes(cpu.mem_read(self.get(args+8),16)).hex())
                self.events.append(entry)
            elif ip==ALLOCATE:
                self.events.append(["alloc",self.get(stack+4)])
            elif ip==LOCAL_POSE:
                assert cpu.reg_read(UC_X86_REG_EAX)==DOBJ
                self.events.append(["local"])
            elif ip==COMPOSE_POSE:
                assert self.get(stack+4)==DOBJ
                self.events.append(["compose"])
            elif ip==ACTOR_CONTROLLER:
                assert self.get(stack+4)==self.entity
                self.events.append(["actor_controller"])
            elif ip==0x45CF30 and self.controlName:
                assert self.get(stack+4)==0x2008E0F0
                self.events.append(["name_id"])
                self.stop_after_call(result=202)
            elif ip==BROAD_PHASE and self.get(stack)!=0x44E31A:
                self.events.append(["group_broad"])
            elif ip==0x477E10:
                self.events.append(["surface_gate"])
            elif ip in (BROAD_PHASE,BOXES,0x477D20):
                self.events.append([{BROAD_PHASE:"broad",BOXES:"boxes",0x477D20:"surfaces"}[ip]])

        def boneWrites(self,cpu,access,address,size,value,context):
            skel=self.get(DOBJ+4)
            if skel and skel+0x30<=address<skel+0xB0:
                self.matrixWrites.add((address-skel-0x30)//64)

        def controller(self):
            self.put(self.entity+0x1C8,3)
            actor=game_ref.ACTORS
            self.put(actor+0x190,500)
            self.put(actor+0x194,200)
            self.cpu.mem_write(actor+0x198,struct.pack("<2f",30,70))
            self.controlName=True

        def surface(self):
            table,triangle=MODEL+0x500,MODEL+0x540
            self.put(self.entity+0xA0,0x10)
            self.vector(self.mapping+0x4C,(-5,-5,-5))
            self.vector(self.mapping+0x58,(8,5,5))
            self.put(self.mapping+0x40,table)
            self.put(self.mapping+0x44,1)
            self.cpu.mem_write(table,struct.pack("<II6fIII",triangle,1,-1,-1,-1,12,2,2,1,1,10))
            self.cpu.mem_write(triangle,struct.pack("<12f",-1,0,0,-1,0,1,0,0,0,0,1,0))

        def invoke(self, entry, args=(), *, eax=0, ecx=0, esi=0):
            stack=game_ref.STACK+0xf000
            payload=struct.pack("<14I",game_ref.STOP,*args,*([0]*(13-len(args))))
            self.cpu.mem_write(stack,payload)
            self.cpu.reg_write(UC_X86_REG_EAX,eax)
            self.cpu.reg_write(UC_X86_REG_ECX,ecx)
            self.cpu.reg_write(UC_X86_REG_ESI,esi)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(entry,game_ref.STOP,count=40000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==game_ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP)==stack+4
            return self.cpu.reg_read(UC_X86_REG_EAX)

        def stamp(self):
            self.events=[]
            self.controlFrame=True
            assert not self.get(ACTIVE_VM)
            self.invoke(SERVER_GAME_FRAME,ecx=self.get(GAME_TIME))
            assert not self.get(ACTIVE_VM)
            assert self.events==[["vm",8],["vm",22]]
            return self.get(STAMP)

        def state(self):
            skel=self.get(DOBJ+4)
            assert skel and self.get(DOBJ+8)==self.get(STAMP)
            ready=bytes(self.cpu.mem_read(skel+0x20,16))
            matrices=[struct.unpack("<16f",self.cpu.mem_read(skel+0x30+64*i,64))
                      if ready[0] & (1<<i) else None for i in range(2)]
            return {"stamp":self.get(DOBJ+8),"game_time":self.get(GAME_TIME),
                    "ready_bits":ready.hex(),
                    "axes":[[*row[:3],*row[4:7],*row[8:11]] if row is not None else None for row in matrices],
                    "origins":[row[12:15] if row is not None else None for row in matrices],"arena_used_bytes":self.get(0x885E90)}

        def target(self,start=(0,0,0),end=(10,0,0)):
            self.events=[]
            self.matrixWrites.clear()
            self.vector(WORK,start)
            self.vector(WORK+12,end)
            self.cpu.mem_write(WORK+0x18,struct.pack("<f",1)+bytes(44))
            self.cpu.mem_write(WORK+0x40,struct.pack("<H",2046))
            self.invoke(TARGET,(WORK,),eax=WORLD_ENTITIES+game_ref.SLOT*0x6C)
            assert not self.get(ACTIVE_VM)
            p=WORK+0x18
            return {"events":self.events,"matrix_rows_written":sorted(self.matrixWrites),"fraction":self.vector(p)[0],
                    "part":struct.unpack("<H",self.cpu.mem_read(p+0x2A,2))[0],
                    "entity":struct.unpack("<H",self.cpu.mem_read(p+0x28,2))[0],
                    "point": self.vector(p+4)}

        def sparse(self,bone):
            self.events=[]
            self.matrixWrites.clear()
            self.put(ACTIVE_VM,VM)
            self.invoke(TAG_BONE,eax=bone,ecx=self.entity)
            self.put(ACTIVE_VM,0)
            return self.events

    cold=Fixture()
    miss=cold.target((0,200,0),(10,200,0))
    assert miss["events"]==[["broad"]] and not cold.get(DOBJ+4),miss
    first=cold.target()
    first["state"]=cold.state()
    hit=cold.target()
    hit["state"]=cold.state()

    sparse=Fixture()
    one=sparse.sparse(0)
    one_state=sparse.state()
    sparse_first_rows=sorted(sparse.matrixWrites)
    after_sparse=sparse.target()
    after_sparse["state"]=sparse.state()

    def recorded(fixture, start=(0,0,0), end=(10,0,0)):
        result=fixture.target(start,end)
        result["state"]=fixture.state()
        return result

    def sequence(result):
        return [tuple(entry[:2]) for entry in result["events"]]

    cold_order=[("broad",),("vm",21),("game_pose",),("trap",0x79),
                ("alloc",240),("trap",0x7d),("local",),("trap",0x7e),("compose",),("boxes",)]
    warm_order=[("broad",),("vm",21),("game_pose",),("trap",0x79),("boxes",)]
    assert sequence(first)==cold_order and first["matrix_rows_written"]==[0,1]
    assert sequence(hit)==warm_order and not hit["matrix_rows_written"]
    assert hit["state"]==first["state"] and first["part"]==202 and first["point"]==(1.0,0.0,0.0)
    assert one_state["ready_bits"]=="01"+"00"*15 and sparse_first_rows==[0]
    assert one_state["origins"][1] is None
    assert sequence(after_sparse)==[e for e in cold_order if e[0]!="alloc"]
    assert after_sparse["matrix_rows_written"]==[1]
    assert after_sparse["state"]==first["state"]

    child=Fixture()
    child_events=child.sparse(1)
    child_state=child.state()
    child_rows=sorted(child.matrixWrites)
    full_after_child=recorded(child)
    assert child_state["ready_bits"]=="03"+"00"*15 and child_rows==[0,1]
    assert child_events[-2:]==[["compose"],["trap",0x84]]
    assert sequence(full_after_child)==[e for e in cold_order if e[0]!="alloc"]
    assert not full_after_child["matrix_rows_written"] and full_after_child["state"]==first["state"]

    # World placement is recomputed for the trace without touching the model matrices.
    cold.vector(cold.entity+0xE0,(10,0,0))
    cold.vector(cold.entity+0xEC,(0,90,0))
    placed=recorded(cold,(10,0,0),(10,10,0))
    assert placed["part"]==202 and placed["point"]==(10.0,1.0,0.0)
    assert sequence(placed)==warm_order and placed["state"]==first["state"]
    cold.vector(cold.entity+0xE0,(0,0,0))
    cold.vector(cold.entity+0xEC,(0,0,0))
    cold.vector(cold.offsets,(3,0,0))
    assert cold.stamp()==13
    new_stamp=recorded(cold)
    assert sequence(new_stamp)==cold_order and new_stamp["state"]["game_time"]==550
    assert new_stamp["matrix_rows_written"]==[0,1] and new_stamp["point"]==(2.0,0.0,0.0)
    cold.put(STAMP,0xffffffff)
    assert cold.stamp()==1
    wrap=recorded(cold)
    assert sequence(wrap)==cold_order and wrap["state"]["stamp"]==1

    mixed=Fixture()
    mixed.surface()
    no_mask=mixed.target((0,.2,.2),(10,.2,.2))
    assert no_mask["events"]==[["surface_gate"]] and not mixed.get(DOBJ+4)
    mixed.put(mixed.mapping+0x48,1)
    ordinary_surface=recorded(mixed,(0,.2,.2),(10,.2,.2))
    assert sequence(ordinary_surface)[-2:]==[("surfaces",),("group_broad",)],ordinary_surface
    assert ordinary_surface["part"]==202 and abs(ordinary_surface["point"][0]-2.875)<1e-6,ordinary_surface
    near=recorded(mixed,(2.99,.2,.2),(10,.2,.2))
    assert sequence(near)[-3:]==[("trap",0x79),("surfaces",),("group_broad",)] and near["fraction"]<0
    assert ordinary_surface["state"]==near["state"]==first["state"]
    mixed.put(mixed.entity+0xA0,8)
    box_after_surface=recorded(mixed)
    assert sequence(box_after_surface)==warm_order and box_after_surface["state"]==first["state"]

    active=Fixture()
    active.controller()
    controller_first=recorded(active)
    controller_warm=recorded(active)
    assert ["actor_controller"] in controller_first["events"]
    assert sequence(controller_warm)==warm_order
    axes=controller_first["state"]["axes"][1]
    assert abs(axes[2]+0.3007058)<1e-6 and axes==controller_warm["state"]["axes"][1],axes
    active.put(GAME_TIME,600)
    changed_game_time=recorded(active)
    assert sequence(changed_game_time)==warm_order
    assert changed_game_time["state"]["axes"][1]==axes
    assert active.stamp()==13
    changed_stamp=recorded(active)
    assert abs(changed_stamp["state"]["axes"][1][2]+0.5735764)<1e-6
    assert ["actor_controller"] in changed_stamp["events"]
    decaying=Fixture()
    decaying.controller()
    decaying.put(game_ref.ACTORS+0x194,0xffffff9c)
    before_expiry=recorded(decaying)
    decaying.put(GAME_TIME,601)
    warm_expiry=recorded(decaying)
    assert sequence(warm_expiry)==warm_order and decaying.get(game_ref.ACTORS+0x190)==500
    assert warm_expiry["state"]["axes"]==before_expiry["state"]["axes"]
    assert decaying.stamp()==13
    expired=recorded(decaying)
    assert ["actor_controller"] in expired["events"] and decaying.get(game_ref.ACTORS+0x190)==0
    assert expired["state"]["axes"]==first["state"]["axes"]
    expired["controller_start_after"]=decaying.get(game_ref.ACTORS+0x190)
    return {"original_game_sha256":game_hash,"original_engine_sha256":engine_hash,
            "broad_miss":miss,"cold":first,"warm":hit,"one_bone":{"events":one,"state":one_state,
                "matrix_rows_written":sparse_first_rows},
            "full_after_one_bone":after_sparse,"child_with_parent":{"events":child_events,
                "state":child_state,"matrix_rows_written":child_rows},
            "full_after_child":full_after_child,"same_stamp_world_placement":placed,
            "same_game_time_new_stamp":new_stamp,"stamp_wrap":wrap,"surface_no_mask":no_mask,
            "surface_cold":ordinary_surface,"surface_warm_signed":near,"box_after_surface":box_after_surface,
            "actor_controller_cold":controller_first,"actor_controller_warm":controller_warm,
            "actor_controller_game_time_only":changed_game_time,"actor_controller_new_stamp":changed_stamp,
            "actor_controller_expiry_warm":warm_expiry,"actor_controller_expiry_new_stamp":expired}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("game","engine","evidence"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.game,args.engine,args.evidence),indent=2))

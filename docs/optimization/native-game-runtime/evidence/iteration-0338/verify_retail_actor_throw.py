"""Execute bounded retail Actor grenade method paths with controlled engine leaves."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP

SHA="27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"
METHOD=0x200687B0
CHECK,PICKUP=0x200685A0,0x200689C0
ENTITIES=0x2012FA80
STACK,SHIM,ACTOR,EXISTING=0x70000000,0x70010000,0x70020000,0x70024000
STOP=SHIM+0x100
ENTITY_ERROR,RUNTIME_ERROR,CLEAR_TARGET,TRAP=SHIM,SHIM+0x10,SHIM+0x20,SHIM+0x30
GET_VECTOR,GET_STRING=SHIM+0x40,SHIM+0x50
RECOMPUTE,UNLINK_EXISTING,CREATE=0x2005D190,0x2005DE30,0x20025210
PICKUP_EXISTING=0x2005DDB0
PUSH_VECTOR=SHIM+0x60
AIM_OFFSET,CHECK_WEAPON,CHECK_VECTOR=0x20073210,0x2005D2D0,0x2005CBE0
CHOOSE_A,CHOOSE_B,FALLBACK=0x2005CD80,0x2005CCA0,0x2005CE20
SLOT=19


def scenario(raw,*,health=1,selected=1,amount=4,held=False,ref=SLOT,recompute=False,repeat=False,method=METHOD,has_target=False,mode=23,solve=True):
    cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    raw32=lambda offset:struct.unpack_from("<I",raw,offset)[0]
    pe=raw32(0x3c)
    base,size=raw32(pe+52),raw32(pe+80)
    assert base==0x20000000 and size%0x1000==0
    cpu.mem_map(base,size)
    section_count=struct.unpack_from("<H",raw,pe+6)[0]
    optional_size=struct.unpack_from("<H",raw,pe+20)[0]
    for index in range(section_count):
        _,_,rva,n,offset=struct.unpack_from("<8sIIII",raw,pe+24+optional_size+40*index)
        if n:cpu.mem_write(base+rva,raw[offset:offset+n])
    cpu.mem_map(STACK,0x30000)

    def put(address,number):
        cpu.mem_write(address,struct.pack("<I",number))

    def get(address):
        return struct.unpack("<I",cpu.mem_read(address,4))[0]

    def vector(address,values=None):
        if values is not None:cpu.mem_write(address,struct.pack("<3f",*values))
        return struct.unpack("<3f",cpu.mem_read(address,12))

    ent=ENTITIES+SLOT*0x2c8
    for where,target in ((0x200E99F8,ENTITY_ERROR),(0x200E99F0,RUNTIME_ERROR),
                         (0x200E9A90,CLEAR_TARGET),(0x200A4834,TRAP),(0x200E9960,GET_VECTOR),(0x200E9950,GET_STRING),(0x200E99A0,PUSH_VECTOR)):
        put(where,target)
    put(ent+0x108,ACTOR)
    put(ent+0x1d8,health)
    cpu.mem_write(ent+6,struct.pack("<H",SLOT))
    put(ACTOR,ent)
    put(ACTOR+4,ACTOR+0x2000)
    put(ACTOR+0x2034,ACTOR+0x2100 if has_target else 0)
    if has_target:
        put(ACTOR+0x2100,ent)
    cutoff=struct.unpack("<f",cpu.mem_read(0x2009a1bc,4))[0]
    cpu.mem_write(0x2012f968,struct.pack("<f",cutoff+1.0))
    put(ACTOR+0x1164,EXISTING if held else 0)
    put(ACTOR+0x1168,77)
    put(ACTOR+0x116c,13)
    put(ACTOR+0x1170,selected)
    put(ACTOR+0x1174,amount)
    for address,value in ((0x202e05e2,25),(0x202e05e6,23),(0x202e05e8,24)):
        cpu.mem_write(address,struct.pack("<H",value))
    old_at,old_motion=(1.25,2.50,3.75),(4.25,5.50,6.75)
    new_at,new_motion=(7.25,8.50,9.75),(10.25,11.50,12.75)
    vector(ACTOR+0x1178,old_at)
    vector(ACTOR+0x1190,old_motion)
    events=[]

    def observe(cpu,ip,_size,_extra):
        if ip not in (ENTITY_ERROR,RUNTIME_ERROR,CLEAR_TARGET,TRAP,RECOMPUTE,UNLINK_EXISTING,CREATE,GET_VECTOR,GET_STRING,PICKUP_EXISTING,
                      PUSH_VECTOR,AIM_OFFSET,CHECK_WEAPON,CHECK_VECTOR,CHOOSE_A,CHOOSE_B,FALLBACK):
            return
        stack=cpu.reg_read(UC_X86_REG_ESP)
        eax=cpu.reg_read(UC_X86_REG_EAX)
        ecx=cpu.reg_read(UC_X86_REG_ECX)
        edx=cpu.reg_read(UC_X86_REG_EDX)
        stack_bytes=4
        if ip in (ENTITY_ERROR,RUNTIME_ERROR):
            events.append(["entity_error" if ip==ENTITY_ERROR else "runtime_error"])
            cpu.reg_write(UC_X86_REG_EIP,STOP)
            cpu.emu_stop()
            return
        if ip==GET_VECTOR:
            assert get(stack+4)==0
            vector(get(stack+8),(2.0,3.0,4.0))
            events.append(["read_script_vector"])
        elif ip==GET_STRING:
            assert get(stack+4)==1
            cpu.reg_write(UC_X86_REG_EAX,mode)
            events.append(["read_script_mode"])
        elif ip==AIM_OFFSET:
            vector(eax,(0,0,0))
            events.append(["offset"])
        elif ip==CHECK_WEAPON:
            assert get(stack+4)==ACTOR
            cpu.reg_write(UC_X86_REG_EAX,1)
            stack_bytes+=4
            events.append(["check_weapon"])
        elif ip==CHECK_VECTOR:
            stack_bytes+=12
            events.append(["check_vector"])
        elif ip in (CHOOSE_A,CHOOSE_B):
            assert eax==ACTOR+0x1190 and edx==ACTOR+0x1178
            if ip==CHOOSE_B:
                assert get(stack+4)==int(mode==25)
                stack_bytes+=4
            if solve:
                vector(eax,new_motion)
                vector(edx,new_at)
            cpu.reg_write(UC_X86_REG_EAX,int(solve))
            events.append(["choose_a" if ip==CHOOSE_A else "choose_b",solve])
        elif ip==FALLBACK:
            assert get(stack+4)==ACTOR and get(stack+8)==ACTOR+0x1178 and get(stack+16)==ACTOR+0x1190
            stack_bytes+=16
            cpu.reg_write(UC_X86_REG_EAX,0)
            events.append(["fallback"])
        elif ip==PUSH_VECTOR:
            assert get(stack+4)==ACTOR+0x1190
            events.append(["publish_vector",vector(ACTOR+0x1190)])
        elif ip==PICKUP_EXISTING:
            events.append(["pick_up_owned"])
        elif ip==CLEAR_TARGET:
            assert get(stack+4)==ACTOR+0x116c
            token=get(stack+8)
            put(ACTOR+0x116c,token)
            events.append(["store_target" if token else "clear_target",get(ACTOR+0x1170)])
        elif ip==RECOMPUTE:
            assert get(stack+4)==ent+0xe0 and get(stack+8)==ACTOR+0x1184
            assert get(stack+12)==13 and get(stack+20)==1
            if recompute:
                vector(eax,new_at)
                vector(get(stack+16),new_motion)
            cpu.reg_write(UC_X86_REG_EAX,int(recompute))
            stack_bytes+=20
            events.append(["recompute",recompute])
        elif ip==UNLINK_EXISTING:
            events.append(["release_held_entity"])
        elif ip==TRAP:
            assert get(stack+4)==0x42 and get(stack+8)==EXISTING
            events.append(["republish_existing",vector(EXISTING+0xe0),vector(EXISTING+0x2c)])
        elif ip==CREATE:
            assert edx==ent and eax==77
            events.append(["create",vector(get(stack+4)),vector(ecx)])
        cpu.reg_write(UC_X86_REG_EIP,get(stack))
        cpu.reg_write(UC_X86_REG_ESP,stack+stack_bytes)

    cpu.hook_add(UC_HOOK_CODE,observe)
    for _ in range(2 if repeat else 1):
        sp=STACK+0xf000
        put(sp,STOP)
        put(sp+4,ref)
        cpu.reg_write(UC_X86_REG_ESP,sp)
        cpu.emu_start(method,STOP,count=1000)
        assert cpu.reg_read(UC_X86_REG_EIP)==STOP
    return dict(events=events,ammo_remaining=get(ACTOR+0x1174),ready_remaining=get(ACTOR+0x1170),
        target_remaining=get(ACTOR+0x116c),existing_origin=vector(EXISTING+0xe0),
        existing_trajectory_origin=vector(EXISTING+0x20),existing_velocity=vector(EXISTING+0x2c),
        existing_owner_slot=get(EXISTING+0xf8),existing_owner_is_actor=get(EXISTING+0x144)==ent)


def verify(raw):
    observed={
        "null_receiver":scenario(raw,ref=2048),
        "dead_with_prepared_and_held":scenario(raw,health=0,held=True),
        "living_without_preparation":scenario(raw,selected=0),
        "new_using_saved_state":scenario(raw),
        "new_using_recomputed_state":scenario(raw,recompute=True),
        "new_with_zero_counter":scenario(raw,amount=0),
        "reuse_existing_without_ready_flag":scenario(raw,held=True,selected=0,recompute=True),
        "second_new_throw_without_rearm":scenario(raw,repeat=True),
        "check_without_target":scenario(raw,method=CHECK),
        "check_without_ammo":scenario(raw,method=CHECK,has_target=True,amount=0),
        "check_while_holding":scenario(raw,method=CHECK,has_target=True,held=True),
        "check_admits_mode_a":scenario(raw,method=CHECK,has_target=True,mode=23),
        "check_admits_mode_b":scenario(raw,method=CHECK,has_target=True,mode=24),
        "check_admits_alternate_mode_b":scenario(raw,method=CHECK,has_target=True,mode=25),
        "check_refuses_after_fallback":scenario(raw,method=CHECK,has_target=True,mode=23,solve=False),
        "pickup_without_owned_grenade":scenario(raw,method=PICKUP),
        "pickup_held_grenade":scenario(raw,method=PICKUP,held=True),
    }
    expected={
        "null_receiver":(["entity_error"],4,1,13),
        "dead_with_prepared_and_held":(["clear_target"],4,0,0),
        "living_without_preparation":(["runtime_error"],4,0,13),
        "new_using_saved_state":(["recompute","create","clear_target"],3,0,0),
        "new_using_recomputed_state":(["recompute","create","clear_target"],3,0,0),
        "new_with_zero_counter":(["recompute","create","clear_target"],0,0,0),
        "reuse_existing_without_ready_flag":(["recompute","release_held_entity","republish_existing","clear_target"],4,0,0),
        "second_new_throw_without_rearm":(["recompute","create","clear_target","runtime_error"],3,0,0),
        "check_without_target":(["read_script_vector","read_script_mode"],4,1,13),
        "check_without_ammo":(["read_script_vector","read_script_mode"],0,1,13),
        "check_while_holding":(["read_script_vector","read_script_mode"],4,0,13),
        "check_admits_mode_a":(["read_script_vector","read_script_mode","offset","check_weapon","check_vector","choose_a","store_target","publish_vector"],4,1,23),
        "check_admits_mode_b":(["read_script_vector","read_script_mode","offset","check_weapon","check_vector","choose_b","store_target","publish_vector"],4,1,24),
        "check_admits_alternate_mode_b":(["read_script_vector","read_script_mode","offset","check_weapon","check_vector","choose_b","store_target","publish_vector"],4,1,25),
        "check_refuses_after_fallback":(["read_script_vector","read_script_mode","offset","check_weapon","check_vector","choose_a","fallback"],4,0,13),
        "pickup_without_owned_grenade":([],4,1,13),
        "pickup_held_grenade":(["pick_up_owned"],4,1,13),
    }
    for key,entry in observed.items():
        fields=([x[0] for x in entry["events"]],entry["ammo_remaining"],entry["ready_remaining"],entry["target_remaining"])
        assert fields==expected[key],(key,fields)
    old_position,old_velocity=observed["new_using_saved_state"]["events"][1][1:]
    new_position,new_velocity=observed["new_using_recomputed_state"]["events"][1][1:]
    existing=observed["reuse_existing_without_ready_flag"]
    assert old_position==(1.25,2.50,3.75) and old_velocity==(4.25,5.50,6.75)
    assert new_position==(7.25,8.50,9.75) and new_velocity==(10.25,11.50,12.75)
    assert existing["existing_origin"]==existing["existing_trajectory_origin"]==new_position
    assert existing["existing_velocity"]==new_velocity
    assert existing["existing_owner_is_actor"] and existing["existing_owner_slot"]==SLOT
    return observed


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    raw=args.game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    results=verify(raw)
    args.out.write_text(json.dumps(dict(game_sha256=SHA,methods=[hex(CHECK),hex(METHOD),hex(PICKUP)],cases=results,
        scope="Retail handler instructions. Query, allocation, engine publication and VM error leaves are controlled."),indent=2)+"\n",encoding="utf-8")
    print(f"PASS {len(results)} retail actor method cases")


if __name__=="__main__":
    main()

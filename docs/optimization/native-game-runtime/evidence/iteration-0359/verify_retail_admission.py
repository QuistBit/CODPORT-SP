"""Observe the retail segment admission, including strict boundaries and incumbent limits."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
                               UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW)

def load(path,name):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(game,engine,evidence):
    game_data, engine_data=game.read_bytes(),engine.read_bytes()
    game_ref=load(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py","game")
    engine_ref=load(evidence/"iteration-0341/verify_retail_grenade_engine_paths.py","engine")
    assert hashlib.sha256(game_data).hexdigest()==game_ref.GAME_SHA256
    assert hashlib.sha256(engine_data).hexdigest()==engine_ref.ENGINE_SHA256
    fixture=game_ref.Fixture(game_data)
    cpu=fixture.cpu
    engine_ref.map_engine(cpu,engine_data)
    cpu.reg_write(UC_X86_REG_FPCW,0x027f)
    low=(-1,-1,-1); high=(1,1,1)
    cases={
        "crossing":((-2,0,0),(2,0,0),1),
        "crossing_limit_exact":((-2,0,0),(2,0,0),.25),
        "crossing_before_limit":((-2,0,0),(2,0,0),.125),
        "crossing_past_limit":((-2,0,0),(2,0,0),.5),
        "inside_negative":((0,0,0),(.5,0,0),-.02),
        "exit_negative":((0,0,0),(2,0,0),-.02),
        "outside_negative":((-2,0,0),(0,0,0),-.02),
        "boundary_stationary":((-1,0,0),(-1,0,0),1),
        "boundary_through":((-2,1,0),(2,1,0),1),
        "boundary_enter":((-1,0,0),(0,0,0),1),
        "boundary_exit":((0,0,0),(1,0,0),1),
        "boundary_end":((-2,0,0),(-1,0,0),1),
        "corner_touch":((-2,0,0),(0,2,0),1),
        "inside_zero_limit":((0,0,0),(.5,0,0),0),
    }
    block=game_ref.STACK+0xa000
    stk=game_ref.STACK+0xf000
    results={}
    for title,(start,end,limit) in cases.items():
        cpu.mem_write(block,struct.pack("<12f",*start,*end,*low,*high))
        cpu.mem_write(stk,struct.pack("<IIf",game_ref.STOP,block+36,limit))
        for reg,value in ((UC_X86_REG_EBX,block+12),(UC_X86_REG_ECX,block+24),
                          (UC_X86_REG_EDX,block),(UC_X86_REG_ESP,stk)):
            cpu.reg_write(reg,value)
        cpu.emu_start(0x41FAF0,game_ref.STOP,count=4000)
        assert cpu.reg_read(UC_X86_REG_EIP)==game_ref.STOP
        rejection=cpu.reg_read(UC_X86_REG_EAX)
        assert rejection in (0,1)
        results[title]={"start":start,"end":end,"limit":limit,"admitted":rejection==0}
    return {"engine_sha256":engine_ref.ENGINE_SHA256,"game_sha256":game_ref.GAME_SHA256,
            "function":"0x41FAF0","bounds":[low,high],"cases":results}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("engine",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(run(**vars(parser.parse_args())),indent=2))

"""Trace the original ENGINE's skeleton-generation boundaries around GAME work."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EBP,
    UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)

NORMAL, OPPORTUNITY, USER_MOVE = 0x44D0F9, 0x44D200, 0x449140
GAME_MAIN, SEND = 0x2001CD70, 0x44D960
STAMP, BANK, OPEN, RESIDUAL = 0x14E43F4, 0xA8F648, 0x152E934, 0x14F484C
FRAME, TIME, PHASE, CURSOR = 0x202DB254, 0x202DB258, 0x202DC160, 0x202DC168
LAST, HISTORY_INDEX, ERROR_INDEX = 0x152BC78, 0x152BC7C, 0x152BC80
HISTORY, ERRORS = 0x152BC84, 0x152BCAC
ARENA = 0x70080000
VM, SMOOTH, PAUSE, CLIENT, CMD, HUNK = (ARENA+i for i in
    (0x100,0x500,0x580,0x1000,0x1C00,0x4000))

def compare(game_path,engine_path,evidence):
    sys.dont_write_bytecode=True
    sys.path[0:0]=[str(evidence/"iteration-0339"),str(evidence/"iteration-0341")]
    import verify_retail_actor_grenade_reference as g
    import verify_retail_grenade_engine_paths as e
    game,engine=game_path.read_bytes(),engine_path.read_bytes()
    game_hash,engine_hash=(hashlib.sha256(blob).hexdigest() for blob in (game,engine))
    assert game_hash==g.GAME_SHA256 and engine_hash==e.ENGINE_SHA256

    class Fixture(g.Fixture):
        def __init__(self):
            super().__init__(game)
            e.map_engine(self.cpu,engine)
            self.cpu.mem_map(ARENA,0x14000)
            self.events=[]
            self.writes=[]
            self.tsc={0x44D205:1180,0x44D379:1340}
            self.cpu.hook_add(UC_HOOK_MEM_WRITE,self.on_generation,begin=STAMP,end=STAMP+3)
            self.put(VM+0x48,GAME_MAIN)
            self.put(0x13F9DB8,VM)
            self.put(0x13F9DB4,0)
            for address in (0x152E938,0x14E441C):
                self.put(address,SMOOTH)
            self.put(SMOOTH+0x20,1)
            self.put(0x14E440C,PAUSE)
            self.put(PAUSE+0x20,0)
            self.put(0x152DCD8,0)
            self.put(0x14E55E8,0)
            self.put(0x1439370,0)
            self.put(0x152E8E8,CLIENT)
            self.put(0x13F9E38,HUNK)
            self.put(0x885E64,0x10000)
            self.put(0x885E78,0)
            self.put(0x885E8C,0x200)
            self.put(0x885E90,0x800)
            self.put(STAMP,12)
            self.put(BANK,0)
            self.put(TIME,2000)
            self.put(FRAME,40)
            self.put(CURSOR,0)
            self.put(OPEN,0)
            self.put(RESIDUAL,0)

        def on_generation(self,cpu,access,address,size,value,unused):
            assert address==STAMP and size==4
            self.writes.append({"at":f"{cpu.reg_read(UC_X86_REG_EIP):08X}",
                                "from":self.get(STAMP),"to":value & 0xFFFFFFFF})

        def snapshot(self):
            return dict(stamp=self.get(STAMP),bank=self.get(BANK),frame=self.get(FRAME),
                        time=self.get(TIME),open=self.get(OPEN),phase=self.get(PHASE),
                        cursor=self.get(CURSOR),arena=self.get(0x885E90))

        def observe(self,cpu,address,_size,_user):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if address in self.tsc:
                cpu.reg_write(UC_X86_REG_EAX,self.tsc[address])
                cpu.reg_write(UC_X86_REG_EDX,0)
                cpu.reg_write(UC_X86_REG_EIP,address+2)
            elif address==GAME_MAIN:
                cmd=self.get(stack+4)
                row=dict(export=cmd,**self.snapshot())
                self.events.append(row)
                assert self.get(0x13F9DB4)==VM
                if cmd in (6,11,24):
                    if cmd==11:
                        row.update(full=self.get(stack+8),deadline=self.get(stack+12))
                        # Give the next entry a different cursor so both partial
                        # boundaries can be checked without driving the whole game.
                        self.put(PHASE,6)
                        self.put(CURSOR,row["cursor"]+1)
                        self.put(0x885E90,0x440)
                    self.stop_after_call()
                else:
                    assert cmd in (10,22),row
            elif address==SEND:
                self.events.append(dict(send=True,**self.snapshot()))
                self.stop_after_call()

        def run(self,entry,mode,elapsed=0):
            self.events,self.writes=[],[]
            before=self.snapshot()
            stack=g.STACK+0xf000
            self.cpu.mem_write(stack,bytes(0x80))
            cpu=self.cpu
            cpu.reg_write(UC_X86_REG_ESP,stack)
            cpu.reg_write(UC_X86_REG_EBX,0)
            if entry==NORMAL:
                self.put(stack+0x10,g.STOP)
                self.put(stack+0x14,elapsed)
            elif entry==USER_MOVE:
                self.put(stack+0x5C4,g.STOP)
                self.put(stack+0x10,1)
                self.put(stack+0x14,1980)
                self.put(CMD,1980)
                self.put(CLIENT+0x30,1970)
                cpu.reg_write(UC_X86_REG_EBX,CMD)
                cpu.reg_write(UC_X86_REG_EBP,CLIENT)
                # (client - clients) selects valid slot zero.
                self.put(0x152E8E8,CLIENT)
            else:
                self.put(stack,g.STOP)
            try:
                cpu.emu_start(entry,g.STOP,count=10000)
            except Exception as error:
                raise RuntimeError((mode,hex(cpu.reg_read(UC_X86_REG_EIP)),self.events,self.writes)) from error
            assert cpu.reg_read(UC_X86_REG_EIP)==g.STOP
            assert not self.get(0x13F9DB4)
            return dict(mode=mode,before=before,events=self.events,writes=self.writes,after=self.snapshot())

        def budget(self,positive):
            self.put(LAST,1000 if positive else 1180)
            self.put(HISTORY_INDEX,28)
            self.put(ERROR_INDEX,19)
            for i in range(10):
                self.put(HISTORY+4*i,30 if positive else 0)
                self.put(ERRORS+4*i,0)

    def exports(row):
        return [event.get("export","send") for event in row["events"]]

    def value(row):
        return [entry["to"] for entry in row["writes"]]

    f=Fixture()
    start=f.run(NORMAL,"ordinary opener without GAME 11",elapsed=8)
    assert exports(start)==[10,22] and not value(start)
    assert start["after"]["time"]==2050 and start["after"]["stamp"]==12
    f.budget(True)
    partial1=f.run(OPPORTUNITY,"first positive opportunity")
    f.budget(True)
    partial2=f.run(OPPORTUNITY,"second positive opportunity in same logical frame")
    assert exports(partial1)==exports(partial2)==[11]
    assert value(partial1)==[13,14] and value(partial2)==[15,16]
    assert partial1["events"][0]["stamp"]==13 and partial2["events"][0]["stamp"]==15
    assert partial1["events"][0]["full"]==partial2["events"][0]["full"]==0
    assert partial1["events"][0]["deadline"]==partial2["events"][0]["deadline"]==1300
    assert partial1["events"][0]["cursor"]==0 and partial2["events"][0]["cursor"]==1
    assert partial1["after"]["time"]==partial2["after"]["time"]==2050
    for partial in (partial1,partial2):
        assert partial["events"][0]["bank"]==1 and partial["events"][0]["arena"]==0x200
        assert partial["after"]["bank"]==0 and partial["after"]["arena"]==0x200
    user=f.run(USER_MOVE,"between entries, an ordinary usercmd")
    assert exports(user)==[6] and not value(user) and user["events"][0]["stamp"]==16
    assert user["events"][0]["bank"]==1 and user["after"]["time"]==2050
    full=f.run(NORMAL,"full continuation followed by publication",elapsed=42)
    assert exports(full)==[22,11,24,"send"] and value(full)==[17]
    assert full["events"][1]["full"]==1 and full["events"][1]["cursor"]==2
    assert {event["stamp"] for event in full["events"][1:]}=={17}
    assert full["after"]["open"]==0 and full["after"]["time"]==2050

    f.budget(False)
    zero=f.run(OPPORTUNITY,"zero-budget opener and return to client bank")
    assert exports(zero)==[10] and value(zero)==[18]
    assert zero["events"][0]["stamp"]==17 and zero["after"]["time"]==2100
    assert zero["after"]["bank"]==0
    f.budget(False)
    zero_open=f.run(OPPORTUNITY,"zero-budget opportunity on an open frame")
    assert not exports(zero_open) and value(zero_open)==[19]
    assert zero_open["after"]["time"]==2100
    f.put(SMOOTH+0x20,0)
    denied=f.run(OPPORTUNITY,"disabled opportunity")
    assert not exports(denied) and not value(denied)
    assert denied["before"]==denied["after"]

    c=Fixture()
    catchup=c.run(NORMAL,"three full catch-up entries",elapsed=150)
    assert exports(catchup)==[10,22,11,10,11,10,11,24,"send"] and value(catchup)==[13,14,15]
    assert [(event["time"],event["stamp"]) for event in catchup["events"] if event.get("export")==11
            ]==[(2050,13),(2100,14),(2150,15)]
    assert catchup["after"]["open"]==0

    w=Fixture()
    w.put(STAMP,0xfffffffe)
    w.budget(True)
    wrap=w.run(OPPORTUNITY,"partial end wraps without issuing generation zero")
    assert exports(wrap)==[10,11] and value(wrap)==[0xffffffff,0,1]
    assert wrap["events"][-1]["stamp"]==0xffffffff and wrap["after"]["stamp"]==1
    return dict(original_game_sha256=game_hash,original_engine_sha256=engine_hash,
                sequence=[start,partial1,partial2,user,full,zero,zero_open,denied,catchup,wrap])

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("game","engine","evidence"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.game,args.engine,args.evidence),indent=2))

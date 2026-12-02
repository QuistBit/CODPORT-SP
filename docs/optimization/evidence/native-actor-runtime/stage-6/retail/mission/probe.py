"""Run the retail GAME deadline, ENGINE catch-up and CG receipt of a future snapshot."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from zipfile import ZipFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDI,
                               UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP)

GAME = "36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"
ENGINE = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
CG = "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"
UI = "dd0738043c287a923357afe53bf2084fda8dd121ece20fcd57828bf5d8c68a4e"
BASE, SP, STOP, TRAP = 0x70000000, 0x70010000, 0x70008000, 0x70008010


def checked(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected
    return data


def image(data):
    h = struct.unpack_from("<I", data, 60)[0]
    base, = struct.unpack_from("<I", data, h+52)
    size, = struct.unpack_from("<I", data, h+80)
    count, = struct.unpack_from("<H",data,h+6)
    section = h+24+struct.unpack_from("<H",data,h+20)[0]
    mapped = bytearray(size)
    for i in range(count):
        va, n, raw = struct.unpack_from("<III",data,section+40*i+12)
        mapped[va:va+n] = data[raw:raw+n]
    return base, bytes(mapped)


class CPU:
    def __init__(self, base, binary):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        self.uc.mem_map(base, (len(binary)+4095)&~4095)
        self.uc.mem_write(base,binary)
        self.uc.mem_map(BASE,0x20000)
        self.uc.hook_add(UC_HOOK_CODE,lambda _, at, _size, _user:self.hook(at))

    def get(self, at):
        return struct.unpack("<I",self.uc.mem_read(at,4))[0]

    def put(self, at, value):
        self.uc.mem_write(at,struct.pack("<I",value))

    def arg(self, n):
        return self.get(self.uc.reg_read(UC_X86_REG_ESP)+4*n)

    def ret(self,value=0):
        pc = self.arg(0)
        self.uc.reg_write(UC_X86_REG_ESP,self.uc.reg_read(UC_X86_REG_ESP)+4)
        self.uc.reg_write(UC_X86_REG_EAX,value)
        self.uc.reg_write(UC_X86_REG_EIP,pc)

    def run(self,start, end=STOP):
        self.uc.reg_write(UC_X86_REG_ESP,SP)
        self.put(SP,STOP)
        self.uc.emu_start(start,end,count=3000)
        assert self.uc.reg_read(UC_X86_REG_EIP)==end

    def cstr(self,ptr):
        return bytes(self.uc.mem_read(ptr,100)).split(b"\0",1)[0].decode("ascii")


def test_game_engine(game,engine,residual):
    g, s = CPU(0x20000000,game),CPU(0x400000,engine)
    gt,phase,deadline = 0x202DB258,0x202DC160,0x202DBC78
    events=[]
    def event(label): events.append([g.get(gt),label])
    def game_hook(at):
        if at==0x2001E790: event("mission poll")
        elif at==0x200752B0: g.ret(0)  # A plain map path does not match .roq
        elif at==0x2004AD70: g.ret(g.arg(1))  # Only record the format of the map command
        elif at==TRAP:
            command=g.arg(1)
            if command==0x2c:
                assert g.arg(2)==0xffffffff
                event(g.cstr(g.arg(3)))
            elif command==0x29:
                assert g.arg(2)==2
                event(g.cstr(g.arg(3)).strip())
            else: assert command==7
            g.ret()
    g.hook=game_hook
    for a,v in ((gt,2050),(deadline,2000),(0x202DBD08,1),(0x20298CAC,4),
                (0x200A5950,0),(0x202DBD00,0),(0x200A4834,TRAP),(0x2029762C,0)):
        g.put(a,v)
    def poll(full):
        g.put(phase,0)
        g.put(SP+4,full)
        g.put(SP+8,0)
        g.run(0x2001F0C0,0x2001F14A) # Other stages have their own evidence
    def engine_hook(at):
        if at==0x44CEC0:
            assert s.uc.reg_read(UC_X86_REG_ECX)==1
            poll(1)
            s.ret()
        elif at==0x44CE40:
            g.put(gt,g.get(gt)+50)
            s.ret()
        elif at==0x44DA50:
            event("publication")
            s.ret()
    s.hook=engine_hook
    s.put(0x14F484C,residual)
    s.uc.reg_write(UC_X86_REG_ECX,residual)
    s.uc.reg_write(UC_X86_REG_EDI,50)
    s.run(0x44D18B,0x44D1E7)
    assert g.get(deadline)==(0 if residual>=150 else 2100)
    assert [e[1] for e in events].count("openvictoryscreen")==1
    assert any(label=="spmap %s" for _,label in events)==(residual>=150)
    assert events[-1][1]=="publication"
    # Independently enter phase 0 in partial mode on a fresh request
    g.put(0x202DBD08,1);g.put(0x20298CAC,4);g.put(deadline,g.get(gt)-1)
    poll(0)
    assert [e[1] for e in events[-2:]]==["mission poll","openvictoryscreen"]
    return events[:-2]


def test_cgame(cg):
    c=CPU(*cg)
    a,b=0x3010B8B0,0x30114CA4
    render,sequence,old,nxt=0x3011E0A4,0x3010B894,0x3010B8A8,0x3010B8AC
    for at,val in ((a+4,2000),(old,a),(nxt,a),(render,2025),(sequence,6),(0x3010B89C,1),
                   (0x3010B898,1),(0x300657E8,TRAP),(0x300FE24C,1)):
        c.put(at,val)
    rows=[]
    def hook(at):
        if at==TRAP:
            op=c.arg(1)
            if op==0x52: c.put(c.arg(2),2);c.put(c.arg(3),2050)
            elif op==0x53:
                assert c.arg(2)==2 and c.arg(3)==b
                c.put(b+4,2050);c.put(b+0x93f0,7);rows.append("accepted B")
            elif op==0x54:
                assert c.arg(2)==7
                rows.append("receive reliable 7")
            elif op==0x0c:
                assert c.arg(2)==0
                c.uc.mem_write(c.arg(3),b"openvictoryscreen\0")
            elif op==0x7c:
                rows.append([c.cstr(c.arg(2)),c.get(render),c.get(c.get(old)+4),c.get(c.get(nxt)+4)])
            else: assert op==0x92
            c.ret(1)
        elif at in (0x30014990,0x30020340,0x30023C50): c.ret() # no XAnim, other config or audio fixture
        elif at==0x300221EC: c.uc.reg_write(UC_X86_REG_EIP,0x30022371) # skip entity setup after command receipt
        elif at==0x30022090:
            rows.append("transition B")
            c.put(old,c.get(nxt));c.ret()
    c.hook=hook
    c.run(0x30022460)
    assert rows == ["accepted B","receive reliable 7",["victoryscreen",2025,2000,2050]]
    c.run(0x30022460)
    assert len(rows)==3 and c.get(sequence)==7
    c.put(render,2050);c.run(0x30022460)
    assert rows[-1]=="transition B" and len(rows)==4
    return rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument("decoded",type=Path)
    p.add_argument("retail",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    cg=image(checked(args.retail/"cgamex86.dll",CG))
    ui=image(checked(args.retail/"uix86.dll",UI))[1]
    game=checked(args.decoded/"GAME-decoded.bin",GAME)
    engine=checked(args.decoded/"ENGINE-final-fixups.bin",ENGINE)
    assert struct.unpack_from("<I",game,0x1FAE8)[0]==0x2001f0dc
    assert game[0x1F429:0x1F435].startswith(bytes.fromhex("52 0f 31 5a 2b c7"))
    assert ui[0xc976:0xc97b]==bytes.fromhex("bb c4 cf 02 40")
    assert ui[0x2cfc4:0x2cfd2]==b"victoryscreen\0"
    result={"frame_batch":{n:test_game_engine(game,engine,n) for n in (50,100,150)},
            "cg_future_B":test_cgame(cg),"menu":{}}
    for loc in ("english","russian"):
        with ZipFile(args.retail/"main"/f"localized_{loc}_pak0.pk3") as z:
            contents=z.read("ui/victoryscreen.menu")
            lines=contents.decode("latin1").splitlines()
            assert 'cl_paused "1"' in lines[31] and 'cl_paused "0"' in lines[42]
            result["menu"][loc]=hashlib.sha256(contents).hexdigest()
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print("3 original ENGINE/GAME frame batches, 3 partial phase-0 entries, original future/repeated/due CG snapshots and 2 UI menus verified.")


if __name__=="__main__":
    main()

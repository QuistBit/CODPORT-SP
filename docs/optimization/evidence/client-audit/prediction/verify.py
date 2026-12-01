"""Observe the retail SP command ring, prediction selection and camera correction offline."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX as AX, UC_X86_REG_EBX as BX, UC_X86_REG_EIP as IP,
    UC_X86_REG_ESP as SP, UC_X86_REG_ESI as SI, UC_X86_REG_FPCW as FCW,
    UC_X86_REG_FPTAG as FTAG,
)

CG_SHA = "6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"
ENGINE_SHA = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
CG, MEM, STACK, TRAP, AFTER = 0x30000000, 0x70000000, 0x70080000, 0x700F0000, 0x700F0010
A, B, PS, CMD, ERR, EYE = MEM, MEM+0x10000, 0x3011E0B4, 0x3007681C, 0x30125674, 0x3012573C
PS_SIZE = 0x1cf8*4


def require(test, reason):
    if not test:
        raise ValueError(str(reason))


def run(cgpath, engpath):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cg, eng = cgpath.read_bytes(), engpath.read_bytes()
    require(hashlib.sha256(cg).hexdigest() == CG_SHA and hashlib.sha256(eng).hexdigest() == ENGINE_SHA,
            "Unexpected retail binary")
    pe, = struct.unpack_from("<I", cg, 0x3c)
    sections, = struct.unpack_from("<H", cg, pe+6)
    optional, = struct.unpack_from("<H", cg, pe+20)
    size, = struct.unpack_from("<I", cg, pe+24+56)
    cpu.mem_map(CG, (size+0xfff)&~0xfff)
    for number in range(sections):
        _, rva, length, raw = struct.unpack_from("<IIII", cg, pe+24+optional+40*number+8)
        if length:
            cpu.mem_write(CG+rva, cg[raw:raw+length])
    cpu.mem_map(0x400000, (len(eng)+0xfff)&~0xfff)
    cpu.mem_write(0x400000, eng)
    cpu.mem_map(MEM, 0x100000)

    def word(a):
        return struct.unpack("<I", cpu.mem_read(a, 4))[0]

    def put(a, v):
        cpu.mem_write(a, struct.pack("<I", v & 0xffffffff))

    def floats(a, *v):
        cpu.mem_write(a, struct.pack("<"+"f"*len(v), *v))

    def vec(a):
        return list(struct.unpack("<fff", cpu.mem_read(a, 12)))

    def execute(start, end):
        cpu.reg_write(SP, STACK)
        cpu.reg_write(BX, 0)
        cpu.reg_write(SI, 0)
        cpu.reg_write(FCW, 0x37f)
        cpu.reg_write(FTAG, 0xffff)
        cpu.emu_start(start, end, count=90000)
        require(cpu.reg_read(IP) == end, hex(cpu.reg_read(IP)))

    reads, moved, copies, submitted, angles = [], [], [], [], []
    read_id = 0

    def hook(_, pc, size, __):
        nonlocal read_id
        sp = cpu.reg_read(SP)
        if pc == TRAP:
            kind = word(sp+4)
            if kind == 0x56:
                read_id = struct.unpack("<i", cpu.mem_read(sp+8, 4))[0]
                dest = word(sp+12)
                cpu.reg_write(AX, read_id & 0xffffffff)
                # Adapt cdecl to the original ENGINE helper, which takes
                # cmdNumber in EAX and its output pointer at [ESP+4].
                put(sp-8, AFTER)
                put(sp-4, dest)
                cpu.reg_write(SP, sp-8)
                cpu.reg_write(IP, 0x401050)
                return
            if kind == 0x55:
                cpu.reg_write(AX, word(0x142FE18))
            elif kind == 0x47:
                require(word(sp+8) == 0x30125724, "world refdef")
                submitted.append(vec(EYE))
            else:
                raise ValueError(f"Unexpected trap {kind:#x}")
            cpu.reg_write(SP, sp+4)
            cpu.reg_write(IP, word(sp))
        elif pc == AFTER:
            reads.append([read_id, bool(cpu.reg_read(AX))])
            cpu.reg_write(IP, word(sp+4))
            cpu.reg_write(SP, sp+8)
        elif pc == 0x30006710:
            angles.append(word(CMD+20))
            cpu.reg_write(SP, sp+4)
            cpu.reg_write(IP, word(sp))
        elif pc == 0x30007C30:
            # Movement itself is outside this test. Advance only commandTime,
            # which the next genuine iteration must consult; keep old cmd visible.
            moved.append([word(CMD+20), word(CMD), word(CMD+44+20)])
            put(PS, word(CMD))
            cpu.reg_write(SP, sp+4)
            cpu.reg_write(IP, word(sp))
        elif pc in (0x3001EFBB, 0x3001F066, 0x3001F07B):
            obj = cpu.reg_read(SP)+0x68 if pc == 0x3001F066 else PS
            copies.append([hex(pc), word(obj), word(obj+PS_SIZE-4)])

    for va in (TRAP, AFTER, 0x30006710, 0x30007C30, 0x3001EFBB, 0x3001F066, 0x3001F07B):
        cpu.hook_add(UC_HOOK_CODE, hook, begin=va, end=va)
    for a,v in ((0x300657E8, TRAP), (0x300CEB8C, MEM+0x30000), (0x3010B8A8,A),
                (0x3010B8AC,B), (0x301034EC,8), (0x3011E0A4,1050), (0x3011E0A8,1034),
                (A+4,1000), (B+4,1050), (A+8,990), (B+8,1000), (A+8+PS_SIZE-4,0xA),
                (B+8+PS_SIZE-4,0xB), (0x3010B40C,100)):
        put(a,v)
    floats(0x3010B408,100)
    floats(A+8+20,13,24,35)
    floats(B+8+20,10,20,30)
    pred = []
    for name, newest, again in (("no-latest",0,False), ("ring-edge",70,False),
                                ("same-ring-next-draw",70,True), ("early-ring",2,False),
                                ("fixed-edge",70,False), ("fixed-early",2,False)):
        reads.clear()
        copies.clear()
        moved.clear()
        angles.clear()
        fixed = int(name.startswith("fixed-"))
        put(0x301E6DCC,fixed)
        if not again:
            put(0x3012566C, int(name == "ring-edge"))
            put(PS,1000)
            put(PS+PS_SIZE-4,0xC)
            floats(PS+20,13,24,35)
            floats(ERR,0,0,0)
            put(ERR-4,0)
        put(0x142FE18,newest)
        for i in range(max(1,newest-63),newest+1):
            t = {1:1001, 2:1008, 7:1001, 8:1004, 9:1004, 10:1060,
                 68:1016, 69:1016, 70:1024}.get(i, 900)
            dest = 0x142F318+44*(i&63)
            put(dest,t)
            put(dest+20,i)  # Probe tag stored in an unused input field.
        # Begin after stack probing and stop at the tail (or its common epilogue).
        cpu.reg_write(SP,STACK)
        cpu.reg_write(FCW,0x37f)
        cpu.reg_write(FTAG,0xffff)
        stops = []
        def stop(_, pc, size, user):
            stops.append(pc)
            cpu.emu_stop()
        handlers = [cpu.hook_add(UC_HOOK_CODE, stop, begin=a, end=a)
                    for a in (0x3001F438,0x3001F4F7)]
        cpu.emu_start(0x3001EF8F, 0, count=90000)
        for h in handlers:
            cpu.hook_del(h)
        require(stops == [0x3001F438 if newest else 0x3001F4F7], stops)
        ids = [row[0] for row in moved]
        require(ids == ({0:[],70:[8,68,70],2:[2]}[newest]), (name,ids))
        for current, time, previous in moved:
            require(previous == current-1, moved)
        if newest == 70:
            require(reads[0] == [70, True] and [6, False] in reads and [7, True] in reads, reads)
        if name == "ring-edge":
            require(vec(ERR) == [3,4,5] and word(ERR-4) == 1034, vec(ERR))
        require(angles == (list(range(max(1,newest-63),newest+1)) if fixed else []), angles)
        pred.append(dict(case=name, command_reads=len(reads), first_reads=reads[:4],
                         final_reads=reads[-4:], copies=copies.copy(), movement=moved.copy(),
                         fixed_step_viewangle_calls=len(angles), first_viewangle_ids=angles[:2],
                         corrected_vector=vec(ERR), corrected_at_ms=word(ERR-4), final_ps_time=word(PS)))
    cameras=[]
    for now, stamp, pmtype in ((1010,1000,0),(1050,1000,0),(1100,1000,0),(1050,1000,1)):
        put(0x3011E0A4,now)
        put(PS+4,pmtype)
        put(ERR-4,stamp)
        floats(ERR,10,20,30)
        floats(PS+20,100,200,300)
        floats(PS+0xB0,5,45,2)
        execute(0x30025F1C,0x30026027)
        view = vec(EYE)
        expect = [109,218,327] if now == 1010 else [105,210,315] if now == 1050 and pmtype == 0 else [100,200,300]
        require(view == expect and vec(0x30125774) == [5,45,2], (view,expect))
        # Submit that isolated base+correction using the real center-eye scene
        # entry. Eye height, bob and other intervening camera stages are excluded.
        put(STACK+4,0)
        execute(0x30011A90,0x30011BC6)
        require(submitted[-1] == view, submitted)
        cameras.append(dict(cg_ms=now, error_at=stamp, pm_type=pmtype,
                            corrected_base=view, submitted_in_control=submitted[-1],
                            retained_error_at=word(ERR-4)))
    # Hash-verified CG cvar registration tuple used by the conditional branch.
    cvarrec = bytes(cpu.mem_read(0x30065F00,16))
    handle,name,initial,_ = struct.unpack("<IIII",cvarrec)
    require(handle==0x301E8320 and bytes(cpu.mem_read(name,10))==b"cl_paused\0"
            and bytes(cpu.mem_read(initial,2))==b"0\0","paused camera")
    return dict(cgame_sha256=CG_SHA,engine_sha256=ENGINE_SHA,ps_bytes=PS_SIZE,prediction=pred,camera=cameras)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cgame_dll",type=Path)
    p.add_argument("engine_image",type=Path)
    args=p.parse_args()
    results=run(args.cgame_dll,args.engine_image)
    ref=Path(__file__).with_name("observations.json")
    require(results==json.loads(ref.read_text(encoding="utf-8")), "Archived observations differ")
    print("Six native prediction traces and four camera/renderer controls match.")

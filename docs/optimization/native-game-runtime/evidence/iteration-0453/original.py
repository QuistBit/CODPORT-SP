from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0450/provider.py').read_text(encoding="utf-8-sig")
exec(src.split('TRAP=END')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP
out=Path('build/native-game-runtime/iteration-0453')
TRAP=END+256
AFTER=END+272
base=0x71000000
cpu.mem_map(base,0x200000)
put(0x300657e8,TRAP)
put(0x152bc58,base);put(0x152bc5c,0x2c8)
put(0x202db224,base)
assert word(0x403e10+248*4)==0x403d6f
def entity(slot):return base+slot*0x2c8
def cent(slot):return 0x3012adc0+slot*0x178
def view(p):return [word(p+6)&65535,word(p)&255,word(p+0x80),word(p+0x98)]
def hook(_,pc,n,z):
    sp=cpu.reg_read(SP)
    if pc==TRAP:
        assert word(sp+4)==248
        reads.append(word(sp+8))
        put(sp-8,AFTER);put(sp-4,sp+4)
        cpu.reg_write(SP,sp-8)
        cpu.reg_write(IP,0x401a50)
    elif pc==AFTER:
        assert cpu.reg_read(AX)==entity(reads[-1])
        cpu.reg_write(IP,word(sp+4));cpu.reg_write(SP,sp+8)
    elif pc==0x30021ed0:resets.append((word(sp+4)-cent(0))//0x178)
    elif pc==0x300177a0:
        # Only the state copy and validity are under test, omit entity events.
        cpu.reg_write(IP,word(sp));cpu.reg_write(SP,sp+4)
for pc in [TRAP,AFTER,0x30021ed0,0x300177a0]:cpu.hook_add(u.UC_HOOK_CODE,hook,begin=pc,end=pc)
def step(a,b,bp=0,di=0):
    for reg,val in [(SP,STACK),(CW,0x27f),(TAG,0xffff),(BP,bp),(DI,di),(BX,0),(CX,0),(AX,0)]:
        cpu.reg_write(reg,val)
    try:cpu.emu_start(a,b,count=8000000)
    except Exception:
        print(hex(cpu.reg_read(IP)),hex(cpu.reg_read(SP)))
        raise
    assert cpu.reg_read(IP)==b,hex(cpu.reg_read(IP))
def pack(slot):
    step(0x44db30,0x44dc2d,di=entity(slot))
    return word(entity(slot)+0x80)
def actor(slot):
    p=entity(slot)
    put(p+6,slot)
    step(0x2004c2cf,0x2004c350,bp=p)
    assert word(p)&255==11 and word(p+0xc4)==0x4000
    assert vec(p+0xac)==[-15,-15,0] and vec(p+0xb8)==[15,15,72]
    assert pack(slot)==0x68010f
def ordinary(slot,kind,contents,inline=0,flags=0):
    p=entity(slot)
    put(p+6,slot);put(p,kind);put(p+0xc4,contents);put(p+0xa8,inline);put(p+16,flags)
    floats(p+0xac,-15,-15,0,15,15,72)
    return pack(slot)
def free(slot):
    p=entity(slot)
    old=word(p+0x98)
    put(0x202db234,0)
    step(0x200464c0,0x20046520,bp=p)
    assert word(p+0x98)==old+1 and not word(p) and not word(p+0x80)
def membership(p,ids):
    put(p+0x73e8,len(ids))
    for j,k in enumerate(ids):put(p+0x73ec+j*4,k)
def copy_list(ptr,count):
    return [view(word(ptr+i*4)) for i in range(word(count))]
def next_frame(name,ids,reset,solids,items):
    reads.clear();resets.clear()
    snap=U+0x10000 if word(0x3010b8a8)==U else U
    put(0x3010b8ac,snap);membership(snap,ids)
    step(0x300222a4,0x30022337,bp=snap)
    aa=copy_list(0x30074818,0x30074814)
    bb=copy_list(0x30072810,0x30074810)
    assert reads==ids and resets==reset and [x[0] for x in aa]==solids and [x[0] for x in bb]==items,(name,reads,resets,aa,bb)
    for k in ids:assert cpu.mem_read(cent(k)+156,156)==cpu.mem_read(entity(k),156)
    row=dict(name=name,reads=reads.copy(),resets=resets.copy(),solid=aa,items=bb,next=[view(cent(k)+156) for k in ids])
    step(0x30022090,0x30022162)
    row['valid']=[k for k in [0,4,7,9,10,12,16] if word(cent(k)+0x138)]
    assert row['valid']==sorted(set(ids+[0]))
    rows.append(row)
    print(name,reads,resets,aa,bb)
reads=[];resets=[];rows=[]
actor(7)
packing=[]
for m in [0,1,0x10,0x4000,0x8000,0x2000000,0x4000000]:
    put(entity(7)+0xc4,m)
    packing.append([m,pack(7)])
    assert packing[-1][1]==(0x68010f if m&0x200c001 else 0)
actor(7)
assert ordinary(0,1,0x2000000)==0x68010f
assert ordinary(4,2,0)==0
assert ordinary(9,0,0,1,2)==0xffffff
assert ordinary(10,0,0,1)==0xffffff
ordinary(12,13,0x4000000)
actor(16)
# Initial copy fetches every GAME slot, validity is membership only.
membership(U,[0,4,7,9,10,12])
put(STACK+4,U)
step(0x30021f90,0x30022040)
assert reads==list(range(2048))
assert view(cent(16))[1]==11 and not word(cent(16)+0x138)
assert view(cent(7))==view(entity(7)) and word(cent(7)+0x138)
next_frame('membership',[7,4,10,9,12,0,16],[16],[7,10,0,16],[4])
floats(entity(7)+0xc0,24);pack(7)
next_frame('change_height',[7],[],[7],[])
assert rows[-1]['solid'][0][2]==0x68010f and rows[-1]['next'][0][2]==0x38010f
put(cent(7)+0x140,99)
free(7);ordinary(7,2,1)
next_frame('reuse_item',[7],[7],[],[7])
assert not word(cent(7)+0x140)
free(7);actor(7)
next_frame('reuse_actor',[7],[7],[7],[])
put(cent(7)+0x140,99)
put(entity(7)+16,24)
next_frame('teleport',[7],[7],[7],[])
assert word(cent(7)+0x140)==99
next_frame('absent',[],[],[],[])
next_frame('return',[7],[7],[7],[])
put(entity(7)+0xc4,0);pack(7)
next_frame('clear_solid',[7],[],[],[])
put(entity(7)+0xc4,0x4000);pack(7)
next_frame('restore_solid',[7],[],[7],[])
assert rows[-1]['solid'][0][2]==0
# Same class and teleport parity. Only the allocation changes.
free(7);actor(7)
put(entity(7)+16,24);floats(entity(7)+0xc0,24);pack(7)
next_frame('new_generation',[7],[7],[7],[])
assert rows[-1]['solid']==[[7,11,0x38010f,3]]
(out/'original.json').write_bytes((json.dumps(dict(game=pins['game'],cgame=pins['cgame'],engine=engine,packing=packing,initial=2048,frames=rows),indent=2)+'\n').encode())

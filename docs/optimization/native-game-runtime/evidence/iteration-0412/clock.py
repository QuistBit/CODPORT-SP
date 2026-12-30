"""Original ENGINE x86 on a real supplied clip and controlled single-reference definition."""
from pathlib import Path
src=Path(__file__).with_name("original.py").read_text(encoding="utf-8-sig")
exec(src.split('\nsetdef(5)')[0])
import zipfile
def resource(pak,path):
    with zipfile.ZipFile(game.parent/f'main/pak{pak}.pk3') as z:return z.read(path)
data=resource(0,'xanim/player_landing_roll')
script=resource(4,'maps/pathfinder.gsc')
atr=resource(5,'animtrees/animation_rig_parachute.atr')
sha=lambda a:hashlib.sha256(a).hexdigest()
assert sha(script)==json.loads((ev/'iteration-0409/SITES.json').read_text())['sha256']
assert b'%player_landing_roll' in script.splitlines()[1103] and atr.split()[2]==b'player_landing_roll'
assert b'"detach player"' in script.splitlines()[849]
version,frames,bones,flags,fps=struct.unpack('<HHHBH',data[:9])
assert (version,frames,bones,flags,fps)==(14,201,30,0,30)
tail=data[-17:]
assert tail==b'\x01detach player\x00\x93\x00'
mode=sys.argv[3]
assert mode in ('no-owner','uninterrupted','stop')

setdef(2)
asset,parts,source,notes,allocate,tos=0x70003000,0x70003020,0x70003100,0x70003200,0x70016000,0x700070a0
put(definition+8,1,1<<16,0,asset);put(asset+4,parts)
put(parts,frames-1);floats(parts+8,[fps/(frames-1)])
m.mem_write(source,tail)
put(0xa8f648,1);put(0x8d84c8+4*(128+20),definition)
assert m.mem_read(get(0x8d8bf8)+8*word(0x13f9d30)+4,4)==b'end\0'
put(0x8d8bf8,strings)
for k in range(8):put(poolbase+k*68+8,max(0,k-1)+((k+1)<<16))
put(0xa6d000,0)
put(ent+0x134,0x20000)
put(ent+0x98,3)
put(0x202e05fa,50);put(0x202e0598,51)
put(0xa6cef8,0);put(0xa6cf90,tos);put(0xa68e68,tos+32);put(0xa6cfd4,0)
put(0x13f9d30,64)
sent=[];steps=[];used=[];sites=[];no_wait=[]
def hook(cpu,ip,n,_):
    p=reg(SP)
    if ip==allocate:
        assert get(p+4)==18
        return ret(notes)
    if ip==0x45cfa0:
        a=get(p+4)
        assert get(p+8)==0 and get(p+16)==3
        name=bytes(m.mem_read(a,get(p+12)))
        assert name in (b'detach player\0',b'end\0')
        return ret(63 if a==source+1 else 64)
    if ip==0x47ba90:
        if not get(p+4):used.append(get(p+8))
        return
    if ip==0x467f7a:
        assert not reg(AX)&65535
        no_wait.append(tick)
        return
    assert ip==0x4683b0
    sites.append(hex(get(p)))
    assert get(0xa6cf90)==tos+8 and get(tos+12)==1 and get(0xa6cfd4)==1
    assert get(p+12)==1
    payload=word(tos+8)
    sent.append([tick,attempt,get(p+4),get(p+8),payload])
    assert word(strings+8*payload)==1
    # Observe the call. Let ENGINE execute its dispatch and argument cleanup.
for a in (allocate,0x45cfa0,0x4683b0,0x47ba90,0x467f7a):m.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def call(ip,*args):
    put(stack,end,*args)
    m.reg_write(SP,stack)
    try:m.emu_start(ip,end,count=100000)
    except:
        print(hex(reg(IP)),hex(reg(SP)),sent,steps[-1:]);raise
    assert reg(IP)==end and reg(SP)==stack+4
    return reg(AX)
m.reg_write(UC_X86_REG_FPCW,0x27f)
m.reg_write(AX,source)
assert call(0x4781a0,0,parts,allocate)==source+len(tail)
assert get(parts+20)==notes and [word(notes+i*8) for i in range(3)]==[63,64,0]
# Same ENGINE table as the one supplied to GAME at initialization.
for offset,address in [(0x40,0x469bb0),(0x50,0x469eb0),(0x60,0x46a1b0),
                       (0x74,0x46a550),(0x104,0x45fd60),(0x1c0,0x455220)]:
    assert get(0x8d88d0+offset)==address
    if mode!='no-owner' or offset!=0x104:put(0x200e9900+offset,address)
put(0x8d82c4,20)
model(3)
execute("attach",bind,[145,89,94,92])
t=field()
dobj=obj(server_id())
origin,angles=[1.,2.,3.],[0.,0.,0.]
floats(ent+0xe0,[21.,4.,-7.,0.,45.,0.])
index,root,note,argc=1,0,42,4

floats(source+64,origin+angles)
put(tos-24,(20<<16)+1,11,source+76,3,source+64,3,42,1)
put(0xa6cef8,4)
execute('start',0x20037050,[95,'allocate',99,115,109,111])
owner_id=word(dobj+18)
if mode=='no-owner':assert not owner_id
else:
    assert owner_id and owner_id!=slot and call(0x45fd60,slot,0)&65535==owner_id
    assert word(0x9a8e68+owner_id*12+2)==slot
put(0xa6cef8,0)
put(0xa6cf90,tos)
initial=record()
def packed():
    # stable projection of the two server nodes, no pool pointers
    return b''.join(struct.pack('<HH2fHH4f',*state(i)) for i in range(2))
trace=bytearray(bytes.fromhex(initial)+packed())
dt=0x3d4ccccd
for tick in range(1,135):
    m.reg_write(AX,dobj)
    call(0x47cc60,dt)
    for attempt in range(2):
        before=len(sent)
        m.reg_write(CX,dobj)
        resume=call(0x47ccd0,dt,1)
        assert resume in (0,1)
        assert not get(0xa6cfd4) and get(0xa6cf90)==tos
        assert not word(strings+8*63) and not word(strings+8*64)
        steps.append([tick,attempt,resume,used[-1],len(sent)-before,state(1)])
        event=sent[-1] if len(sent)>before else [0]*5
        assert len(sent)-before<=1 and len(used)==len(steps)
        trace.extend(struct.pack('<6I',tick,attempt,resume,used[-1],*event[3:])+packed())
        if not resume:break
        if mode=='stop' and len(sent)==1:
            note=0
            execute('controlled stop after partial',0x20036f60,[109,'free'])
            assert not get(ent+0x29c) and not state(1)[0] and not word(strings+8*42)
    else:raise AssertionError(tick)
assert sent==([[99,0,owner_id,42,63],[134,0,owner_id,42,64],[134,1,owner_id,42,64]] if mode=='uninterrupted' else [[99,0,owner_id,42,63]] if mode=='stop' else [])
assert [s[0] for s in steps if s[2]]==([99,134] if mode=='uninterrupted' else [99] if mode=='stop' else [])
assert no_wait==[x[0] for x in sent]
assert sites==['0x47b3c5','0x47b3c5','0x47b742'][:len(sent)]
result=dict(mode=mode,dispatch_returns=sites,no_waiter_lookup_ticks=no_wait,owner=owner_id,slot=slot,clip_sha256=sha(data),script_sha256=sha(script),atr_sha256=sha(atr),
    metadata=[frames,bones,flags,fps,word(source+15),get(notes+4)],trace_sha256=sha(trace),steps=len(steps),events=sent,
    checkpoints=[s for s in steps if s[0] in (1,98,99,100,133,134)])
(work/f'{mode}.bin').write_bytes(trace)
(work/f'{mode}.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(mode,len(steps),sent,sha(trace))

"""Observe the supplied ENGINE's channel binding, expiry and pose consumption."""
from pathlib import Path
import struct,hashlib,sys,json,zipfile,math
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0438')
sys.path.insert(0,str(ev/'iteration-0431'))
from animated import setup,sources,trace
main=Path(sys.argv[1])
model,rig,clip=sources(main)
def pin(b):return hashlib.sha256(b).hexdigest()
raw=(work.parent/'iteration-0412/uninterrupted.bin').read_bytes()
tape=list(trace('uninterrupted',raw))
print('ticks',len(tape))
src=(ev/'iteration-0431/animated.py').read_text(encoding="utf-8-sig")
start=src[src.index('    a,ns,names,tag=setup(main.parent,rig)'):src.index('    def read(raw):')]
import textwrap
exec(textwrap.dedent(start))
reference=list(indexes)
initial=bytes(u.mem_read(mapping,46))
blending=False
hits=[];released=[];blocks=[];lanes=[]
def intercept(cpu,ip,n,_):
    sp=cpu.reg_read(UC_X86_REG_ESP)
    if ip==0x45cfa0:
        assert a.get(sp+8)==0 and a.get(sp+12)==46 and a.get(sp+16)==11
        block=bytes(cpu.mem_read(a.get(sp+4),46))
        blocks.append(block)
        slot=2 if not blending else 2+8*(len(blocks)%2)
        cpu.mem_write(mapping+(slot-2)*8,block)
        a.stop_after_call(result=slot)
    elif ip==0x45d580:
        released.append(1)
        a.stop_after_call()
    elif ip==0x478fc0:hits.append(1)
    else:lanes.append(ip)
for target in (0x45cfa0,0x45d580,0x478fc0,0x47923e):
    u.hook_add(UC_HOOK_CODE,intercept,begin=target,end=target)
def put_ids(ids0):
    write(idx,'31H',30,*ids0)
def verify(want):
    mask=int.from_bytes(blocks[-1][:16],'little')
    assert list(blocks[-1][16:])==want,(list(blocks[-1][16:]),want)
    assert mask==sum(1<<j for j in set(want) if j!=127)
    return dict(bound=mask.bit_count(),missing=want.count(127),sentinel_bit=mask>>127)
def read(raw):
    for i in (0,1):
        o=0xa6d010+68*(i+1)
        u.mem_write(o+40,raw[32*i+4:32*(i+1)])
    a.put(ns['STAMP'],a.get(ns['STAMP'])+1)
    a.calls=[];lanes.clear()
    try:row,mask,seq=a.read(tag)
    except Exception:
        print(hex(u.reg_read(UC_X86_REG_EIP)),len(hits),len(blocks),a.calls);raise
    assert seq==[120,124,125,126,132] and mask==5
    assert a.calls.count(0x4766e0)==1
    return row
u.mem_write(ids,bytes(7))
u.mem_write(mapping,bytes(46))
original=[201+x for x in reference]
assert reference[1]==2
cases=[
    ('all',reference),
    ('only_target',[2 if i==1 else 127 for i in range(30)]),
    ('all_except_target',[127 if i==1 else j for i,j in enumerate(reference)]),
    ('none',[127]*30),
    ('restored',reference)]
report=[];binary=bytearray()
frames=[r for tick,attempt,resume,r in tape if tick in (0,30,70,98)]
assert len(frames)==4
bind=setup(main.parent,rig)[0].read(tag)[0]
assert len(bind)==64
for case,want in cases:
    put_ids([201+j if j!=127 else 500+i for i,j in enumerate(want)])
    offset=len(hits)
    if offset:write(ids+4,'B',offset)
    rows=[]
    for f in frames:
        rows.append(read(f))
        binary.extend(f)
        binary.extend(rows[-1])
        assert len(hits)==offset+1 and len(blocks)==len(hits)
        verify(want)
        if case=='all':assert blocks[-1]==initial
    if case=='all':full=rows
    if want[1]==2:assert rows==full and len(set(rows))>1
    else:assert rows==[bind]*len(rows)
    report.append(dict(case=case,**verify(want),poses=len(rows),distinct=len(set(rows)),equal_bind=sum(r==bind for r in rows)))
    print(report[-1])
assert len(released)==4

assert ts+122*12<base+0x2000
blending=True
write(tree,'IIHHH',definition,0,1,2,3)
write(definition,'8I',0,3,2,1<<16,0,asset,0,base+0x2000)
a.put(base+0x2004,base+0x2100)
write(base+0x2100,'8I',200,0,0,base+0x2200,pairs,0,0,flags)
def assign(mode):
    want=cases[mode][1]
    return [201+j if j!=127 else 500+i for i,j in enumerate(want)]
mix=[]
for left,right in [(0,0),(1,3),(3,1),(3,3),(2,1)]:
    u.mem_write(ids,bytes(10))
    put_ids(assign(left))
    write(base+0x2200,'31H',30,*assign(right))
    before=len(hits)
    samples=[]
    for f,g in zip(frames,frames[::-1]):
        data=bytearray(f)
        struct.pack_into('<f',data,56,.25)
        o=0xa6d010+68*3
        u.mem_write(o+40,g[36:64])
        write(o+60,'f',.75)
        row=read(bytes(data))
        assert len(hits)==before+2,(len(hits),before)
        samples.append(row)
        binary.extend(data)
        right_state=bytearray(g[32:64]);struct.pack_into('<f',right_state,24,.75)
        binary.extend(right_state)
        binary.extend(row)
    mix.append(dict(left=left,right=right,poses=len(samples),distinct=len(set(samples)),equal_bind=sum(r==bind for r in samples)))
    print(mix[-1])

assert len(hits)==len(blocks)==15
assert len(released)==4
checks=[]
def map_only(case,physical,channels):
    write(ns['ARENA']+0x2200,str(len(physical)+1)+'H',len(physical),*physical)
    put_ids(channels)
    before=len(hits)
    a.invoke(0x478fc0,(obj+0x18,1),eax=definition+16)
    assert len(hits)==len(blocks)==before+1
    want=[physical.index(c) if c in physical and c not in channels[j+1:] else 127 for j,c in enumerate(channels)]
    result=verify(want)
    checks.append(dict(case=case,physical=len(physical),**result))
def real(parts):
    v,n,r=struct.unpack_from('<3H',parts)
    assert v==14
    p=6+19*n
    out=[]
    for i in range(n+r):
        end=parts.index(0,p)
        label=parts[p:end]
        out.append(201+names.index(label) if label in names else 300+i)
        p=end+25
    return out
assert real(rig)==list(range(201,249))
c47=(work.parent/'iteration-0437/joint/vfs/xmodelparts/c471').read_bytes()
map_only('c47',real(c47),original)
assert checks[-1]['bound']==0
map_only('repeated physical',[original[1]]*2,original)
map_only('repeated channel',[original[1]],original[:-1]+[original[1]])
map_only('both',[original[1]]*2,original[:-1]+[original[1]])
print(checks)
record=dict(inputs={'model':pin(model),'parts':pin(rig),'clip':pin(clip),'c471':pin(c47),'trace':pin(raw),
    'game':pin((main.parent/'gamex86.dll').read_bytes()),'engine':pin(Path(sys.argv[2]).read_bytes())},
    one=report,two=mix,mapper=checks,mapper_calls=len(hits),explicit_expiry=len(released),
    private_rows_sha256=pin(binary),private_bytes=len(binary))
(work/'samples.bin').write_bytes(binary)
(work/'ORIGINAL.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')

"""Ordinary movement and view input through supplied GAME and CGAME x86 modules."""
import sys,struct,json,hashlib
from unicorn.x86_const import UC_X86_REG_EBX as BX
from pathlib import Path
import unicorn as u
from unicorn.x86_const import (UC_X86_REG_EIP as IP, UC_X86_REG_ESP as SP, UC_X86_REG_ESI as SI,
    UC_X86_REG_EAX as AX, UC_X86_REG_FPCW as CW, UC_X86_REG_FPTAG as TAG, UC_X86_REG_EDI as DI)
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0442')
pins=json.loads((ev/'iteration-0441/original.json').read_bytes())
cpu=u.Uc(u.UC_ARCH_X86,u.UC_MODE_32)
def load(file,base,digest):
    data=Path(file).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    def get(offset):return struct.unpack_from('<I',data,offset)[0]
    pe=get(60)
    assert get(pe+52)==base
    cpu.mem_map(base,(get(pe+80)+4095)&~4095)
    for i in range(get(pe+6)&65535):
        at=pe+24+(get(pe+20)&65535)+40*i
        rva,size,offset=struct.unpack_from('<III',data,at+12)
        if size:cpu.mem_write(base+rva,data[offset:offset+size])
G,C=0x20000000,0x30000000
load(sys.argv[1],G,pins['game'])
load(sys.argv[2],C,pins['cgame'])
def word(a):return struct.unpack('<I',cpu.mem_read(a,4))[0]
def put(a,n):cpu.mem_write(a,struct.pack('<I',n&0xffffffff))
def vec(a):return list(struct.unpack('<3f',cpu.mem_read(a,12)))
def floats(a,*v):cpu.mem_write(a,struct.pack('<%df'%len(v),*v))
P=0x70000000
E=P+0x10000
U=P+0x20000
M=P+0x80020
STACK=P+0x80000
END=P+0xf0000
cpu.mem_map(P,0x100000)
for a in [G+0x125650,C+0xceb8c]:put(a,E+0x1000)
put(E+0x1000,E+0x2000)
locations={
 'outer':(0x8580,0x7c30),'single':(0x7fd0,0x7680),'angles':(0x6fd0,0x6710),
 'lean':(0x6d30,0x6470),'bound':(0x830a,0x79b9),'ordinary':(0x83e5,0x7a94),
 'pre':(0xcbd0,0xc0a0),'state':(0xb960,0xae30),'posture':(0x7980,0x7030),
 'bounds':(0x5a80,0x5220),'timer':(0x832c,0x79db),'adjacent':(0xd590,0xca50)}
sites={base+pair[j]:name for name,pair in locations.items() for j,base in enumerate([G,C])}
def state():
    return dict(lean=vec(P+0x40)[0],time=word(P),mode=word(P+4),flags=word(P+12),timer=word(P+16),origin=vec(P+20),
        velocity=vec(P+32),ground=word(P+0x54),view=vec(P+0xb0),
        delta=[word(P+0x48+j*4) for j in range(3)],axes=list(cpu.mem_read(M+24,3)),acc=vec(P+0x364))
def observe(_,pc,size,user):
    name=sites[pc]
    route.append([name,state()])
    if name=='ordinary' or name=='outer' and word(P+4) in (2,3):
        cpu.emu_stop()
trace_hits=[]
def collision(_,pc,size,user):
    sp=cpu.reg_read(SP)
    floats(word(sp+4),fraction)
    trace_hits.append(word(P+4))
    cpu.reg_write(IP,word(sp))
    cpu.reg_write(SP,sp+4)
for a in (G+0x42b00,END+128):cpu.hook_add(u.UC_HOOK_CODE,collision,begin=a,end=a)
for a in sites:cpu.hook_add(u.UC_HOOK_CODE,observe,begin=a,end=a)
def init(mode):
    cpu.mem_write(P,bytes(0x11000))
    cpu.mem_write(M,bytes(0x120))
    put(P,1000);put(P+4,mode);put(P+16,70)
    floats(P+20,11,22,33);floats(P+32,7,-8,9)
    floats(P+0xb0,12,23,34);floats(P+0x364,1,2,3)
    put(P+0xe4,100 if mode<4 else 0)
    put(P+0x54,8)
    floats(P+0x300,-15,-15,0);floats(P+0x30c,15,15,72)
    floats(P+0xc0,60);put(P+0xbc,60)
    for i,k in enumerate([256,512,1024]):put(P+0x48+4*i,k)
    put(P+0xc8,60);put(P+0x324,11);put(P+0x328,40)
    put(M,P);put(M+0x118,END+128)
    put(M+0x5c,0x200c011)
def step(base,cmdtime=1050,angles=(8192,48640,0),flags=0,buttons=0,linked=True,fixed=0):
    global route
    route=[]
    put(M+4,cmdtime);put(M+8,buttons)
    for i,k in enumerate(angles):put(M+12+4*i,k)
    cpu.mem_write(M+24,bytes([80,41,20]))
    put(P+12,flags)
    put(M+0x108,int(bool(fixed)));put(M+0x10c,fixed)
    put(0x202bd46c,int(bool(fixed)));put(0x20294c8c,fixed)
    put(STACK,END)
    for r,val in ((SP,STACK),(SI,M),(CW,0x27f),(TAG,0xffff)):cpu.reg_write(r,val)
    start=C+0x7c30
    stop=END
    if base==G:
        put(P+4,99)
        put(E+0x294,E+0x400 if linked else 0)
        put(E+0x13c,0x200c011)
        put(STACK+0x14,P);put(STACK+0x18,U)
        cpu.mem_write(U,bytes(cpu.mem_read(M+4,44)))
        cpu.reg_write(BX,E);cpu.reg_write(SI,P)
        start=G+0x12514
        stop=G+0x1265a
    try:cpu.emu_start(start,stop,count=120000)
    except Exception:
        print(hex(cpu.reg_read(IP)),[k for k,s in route],state())
        raise
    end=cpu.reg_read(IP)
    assert end in (stop,base+locations['ordinary'][int(base==C)],base+locations['outer'][int(base==C)]),hex(end)
    return state(),route
for both,expected in [((1,1),2),((1,0),2),((0,1),3)]:
    init(1)
    put(P+0x7444,both[0]);put(P+0x7448,both[1])
    out,events=step(G)
    assert out['mode']==expected and [x[0] for x in events]==['outer']
cases=[
    ('live',1,1050,8192,0,0,0),
    ('pitch_high',1,1050,20000,0,0,0),
    ('pitch_low',1,1050,44000,0,0,0),
    ('left',1,1050,8192,0x1000,0,0),
    ('right_air',1,1050,8192,0x2000,0,0),
    ('left_denied',1,1050,8192,0x1000,0x100000,0),
    ('dead',5,1050,20000,0x2000,0,0),
    ('split',1,1100,8192,0x1000,0,0),
    ('fixed',1,1050,8192,0x2000,0,8),
    ('expired',1,1070,8192,0,0,0),
    ('same_time',1,1000,8192,0,0,0),
    ('past',1,990,8192,0,0,0),
    ('held_input',1,1050,8192,0x1000,0x4000,0),
    ('free',0,1050,8192,0,0,0),
    ('free_dead',4,1050,8192,0,0,0)]
def paired(case):
    label,mode,t,pitch,buttons,flags,fixed=case
    found=[]
    for base in (G,C):
        init(mode)
        if label=='right_air':put(P+0x54,2047)
        out,route=step(base,t,(pitch,48640,0),flags,buttons,mode in [1,5],fixed)
        found.append((out,route))
    assert found[0]==found[1],(label,found[0][0],found[1][0])
    return found[0]
rows=[]
for item in cases:
    out,seen=paired(item)
    label,mode,t,pitch,buttons,flags,fixed=item
    names=[k for k,s in seen]
    times=[s['time'] for k,s in seen if k=='angles']
    assert out['mode']==mode and out['time']==max(1000,t)
    assert out['origin']==[11,22,33] and out['velocity']==[7,-8,9] and out['acc']==[1,2,3]
    assert out['timer']==(max(0,1070-t) if t>1000 and mode in (1,5) else 70)
    if mode in (1,5):
        cycle=['single','pre','angles','lean','bound','state','posture','bounds','timer','adjacent']
        assert names==['outer']+cycle*len(times)
        assert out['ground']==(2047 if times else 8)
    else:
        assert names==['outer','single','pre','angles','lean','ordinary']
    expected=([12,23,34] if mode>=4 or not times else
              [{8192:46.40625,20000:87.890625,44000:-87.890625}[pitch],-90,5.625])
    assert out['view']==expected and out['delta'][1:]==[512,1024]
    assert out['delta'][0]==({20000:-4000,44000:-60000}.get(pitch,256)&0xffffffff if mode<4 else 256)
    assert out['axes']==([0,0,0] if mode>=4 or flags&0x4000 else [80,41,20])
    assert (out['lean']!=0)==(label in ('left','right_air','split','fixed'))
    assert len(times)=={'fixed':7,'split':2,'expired':2,'same_time':0,'past':0}.get(label,1)
    rows.append(dict(case=label,input=list(item[1:]),substeps=times,ordinary=mode in (0,4),
                     state=out,observations=len(seen)))
def chain(base):
    init(1)
    result=[]
    for j,(health,linked,mode) in enumerate([(100,1,1),(0,1,5),(100,1,1),(100,0,0)]):
        put(P+0xe4,health)
        if base==C:put(P+4,mode)
        out,route=step(base,1050+50*j,(1024*(j+1),48640,0),buttons=0x1000 if j==0 else 0,linked=linked)
        assert out['mode']==mode and out['ground']==2047
        assert out['velocity']==[7,-8,9] and out['origin']==[11,22,33]
        assert out['view'][0]==[7.03125,7.03125,18.28125,23.90625][j]
        assert (out['lean']!=0)==(j==0)
        result.append((out,route))
    return result
a=chain(G)
assert a==chain(C)
assert not trace_hits
fraction=.25
edge=[]
for base in (G,C):
    for mode in [1,5]:
        init(mode)
        floats(P+0x40,.5)
        out,route=step(base,buttons=0x2000)
        edge.append([mode,out['lean'],len(trace_hits)])
assert trace_hits==[5,5] and edge==[[1,0.6428571343421936,0],[5,0.1339745968580246,1],
                                  [1,0.6428571343421936,1],[5,0.1339745968580246,2]]
# Check rounding of the residual lean clip against a changing controlled fraction.
clips=[]
for fraction in [0,.015625,.25,.5,.75,1]:
    for value in [-.5,.5]:
        readings=[]
        for base in (G,C):
            init(5)
            floats(P+0x40,value)
            previous=len(trace_hits)
            out,route=step(base,buttons=0x2000)
            assert trace_hits[previous:]==[5]
            readings.append(out['lean'])
        assert readings[0]==readings[1]
        clips.append([fraction,value,readings[0]])
summary=dict(paired=len(rows),selection_only=3,chain=[s['mode'] for s,r in a],
    substeps=sum(len(r['substeps']) for r in rows),bound=sum(len(r['substeps']) for r in rows if not r['ordinary']),
    observations=sum(r['observations'] for r in rows),transition_observations=sum(len(r) for s,r in a))
result=dict(experiment='E0444',unicorn=u.__version__,game=pins['game'],cgame=pins['cgame'],
    residual=edge,clips=clips,summary=summary,rows=rows,chain=[s for s,r in a])
(work/'original.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(summary)

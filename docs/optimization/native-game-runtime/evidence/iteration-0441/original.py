"""Exercise retail client snapshot, prediction, linked view and ENGINE feedback in one x86 address space."""
import sys, runpy, textwrap, unicorn
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0441')
d=Path('docs/optimization/native-game-runtime/evidence')
helper=Path('docs/optimization/evidence/client-audit/prediction/verify.py')
loader=d/'iteration-0341/verify_retail_grenade_engine_paths.py'
src=helper.read_text(encoding="utf-8-sig")
exec(src.split('def run(')[0])
cpu=Uc(UC_ARCH_X86,UC_MODE_32)
cg,eng=[Path(x).read_bytes() for x in sys.argv[1:3]]
reference=runpy.run_path(str(loader))
assert hashlib.sha256(cg).hexdigest()==CG_SHA
assert hashlib.sha256(eng).hexdigest()==reference['ENGINE_SHA256']
exec(textwrap.dedent(src[src.index('    pe, ='):src.index('    cpu.mem_map(0x400000')]))
reference['map_engine'](cpu,eng)
cpu.mem_map(MEM,0x100000)
exec(textwrap.dedent(src[src.index('    def word('):src.index('    def execute(')]))
def invoke(start,end):
    cpu.reg_write(SP,STACK)
    cpu.reg_write(FCW,0x27f)
    cpu.reg_write(FTAG,0xffff)
    try:cpu.emu_start(start,end,count=260000)
    except Exception:
        print(hex(cpu.reg_read(IP)),visits[-10:])
        raise
    assert cpu.reg_read(IP)==end,hex(cpu.reg_read(IP))
DISPATCH=0x401a50
TABLE=0x403e10
IN=0x142fe4c
OUT=0x142f304
assert [word(TABLE+i*4) for i in (83,85,86,251)]==[0x402a83,0x402ac2,0x402add,0x403dba]
tape=(w.parent/'iteration-0436/samples.bin').read_bytes()
assert hashlib.sha256(tape).hexdigest()=='50883ffe67bc19c80d774fa45245c6a72342cdfe604c287ebd3515d0a484f1f8'
x,y=[r[-3:] for r in struct.iter_unpack('<33f',tape)][-2:]
assert x!=y
visits=[];submitted=[];motion=[];reads=[]
def trace(_,ip,size,unused):
    sp=cpu.reg_read(SP)
    if ip==TRAP:
        kind=word(sp+4)
        assert kind in (85,86,251),kind
        if kind==251:submitted.append(vec(word(sp+8)))
        if kind==86:reads.append(word(sp+8))
        # Bridge cdecl varargs to the original dispatcher's pointer to the argument block.
        put(sp-8,AFTER)
        put(sp-4,sp+4)
        cpu.reg_write(SP,sp-8)
        cpu.reg_write(IP,DISPATCH)
    elif ip==AFTER:
        cpu.reg_write(IP,word(sp+4))
        cpu.reg_write(SP,sp+8)
    elif ip in (0x30006710,0x30007c30):
        if ip==0x30007c30:
            motion.append([word(PS+4),word(CMD),vec(PS+0x364)])
            put(PS,word(CMD))
        cpu.reg_write(SP,sp+4)
        cpu.reg_write(IP,word(sp))
    else:
        visits.append(ip)
        if ip in (0x3001f07b,0x3001ed82):
            assert cpu.mem_read(PS,PS_SIZE)==cpu.mem_read(B+8,PS_SIZE)
for a in (TRAP,AFTER,0x30006710,0x30007c30,0x3001efbb,0x3001f066,0x3001f07b,0x3001ed82,
          0x3001f0a1,0x300259f0,0x30025ac3,0x30025c18,0x403dba,0x401140,0x401050):
    cpu.hook_add(UC_HOOK_CODE,trace,begin=a,end=a)
for a,v in ((0x300657e8,TRAP),(0x300ceb8c,MEM+0x30000),(0x3010b8a8,A),(0x3010b8ac,B),
            (0x301034ec,8),(0x3011e0a8,1034),(0x3010b40c,100),(0x1426e6c,11),
            (0x142fe38,1),(0x143722c,0),(0x142f2a8,0),(0x1437230,0),(0x301e6dcc,0)):
    put(a,v)
floats(0x3010b408,100)
for j,t in enumerate((1001,1020),1):
    dest=0x142f318+j*44
    cpu.mem_write(dest,bytes(44))
    put(dest,t)
    put(dest+20,j)
def get(dest,number):
    for j,k in enumerate([AFTER+16,STACK+32,0,0,0,0,0,0,83,number,dest]):put(STACK+4*j,k)
    invoke(DISPATCH,AFTER+16)
    assert cpu.reg_read(SP)==STACK+4
    return cpu.reg_read(AX)
GAME=MEM+0x20000
SV=MEM+0x50000
MSG=MEM+0x34000
BUF=MEM+0x60000
CL=STACK+0x24
widths={hex(word(0x5379b4+i*12)):word(0x5379b8+i*12) for i in [1,28,85,86,87]}
assert widths=={'0x4':8,'0x70':24,'0x364':0,'0x368':0,'0x36c':0}
messages=[]
def transfer(t,synthetic=True):
    # Existing GAME client in slot zero, positive server entity control.
    put(0x152e8e8,SV);put(SV+0x464,MEM+0x33000)
    put(0x152bc64,GAME);put(0x152bc68,0x8000)
    cpu.reg_write(AX,SV)
    invoke(0x44d800,0x44d85b)
    assert cpu.mem_read(SV+0x46c,PS_SIZE)==cpu.mem_read(GAME,PS_SIZE)
    cpu.mem_write(MSG,bytes(32))
    put(MSG+8,BUF);put(MSG+12,0x10000)
    put(0x13f9e60,MEM+0x35000)
    put(STACK,AFTER+16);put(STACK+4,MSG);put(STACK+8,0);put(STACK+12,SV+0x46c)
    invoke(0x43e110,AFTER+16)
    bits=word(MSG+24)
    assert word(MSG)==0 and bits>99
    put(MSG+24,0)
    put(STACK,AFTER+16);put(STACK+4,0);put(STACK+8,CL)
    cpu.reg_write(BX,MSG)
    invoke(0x43e800,AFTER+16)
    assert word(MSG+24)==bits and word(MSG+20)<=word(MSG+16),(word(MSG+24),bits)
    if synthetic:assert cpu.mem_read(CL,PS_SIZE)==cpu.mem_read(GAME,PS_SIZE)
    messages.append(bits)
    put(CL-20,1);put(CL-16,0);put(CL-12,t);put(CL-8,11);put(CL-4,0)
    cpu.mem_write(CL+PS_SIZE,bytes(12))
    invoke(0x40fa1c,0x40fa43)
    assert cpu.mem_read(IN,PS_SIZE)==cpu.mem_read(CL,PS_SIZE)
def snapshot(dest,t,mode,angles,mask):
    cpu.mem_write(GAME,bytes(PS_SIZE))
    put(GAME,1000);put(GAME+4,mode);put(GAME+0x70,mask)
    floats(GAME+0x364,*angles)
    floats(GAME+0xb0,11,-22,3)
    floats(GAME+20,*([10,20,30] if dest==A else [20,30,40]))
    for j,k in enumerate([256,512,1024]):put(GAME+0x48+4*j,k)
    transfer(t)
    assert get(dest,11)==1 and word(dest+4)==t
    assert cpu.mem_read(dest+8,PS_SIZE)==cpu.mem_read(GAME,PS_SIZE)
assert get(A,10)==0
put(0x142fe38,0)
assert get(A,11)==0
put(0x142fe38,1)
rows=[]
def draw(label,mode,t,first=x,last=y,mask=0,prior=1000,newest=2,again=False,amode=None,cold=False,coupled=False):
    if not again:
        if not coupled:
            snapshot(A,prior,mode if amode is None else amode,first,0)
            snapshot(B,1050,mode,last,mask)
        put(PS,1000);put(PS+4,0);put(PS+PS_SIZE-4,12)
        floats(PS+20,10,20,30)
        floats(PS+0x364,1,2,3)
        floats(ERR,0,0,0);put(ERR-4,0)
    for seen in [visits,submitted,motion,reads]:seen.clear()
    put(0x3012566c,int(not cold))
    previous=bytes(cpu.mem_read(PS,PS_SIZE))
    put(0x3011e0a4,t)
    put(0x142fe18,newest)
    stops=[]
    def stop(_,pc,size,unused):
        stops.append(pc)
        cpu.emu_stop()
    hooks=[cpu.hook_add(UC_HOOK_CODE,stop,begin=a,end=a) for a in (0x3001f438,0x3001f4f7)]
    cpu.reg_write(SP,STACK);cpu.reg_write(FCW,0x27f);cpu.reg_write(FTAG,0xffff)
    try:cpu.emu_start(0x3001ef8f,0,count=260000)
    except Exception:
        print(hex(cpu.reg_read(IP)),visits[-10:])
        raise
    for h in hooks:cpu.hook_del(h)
    assert len(stops)==1,(stops,hex(cpu.reg_read(IP)))
    if not newest:assert cpu.mem_read(PS,PS_SIZE)==previous
    acc=vec(PS+0x364)
    before=vec(PS+0xb0)
    sentinel=[71.,72.,73.]
    floats(OUT,*sentinel)
    invoke(0x30025f17,0x30025f68)
    after=vec(PS+0xb0)
    expected_mode=mode if newest or again else 0
    assert word(PS+4)==expected_mode and vec(PS+0x364)==acc
    blend=bool(newest and mode in (1,5))
    allowed=expected_mode==1 and not (mask&0x2c000)
    copies=[v for v in visits if v in (0x3001efbb,0x3001f066,0x3001f07b,0x3001ed82)]
    assert copies==([0x3001efbb] if cold else [])+([0x3001f066,0x3001f07b] if newest else [])+([0x3001ed82] if blend else []),copies
    assert visits.count(0x401050)==len(reads)==(67 if newest else 1)
    assert len(motion)==int(bool(newest))
    fraction=None
    if newest:
        assert motion[0]==[mode,1020,acc],motion
        expected=last
        if blend and prior<1050:
            fraction=(t-prior)/(1050-prior)
            def lerp(a,b):
                if b-a>180:b-=360
                if b-a< -180:b+=360
                return a+fraction*(b-a)
            expected=list(map(lerp,first,last))
        assert max(abs(u-v) for u,v in zip(expected,acc))<0.00005,(label,expected,acc)
        if not coupled:assert vec(PS+20)==[a+10*(fraction if fraction is not None else 1) for a in (10,20,30)]
        else:
            assert max(abs((u+v)/2-p) for u,v,p in zip(vec(A+28),vec(B+28),vec(PS+20)))<0.0001
    assert vec(0x30125774)==after
    assert len(submitted)==visits.count(0x403dba)==int(allowed)
    assert vec(OUT)==(submitted[0] if allowed else sentinel)
    if allowed:
        for j,k in enumerate([256,512,1024]):
            expected=(after[j] if j<2 else before[j])-word(PS+0x48+4*j)*360/65536
            assert abs(submitted[0][j]-expected)<0.0001
    else:assert after==before
    dest=MEM+0x40000
    cpu.reg_write(SI,dest)
    invoke(0x40ae90,0x40aeeb)
    packed=[word(dest+8+j*4) for j in range(3)]
    def short(a):
        scale=struct.unpack('<f',cpu.mem_read(0x55b67c,4))[0]
        return int(a*scale)&65535
    assert packed==list(map(short,vec(OUT))),(label,packed,vec(OUT),list(map(short,vec(OUT))))
    rows.append(dict(case=label,serverA=prior,serverB=1050,draw=t,modeA=amode if amode is not None else mode,
        modeB=mode,predicted=expected_mode,mask=mask,newest=newest,refresh=not again,
        cold=cold,reads=len(reads),movement_calls=len(motion),ps_copy_sites=[hex(j) for j in copies],
        fraction=fraction,trap251=len(submitted),command_words_checked=len(packed),
        from_GAME=coupled,synthetic_angles=acc if not coupled and first!=x else None))
draw('start',1,1000,cold=True)
draw('step',1,1010,again=True)
draw('mid',1,1025,again=True)
draw('repeat',1,1025,again=True)
draw('no-latest-after-linked',1,1025,newest=0,again=True)
draw('end',1,1050,again=True)
draw('no-latest-free-baseline',1,1025,newest=0)
draw('free',0,1025)
draw('dead',5,1025)
draw('enter',1,1025,amode=0)
draw('leave',0,1025,amode=1)
for m in (0x4000,0x8000,0x20000):draw('blocked-'+hex(m),1,1025,mask=m)
draw('early',1,990)
draw('late',1,1060)
draw('equal',1,1025,prior=1050)
draw('reverse',1,1025,prior=1100)
draw('wrap',1,1025,(170,-170,10),(-170,170,30))
draw('exact',1,1025,(0,0,0),(180,-180,720))
def original_frames():
    prefix=(d/'iteration-0440/original.py').read_text(encoding="utf-8-sig").split('exec(probe+body3,scope)')[0]
    values={}
    saved=sys.argv
    try:
        sys.argv=[saved[0],saved[3],saved[2]]
        exec(prefix,values)
        env=values['scope']
        hook=values['probe'].replace('publish_events=[]','publish_events=[];frames=[]').replace(
            'publish_events.append((ip,state()))\nfor address','publish_events.append((ip,state()))\n        frames.append(bytes(m.mem_read(client,0x73e0)))\nfor address')
        exec(hook+values['body3'],env)
    finally:
        sys.argv=saved
    assert env['samples']==tape and len(env['frames'])==7
    return env['frames'],values['previous']['game']
frames,gamesha=original_frames()
linked=[]
for n,frame in enumerate(frames):
    cpu.mem_write(GAME,frame)
    dest=A if n in [0,5] else B
    transfer(1000 if dest==A else 1050,False)
    assert get(dest,11)==1 and cpu.mem_read(dest+8,PS_SIZE)==frame
    linked.append(dict(index=n,mode=word(dest+12),ps_equal=True))
    if n in (1,6):
        assert word(A+12)==word(B+12)==1
        assert word(B+8+0x70)&0x2c000==0
        draw("game-pair-"+str(n),1,1025,vec(A+8+0x364),vec(B+8+0x364),coupled=True)
def lf(p):return hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
summary=dict(cases=len(rows),snapshot_ok=len(messages),stale_or_invalid=2,
             movement_calls=sum(r['movement_calls'] for r in rows),ring_reads=sum(r['reads'] for r in rows),
             ps_bytes=PS_SIZE,prediction_copies=sum(len(r['ps_copy_sites']) for r in rows),
             trap251=sum(r['trap251'] for r in rows),command_words=sum(r['command_words_checked'] for r in rows))
report=dict(experiment='E0443',engine=reference['ENGINE_SHA256'],cgame=CG_SHA,unicorn=unicorn.__version__,
            samples=hashlib.sha256(tape).hexdigest(),helpers={p.as_posix():lf(p) for p in (loader,helper,d/'iteration-0440/original.py',d/'iteration-0436/original.py')},
            game=gamesha,actual_ps=linked,summary=summary,widths=widths,message_bits=messages,rows=rows)
(w/'original.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print(summary)

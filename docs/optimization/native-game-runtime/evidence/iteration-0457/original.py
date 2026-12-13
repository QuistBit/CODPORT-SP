"""Normal scripted record across a root binding. Local images and private sample rows only."""
from pathlib import Path
import math,sys,struct,json,hashlib
from unicorn.x86_const import UC_X86_REG_ESI as SI
evidence=Path("docs/optimization/native-game-runtime/evidence")
wd=Path("build/native-game-runtime/iteration-0457")
loader=(evidence/"iteration-0412/original.py").read_text(encoding="utf-8-sig").split("\ndef run(label")[0]
loader=loader.replace("109,111,115,145","109,111,115,134,145")
loader=loader.replace("exec(src.split", """src=src.replace('exec(src.split', '''src=src.replace('m.mem_read(ent+0x12d,1)[0]==requested','publish_probe()')
exec(src.split''')
exec(src.split""")
reference=(evidence/"iteration-0435/math.py").read_text(encoding="utf-8-sig")
exec("def frame"+reference.split("def frame")[1].split("def split")[0])
source=r"""
parent=ent+712
m.mem_write(parent,bytes(712));put(parent+6,slot+1)
name,vec,link=0x70016400,0x70016420,0x70016500
put(name,0)
origin,angles,current,parents=case
floats(vec,[4,-7,11,23,-34,19]);floats(ent+0xe0,current)
rate=47.
floats(ent+0x2bc,[rate])
def rawat(a,n):return bytes(m.mem_read(a,n))
def f(a,n):return struct.unpack('<%df'%n,rawat(a,4*n))
def pack(*parts):
    if mode!="detach":return
    for x in parts:buf.extend(x if isinstance(x,bytes) else struct.pack('<%df'%len(x),*x))
def invoke(ip,*args):
    events.clear();put(stack,end,*args)
    m.reg_write(SP,stack)
    try:m.emu_start(ip,end,count=500000)
    except:
        print(hex(reg(IP)),events,trace_log);raise
    assert reg(IP)==end and reg(SP)==stack+4,(hex(reg(IP)),events)
typ=4 if implicit else 7
m.mem_write(ent,bytes([typ]))
put(0x200a597c,0x7001600c)
publications=[];ticks=[];thinks=[];writes=[];poses=[]
def turn():
    frame=61+len(ticks)
    put(0x202db254,frame,frame*50)
    put(ent+0x1a4,frame*50,1)
    start=len(publications)
    m.reg_write(AX,ent);invoke(0x2001ef10)
    calls=list(events)
    assert thinks[-1]==frame and len(thinks)==len(ticks)+1 and not get(ent+0x1a4)
    m.reg_write(AX,ent);invoke(0x2001ef10)
    assert not events and len(thinks)==len(ticks)+1 and len(writes)==len(thinks)
    ticks.append(dict(frame=frame,entries=2,body=1,think=1,events=calls,count=len(publications)-start))
    events[:]=calls
def publish_probe():
    assert f(ent+0x20,3)==f(ent+0xe0,3) and f(ent+0x44,3)==f(ent+0xec,3)
    poses.append(f(ent+0xe0,6))
    publications.append([get(ent+0x14),get(ent+0x38),int(bool(get(ent+0x29c)))])
    return True
trace_log=[];samples=[];before=[];deltas=[]
def watch(cpu,ip,n,_):
    s=reg(SP)
    if ip==0x7001600c:
        assert get(s+4)==ent and not get(ent+0x1a4)
        thinks.append(get(ent+0x140))
        return ret()
    if ip==0x2001ef2b:writes.append(get(0x202db254))
    if ip==0x70016000:
        assert (get(s+4),get(s+8))==(112,16)
        m.mem_write(link,b'\x53'*112)
        trace_log.append('link-alloc')
        return ret(link)
    if ip==0x70016004:
        assert get(s+4)==link+8 and not get(ent+0x294)
        trace_log.append('name')
        return ret()
    if ip==0x70016008:
        assert (get(s+4),get(s+8))==(link,112) and not get(ent+0x294)
        trace_log.append('link-free')
        return ret()
    if ip==0x200135dc:samples.append(f(s+0x4c,5))
    if ip==0x2001376a:before.append(f(s+20,6))
    if ip==0x2001378a:deltas.append(f(s+0xe0,12))
    trace_log.append(hex(ip))
for a in (0x7001600c,0x2001ef10,0x2001ef2b,0x70016000,0x70016004,0x70016008,0x20012d50,0x20013590,0x20045670,0x2001e8f0,0x200135dc,0x2001376a,
          0x2001378a,0x20045130,0x20045250,0x20045280,0x20044d70):
    m.hook_add(UC_HOOK_CODE,watch,begin=a,end=a)
execute('constructor',0x20037050,[95,'allocate',99,115,109,111])
assert get(ent+0x29c)==rec and get(rec+0x48)==(20<<16)+4 and get(rec+0x50)==0
initial=rawat(rec,104)
assert err(f(rec,12),frame((*origin,*angles)))<.00002
for off,ip in ((0x1c8,0x70016000),(0x190,0x70016004),(0x1cc,0x70016008)):put(0x200e9900+off,ip)
if mode=='root':
    for i in [1,2]:
        turn()
        assert events==([111,66] if i==1 else [111,134,66])
        assert before[-1]==poses[-1] and not get(ent+0x294) and get(ent+0x29c)==rec
    assert not deltas and not trace_log.count('0x20045130')
elif mode in ('detach','retire','lost'):
    floats(parent+0xe0,parents[0])
    m.reg_write(AX,parent);m.reg_write(CX,ent);m.reg_write(SI,ent)
    invoke(0x20044cb0 if implicit else 0x20044ce0,name,vec,vec+12)
    assert reg(AX)==1 and get(ent+0x294)==link and get(parent+0x298)==ent and initial==rawat(rec,104)
    reference0=f(link+64,12)
    assert err(reference0,inv(frame(parents[0])))<.0001
    pack(initial,(rate,),parents[0],reference0)
    def update(i):
        turn()
        assert events==([111,66] if i==1 else [111,134,66]),events
        assert get(ent+0x14)==get(ent+0x38)==1 and publications[-1]==[0,0,1]
        assert get(ent+0x29c)==rec and get(rec+80)==1 and get(rec+72)==(20<<16)+4
        assert rawat(rec+84,20)==initial[84:]
        pack(samples[-1],before[-1],f(ent+0xe0,6),rawat(rec,104))
    for i in [1,2]:
        floats(parent+0xe0,parents[i])
        update(i)
        delta=mul(reference0,frame(parents[i]))
        world=mul(frame(before[-1]),delta)
        local=mul(frame(f(ent+0xe0,6)),inv(frame(parents[i])))
        assert err(deltas[-1],delta)<.0002
        assert err(world,frame(f(ent+0xe0,6)))<.0003
        assert err(local,f(link+16,12))<.0003
        assert f(link+64,12)==reference0 and rawat(rec,48)==initial[:48]
        pack(parents[i],deltas[-1],f(link+16,12))
    floats(parent+0xe0,parents[3])
if mode=='retire':
    floats(addr(index)+40,[1.,.75])
    note=0
    turn()
    assert events==[111,134,109,66] and not word(rec+72) and get(ent+0x29c)==rec,events
    assert trace_log.count('0x20045670')==0
    put(0x200e9acc,0x700151cc)
    turn()
    assert events==['free',66,66] and not get(ent+0x29c) and get(ent+0x294)==link,events
    assert trace_log.count('0x20045670')==1 and trace_log.count('0x20013590')==4
    turn()
    assert events==[66] and trace_log.count('0x20045670')==2 and trace_log.count('0x20013590')==4
    assert publications[-3:]==[[0,0,0],[1,1,0],[1,1,0]]
elif mode=='lost':
    # Model the missing tree read only. No claim about the tree destructor.
    put(ent+0x2c0,0);put(0x200e9acc,0x700151cc)
    turn()
    assert events==['free',66,66] and not get(ent+0x29c) and get(ent+0x294)==link
    assert publications[-2:]==[[0,0,0],[1,1,0]]
    assert poses[-1]!=poses[-2]
elif mode=='detach':
    pre=f(rec,18)
    pose=f(ent+0xe0,6)
    m.reg_write(SI,ent);invoke(0x20044d70)
    assert trace_log[-2:]==['name','link-free']
    assert not get(ent+0x294) and not get(parent+0x298) and get(ent+0x29c)==rec
    assert f(ent+0xe0,6)==pose and f(ent+0x20,3)==pose[:3] and f(ent+0x44,3)==pose[3:]
    assert rawat(rec+72,8)==initial[72:80] and rawat(rec+84,20)==initial[84:]
    delta=mul(reference0,frame(parents[3]))
    rot=delta[:9]+(0,0,0)
    a=frame((0,0,0,*pre[15:]))
    post=f(rec,18)
    def vrot():return mul((0,)*9+pre[12:15],rot)[9:]
    def angular(r):return mul(mul(inv(r),a),r)
    assert err(post[:12],mul(pre[:12],delta))<.0003
    assert err(post[12:15],vrot())<.0002
    converted=frame((0,0,0,*post[15:]))
    assert err(converted,angular(rot))<.0001,(converted,angular(rot),post,pre)
    assert err(converted,angular(inv(rot)))>.005
    assert err(post[:12],mul(delta,pre[:12]))>.01
    assert err(converted,a)>.005
    pack(parents[3],rawat(rec,104))
    update(3)
    assert before[-1]==f(ent+0xe0,6)
    assert len(deltas)==2 and len(samples)==len(before)==3
    put(0x200e9acc,0x700151cc)
    note=0
    execute("stop",0x20036f60,[109,'free'])
    assert not get(ent+0x29c)
assert len(ticks)*2==trace_log.count('0x2001ef10')
assert writes==thinks
stats.append(dict(implicit=implicit,type=typ,mode=mode,order=trace_log,ticks=ticks,publications=publications,
                  distinct_double=[poses[i]!=poses[i+1] for i,p in enumerate(publications) if p==[0,0,0]]))
"""
cases=[
 ((5,8,-11),(17,-54,32),(30,-4,71,81,120,-80),
 ((15,7,9,22,-51,38),(-30,20,10,57,20,-11),(-14,28,2,-21,92,12),(8,-9,23,11,-119,79))),
 ((-44,9,32),(-48,177,-103),(73,13,14,30,17,13),
 ((-81,72,17,47,181,3),(22,49,-37,-41,19,51),(14,-82,35,19,-83,-99),(38,41,24,16,115,24))),
 ((73,-130,9),(54,222,107),(-10,80,74,16,326,-13),
 ((130,74,-77,-48,118,52),(-73,88,11,-53,43,82),(20,-30,75,31,255,-145),(-42,105,19,-68,12,17)))]
stats=[];buf=bytearray()
for case in cases:
    for implicit in (0,1):
        for mode in (('detach','retire','lost','root') if case is cases[0] else ('detach',)):
            scope=dict(case=case,implicit=implicit,stats=stats,buf=buf,SI=SI,
                       err=err,mul=mul,frame=frame,inv=inv,mode=mode)
            exec(loader,scope)
            exec(source,scope)
sha=lambda b:hashlib.sha256(b).hexdigest()
result=dict(game=sha(Path(sys.argv[1]).read_bytes()),engine=sha(Path(sys.argv[2]).read_bytes()),
            private_bytes=len(buf),private_sha256=sha(buf),rows=stats)
(wd/'samples.bin').write_bytes(buf)
(wd/'ORIGINAL.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS',len(stats),len(buf),sum(len(s['ticks']) for s in stats),sum(len(s['publications']) for s in stats))

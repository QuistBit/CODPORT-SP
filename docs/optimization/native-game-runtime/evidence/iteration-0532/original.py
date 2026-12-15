from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0521/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def trace(')[0])
w=Path('build/native-game-runtime/iteration-0532')

from unicorn.x86_const import UC_X86_REG_EDX as DX
from collections import Counter
import math
strings=get(0x8d8bf8)
def us(a):return struct.unpack('<H',rd(a,2))[0]
def textat(a):return rd(a,60).split(b'\0')[0].decode('ascii')
def intern(value):
    raw=value.encode()+b'\0'
    fp();m.mem_write(point,raw);go(0x45cfa0,point,0,len(raw),6)
    key=m.reg_read(AX)&0xffff
    assert key and textat(strings+key*8+4)==value
    return key
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def fl(x):return struct.unpack('<f',struct.pack('<I',x))[0]
assert get(0x2008a654)==0x20040410 and get(0x2008a64c)==0x200402f0
assert textat(get(0x2008a650))=='getspeedmph' and textat(get(0x2008a648))=='getwheelsurface'
assert [get(a)for a in (0x200e9950,0x200e9994,0x200e9980,0x2009a474,0x44b310+80*4)]==[0x469eb0,0x46a700,0x46a5a0,0x3d68ba2e,0x44aa03]
wheels=[]
for i in range(6):
    pc=0x2002f5ae+19*i
    assert get(pc+12)==0x200e9a94 and get(pc+25)==0x202e0622+2*i
    literal=textat(get(pc));wheels.append(literal)
    w16(0x202e0622+2*i,intern(literal))
assert wheels==['front_left','front_right','back_left','back_right','middle_left','middle_right']
materials=[textat(0x2009671c)]+[textat(get(0x5646c0+16*i))for i in range(1,23)]
assert materials[0]=='none' and textat(0x556208)=='default'
def init(typ,amount,slotname,argc,kind=1,control=None,health=0):
    m.mem_write(e,bytes(712));m.mem_write(r,bytes(0x218))
    w16(e+6,144);w16(e+0x12e,2 if control=='class'else 1);w16(0x202e061c,1)
    put(e+0x110,0 if control=='absent'else r);put(e+0x1d8,health&0xffffffff)
    put(r+0x154,144);w16(r+0x158,3)
    w16(0x200b4ce8+3*0x264+64,typ)
    for i in range(6):put(r+0x13c+4*i,i+1)
    if slotname:
        if slotname in wheels:put(r+0x13c+wheels.index(slotname)*4,amount&0xffffffff)
        key=intern(slotname) if kind==1 else 144
    else:
        key=2;put(e+0x188,amount)
    put(0xa6cf90,var);put(0xa6cef8,argc);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    put(var-16,9,5,4,5,key,kind if slotname else 5,0,0)
    fp()
finish=service+16
def watch(cpu,pc,length,data):
    if pc==service:
        if arg(1)==50:
            assert arg(2)==stack+0xf0 and arg(3)==stack+0xe4 and not arg(4) and not arg(5) and arg(6)==stack+0x88
            assert arg(7)==144 and arg(8)==(0x10211 if stage==2 else 0x211)
            assert [fl(get(p)) for p in (arg(3),arg(6))]==[17.0,17.0]
            events.append(['contact',arg(8),get(arg(3)+8),get(arg(6)+8)])
            put(arg(2),fraction,*binary((20,30,40)))
            put(arg(2)+28,flags)
            return ret()
        assert arg(1)==80
        events.append(['material',arg(2)])
        top=cpu.reg_read(SP)
        put(top-8,finish,top+4);cpu.reg_write(SP,top-8);cpu.reg_write(PC,0x44a2f0)
    elif pc==finish:
        top=cpu.reg_read(SP);cpu.reg_write(SP,top+4);ret(cpu.reg_read(AX))
    elif pc==0x2004ad70:return ret(heap+0x300)
    elif pc in (0x46aa40,0x46a960,0x469ef4,0x462ec0):
        events.append(['error',hex(pc)])
        m.reg_write(PC,end);m.emu_stop()
    else:events.append(hex(pc))
for pc in [service,finish,0x2004ad70,0x46aa40,0x46a960,0x469ef4,0x462ec0,0x2003a310,0x469eb0,0x46a700,0x46a5a0,0x4317f0]:
    m.hook_add(UC_HOOK_CODE,watch,begin=pc,end=pc)
events=[]


def halt_prefix(cpu,pc,n,data):
    events.append(['prefix',hex(pc)])
    cpu.reg_write(PC,end);cpu.emu_stop()
for pc in (0x2003dbbe,0x2003dfb5):
    m.hook_add(UC_HOOK_CODE,halt_prefix,begin=pc,end=pc)
def step(mode,node,ground,target,accel):
    events.clear();w16(r,node&0xffff);put(r+8,bits(ground));put(r+0x178,mode,bits(target),bits(accel))
    go(0x2003dab0,e)
    assert events==[['prefix',hex(0x2003dbbe if node>=0 else 0x2003dfb5)]],events
    fp();return get(e+0x188),get(r+0x178)


assert get(0x2009a1b8)==bits(1.0)
def stop_contact(cpu,pc,n,data):
    cpu.reg_write(PC,end);cpu.emu_stop()
m.hook_add(UC_HOOK_CODE,stop_contact,begin=0x2003c1fc,end=0x2003c1fc)
def contact(index,mode,raw,f):
    global flags,fraction,stage
    stage=mode;flags=raw;fraction=f
    events.clear();fp();m.reg_write(DI,e);m.reg_write(SI,r+0x10c+4*index)
    m.mem_write(e+0x12a,bytes([stage]));put(0x202960cc,0)
    put(stack+0x10,*binary((17,-2,7)))
    go(0x2003c0ba)
    assert len(events)==1 and events[0][0]=='contact',events
    hit=get(r+0x13c+4*index)
    assert hit==(((raw>>20)&31)if fl(f)<1.0 else 0),(index,mode,raw,f,hit)
    fp();return hit


import itertools
assert [fl(get(a))for a in (0x2009a34c,0x2009a1f4,0x2009a1b8)]==[64.0,256.0,1.0]
assert get(0x2009a208)==bits(0.05)
factor=get(0x2009a474)
calls=[]
def take(typ,speed,label='',argc=0,kind=1,control=None,health=0,advance=None,trace=None):
    if label:init(typ,speed,label,argc,kind,control,health)
    else:init(typ,speed,'',argc,kind,control,health)
    idx=wheels.index(label) if label in wheels else -1
    owner=2048 if control=='object'else 144
    events.clear()
    d=dict(type=typ,raw=speed,wheel=label,index=idx,argc=argc,kind=kind,control=control,health=health)
    put(r+0x188,bits(958.5))
    if advance:
        mode,node,ground,target,accel=advance
        result,modeout=step(*advance)
        delta=fl(bits(accel))*fl(bits(0.05))
        current=fl(speed)
        planned=fl(bits(ground))
        goal=planned if mode==2 else fl(bits(target))
        if node>=0:
            current=planned if not mode else min(goal,fl(bits(current+delta)))if current<goal else max(goal,fl(bits(current-delta)))
        assert result==bits(current) and modeout==(0 if node>=0 and mode==2 and current==goal else mode)
        d.update(path=[mode,node,bits(ground),bits(target),bits(accel)],modeout=modeout)
    if trace:
        mode,flags,fraction=trace
        assert idx>=0
        material=contact(idx,*trace)
        assert events[0][2:]==[bits(71),bits(-249)]
        d['contact']=[mode,flags,fraction]
    start=(rd(e,712),rd(r,536))
    go(0x200402f0 if label else 0x20040410,owner)
    assert start==(rd(e,712),rd(r,536))
    stream=list(events);d['order']=stream;calls.append(d)
    top=get(0xa6cf90)
    prefix=([events[0]] if trace or advance else [])+['0x2003a310']
    if control:
        assert stream==prefix+[['error','0x46a960']],d
        d['error']='receiver';return
    if not label:
        assert stream==prefix+['0x46a5a0']and get(top+4)==4,d
        value=get(e+0x188)
        assert get(top)==bits(fl(value)*fl(factor)),d
        d.update(current=value,result=get(top))
    else:
        prefix+=['0x469eb0']
        if not argc:
            assert stream==prefix+[['error','0x469ef4']],d
            d['error']='missing';return
        if typ not in (0,1):
            assert stream==prefix+[['error','0x46a960']],d
            d['error']='class';return
        if idx<0 or kind!=1 or typ==0 and idx>=4:
            assert stream==prefix+[['error','0x46aa40']],d
            d['error']='label';return
        material=get(r+0x13c+idx*4)
        assert stream==prefix+([['material',material],'0x4317f0']if material else [])+['0x46a700'],d
        assert get(top+4)==1 and us(top),d
        value=textat(strings+8*us(top)+4)
        assert value==(materials[material] if material<=22 else 'default')
        d.update(material=material,result=value)
    assert top==var+(1-argc)*8
speeds=[0,0x80000000,1,0x007fffff,0x00800000,0x80000001,0x7f7fffff,bits(-15.3),bits(1.0),bits(1.01),
        bits(176),bits(17.6),bits(88),bits(750.5),bits(60000)]
speeds+=sorted({bits(17.6*v)+k for v in (1,8,10,20,100)for k in range(-2,3)}-set(speeds))
for i,value in enumerate(speeds):
    for typ,argc in [(2,0),(i%2,3)]:take(typ,value,argc=argc,health=[0,-1,50][i%3])
for mode,node,(cur,g,target,accel) in itertools.product((0,1,2),(-1,0),
    [(0,100,50,5),(100,10,25,10),(10,10.05,10.01,100),(10.05,10,10.02,200),(1.2,1.2,1.2,1.2),(88.125,123.5,20.5,3.33)]):
    take(2,bits(cur),advance=[mode,node,g,target,accel])
for i,material in enumerate([*range(32),32,0xffffffff,0x80000000,65537]):
    for typ in (0,1):
        take(typ,material,wheels[i%(4 if typ==0 else 6)],1+i%3,health=100 if i%2 else 0)
for typ in [0,1]:
    for j in range(4 if typ==0 else 6):
        for i,fraction in enumerate((0,bits(0.5),bits(1)-1,bits(1))):
            flags=(0xc40ff03c|((i+j*4)<<20))&0xffffffff
            take(typ,17,wheels[j],1,trace=[(i+j)%3,flags,fraction])
for typ,label in itertools.product([0,1,2,3],wheels+['FRONT_LEFT','back','wrong','front_left ']):take(typ,7,label,1)
for typ in [0,1,2]:
    take(typ,9,wheels[0],0)
    take(typ,3,wheels[0],1,5)
for ctrl in ['absent','class','object']:
    take(2,bits(17.6),control=ctrl)
    take(0,0,wheels[0],1,control=ctrl)
speed=[d for d in calls if not d['wheel']and 'result'in d]
surface=[d for d in calls if d['wheel']and 'result'in d]
report=dict(cases=len(calls),speed=len(speed),wheel=len(surface),path=sum('path'in d for d in calls),
    contact=sum('contact'in d for d in calls),missing=sum(not d['material']for d in surface),
    fallback=sum(d['result']=='default'for d in surface),errors=dict(Counter(d['error']for d in calls if 'error'in d)),
    extra=sum(d['argc']>bool(d['wheel']) for d in calls),division=sum(bits(fl(d['current'])/17.6)!=d['result'] for d in speed),
    reciprocal=sum(bits(fl(d['current'])/fl(bits(17.6)))!=d['result']for d in speed))
print(report)
out=dict(game=sha(game),engine=sha(image),api=sha(api),factor=factor,wheels=wheels,materials=materials,
    methods={'getSpeedMPH':['2008A650','20040410'],'getWheelSurface':['2008A648','200402F0']},
    counts=report,rows=calls,scope='Original getters, GAME speed prefix through DBBE or early exit DFB5, contact block C0BA to C1FC using controlled syscall 50 reply, ENGINE dispatcher 80, actual typed VM results. Isolated inputs, no world traces, full movement or map activation.')
(w/'ORIGINAL.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())

"""Isolated decision slices. The classifier output is supplied only at its return site."""
from edges import *
from itertools import product
import random
when=24750
def put(a,*vs):m.mem_write(a,struct.pack('<%dI'%len(vs),*vs))
def half(a,v):m.mem_write(a,struct.pack('<H',v))
def f(a,*vs):m.mem_write(a,struct.pack('<%df'%len(vs),*vs))
def get(a):return struct.unpack('<I',m.mem_read(a,4))[0]
def short(a):return struct.unpack('<H',m.mem_read(a,2))[0]
def begin():
    global m
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x60000)
    m.reg_write(unicorn.x86_const.UC_X86_REG_FPCW,0x027f)
def compute(pc,end,sp,*args):
    m.reg_write(SP,stack);m.reg_write(DI,actor);put(stack,stop,*args)
    try:m.emu_start(base+pc,end,count=10000)
    except Exception:
        print('unexpected instruction',hex(m.reg_read(IP)),flush=True)
        raise
    assert m.reg_read(IP)==end and m.reg_read(SP)==stack+sp,(hex(m.reg_read(IP)),sp)
    return m.reg_read(AX)
ent=table+712*178
peers=[r for r in pf['early_inputs']['active_peers'] if r['frame']==472]
assert [r['slot']for r in peers]==[178,536,537]
assert coordinates(peers[0]['xyz'])==world
def frame(other=None):
    m.mem_write(actor,bytes(4652*4));m.mem_write(sent,bytes(96*36))
    put(0x202db224,table);put(0x202db238,sent,actor)
    put(0x202db258,when,when-50)
    for i in range(1,32):put(actor+i*4652+0x11ac,0xffffffff)
    for i in range(1,36):put(sent+i*96+0x5c,0xffffffff)
    for i,r in enumerate(peers if other is not None else peers[:1]):
        slot=r['slot'];key=table+712*slot
        body=actor+4652*i;mind=sent+96*i;where=coordinates(r['xyz'])
        m.mem_write(key,bytes(712));half(key,11);half(key+6,slot)
        put(key+0x108,body,mind)
        f(key+0xe0,*where);f(key+0x20,*where)
        put(body+0x11ac,i);put(body,key,mind,4);put(body+0x25c,4);put(body+0x35c,0x7ff)
        put(mind,key,1 if not i else other[i-1]);put(mind+0x5c,i);f(mind+0x18,512.,512.**2)
    f(sent+0xc,*turn2);f(actor+0x74c,3.,9.,128.)
    m.mem_write(actor+0x374,bytes(expected))
def offsets():
    yield world,turn2,128.
    for v in (0.,1.,128.,-128.,512.):
        for target in ((0.,0.,0.),(0.,128.,0.),(128.,0.,0.),(0.,0.,128.),(0.,0.,1.),(3.,4.,0.)):
            yield [0.,0.,0.],list(target),v
    for target in ((3.,4.,0.),(0.,3.,4.),(4.,0.,3.)):
        yield [0.,0.,0.],list(target),5.
    # X is explicitly rounded to a float. Y and Z retain x87 register precision.
    for j in range(3):
        a,b=[0.]*3,[0.]*3
        a[j]=128.;b[j]=-2.**-18
        yield a,b,128.
    rng=random.Random(648)
    for _ in range(160):
        a=[scalar(rng.uniform(-16384.,16384.))for j in range(3)]
        b=[scalar(rng.uniform(-16384.,16384.))for j in range(3)]
        x,y,z=[i-j for i,j in zip(a,b)]
        centre=bits(math.sqrt(z*z+y*y+scalar(x)**2))
        for d in (-1,0,1):yield a,b,asfloat(centre+d)
def distance():
    begin();frame()
    rows=[]
    for a,b,v in offsets():
        f(ent+0xe0,*a);f(actor+0x700,*b);f(actor+0x754,v)
        m.reg_write(AX,ent)
        assert compute(0x6549e,base+0x548c0,-8)==1 and get(stack-8)==base+0x65517
        far=get(stack-4)
        assert far in (0,1)
        rows.append([*map(bits,(*a,*b,v)),far])
    return rows
def selector():
    begin()
    rows=[]
    for code,far,until,link,vel in product((0,1,2),(0,1),(0,when-1,when,when+1,when+199,when+200,when+201),(0,1),((0.,0.),(0.,asfloat(bits(1)-1)),(1.,0.),(.75,.75))):
        frame()
        put(actor+0x748,until);put(actor+0x11d0,link)
        f(actor+0x278,*vel);put(actor+0x268,0x1234abcd)
        m.reg_write(AX,code);compute(0x548c7,stop,8,far)
        request=get(actor+0x240);category=get(actor+0x260)
        assert request in (idle,idle+16,idle-16) and category in (1,7)
        assert get(actor+0x268)==0x123400cd
        rows.append([code,far,until,link,*map(bits,vel),request,category])
    return rows
def classify():
    begin()
    rows=[]
    for other,blocker,category,timeout,link in product((None,(1,1),(1,2),(2,1),(2,2)),(2047,0),(4,1),(0,when,when+1),(0,1)):
        frame(other)
        half(actor+0x6fe,blocker);put(actor+0x25c,category)
        put(actor+0x770,timeout);put(actor+0x11d0,link)
        code=compute(0x53500,stop,12,actor,1)
        rows.append([other,blocker,category,timeout,link,code,short(actor+0x6fe),get(actor+0x770),get(actor+0x774),get(actor+0x778),get(actor+0x77c)])
    return rows
if __name__=='__main__':
    for name in (sys.argv[2:] or ('distance','selector','classify')):
        assert name in ('distance','selector','classify')
        rows=globals()[name]()
        save(w/(name.upper()+'.json'),rows)
        print(name,len(rows),rows[0],flush=True)

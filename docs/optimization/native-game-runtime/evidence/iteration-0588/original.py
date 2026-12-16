"""Functional comparison on controlled inline owners and port-loaded geometry.
The original dispatch, extent checks, preparation and geometry functions run
locally. The model lookup and zero-fill imports are supplied by the fixture."""
from pathlib import Path
import sys,struct,json,hashlib,runpy,types,collections
from unicorn.x86_const import (UC_X86_REG_EAX as AX,UC_X86_REG_EIP as IP,UC_X86_REG_ESP as SP,
    UC_X86_REG_EBP as BP,UC_X86_REG_EBX as BX,UC_X86_REG_EDI as DI,UC_X86_REG_FPCW as CW)
sys.dont_write_bytecode=True
w=Path('build/native-game-runtime/iteration-0588')
checked=runpy.run_path(str(w/'fixture.py'),run_name='verify')['checked']
def digest(raw):return hashlib.sha256(raw).hexdigest()
def load(n,name):
    mod=types.ModuleType(name)
    mod.__file__=str(Path('docs/optimization/native-game-runtime/evidence')/f'iteration-{n:04d}'/name)
    exec(compile(checked(n,name),mod.__file__,'exec'),mod.__dict__)
    return mod
base=load(343,'verify_retail_brush_sight.py')
mapper=load(341,'verify_retail_grenade_engine_paths.py')
engine=Path(sys.argv[1])
assert digest(engine.read_bytes())==mapper.ENGINE_SHA256=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
geom=(w/'plain/planes.bin').read_bytes()
cases=(w/'plain/cases.bin').read_bytes()
assert geom==(w/'asan/planes.bin').read_bytes() and cases==(w/'asan/cases.bin').read_bytes()
assert len(cases)==793*40
offset=0
def read(fmt):
    global offset
    values=struct.unpack_from('<'+fmt,geom,offset)
    offset+=struct.calcsize('<'+fmt)
    return values
nb,ns,nm=read('III')
models={}
for handle in (26,62,65):
    assert read('I')==(handle,)
    origin,absolute=read('3f'),read('6f')
    index,contents=read('II')
    bounds=read('6f')
    if handle==65:
        np,nf=read('II')
        assert index==2891 and contents==0x20020000 and 0<np<=128 and 0<nf<=64
        shape=(np,nf,read(f'{np*20}s')[0],read(f'{nf*320}s')[0])
    else:
        count=read('I')[0]
        assert count<=26
        shape=[read('4f') for _ in range(count)]
    models[handle]=(index,contents,bounds,origin,absolute,shape)
assert offset==len(geom)
MASK=0x02820011
P=base.INPUT
entity=0x71080000+420*712
table=0x71000000
faces=0x71040000
model=P+0x600
curve=P+0x800
plane=P+0x1000
facets=P+0x3000
params=P+0xB000
def pack(*values):return struct.pack('<'+'I'*len(values),*values)
class Engine(base.Retail):
    def __init__(self):
        super().__init__(engine,mapper)
        self.cpu.mem_map(table,0x100000)
        self.current=0
        self.stage=collections.Counter()
        for addr,value in [(0x152BC58,0x71080000),(0x152BC5C,712),(0x14bd6e0,nm),
            (0x14bd6ec,table),(0x14bd6e8,nb),(0x14bd718,faces),(0x14bd714,ns),
            (0x14bd6d4,P+0x710),(0x14bd6dc,P+0x720),(0x14bd64c,P+0x740)]:
            self.cpu.mem_write(addr,pack(value))
    def select(self,handle):
        if self.current==handle:return
        index,contents,bounds,origin,absolute,shape=models[handle]
        self.current=handle
        put=self.cpu.mem_write
        put(entity,bytes(712))
        put(entity+12,pack(handle))
        put(entity+0xa8,pack(1))
        put(entity+0xc4,pack(1)+base.floats(absolute+origin+(0,0,0)))
        put(model,bytes(64))
        if handle==65:
            np,nf,planes,data=shape
            put(model+0x24,pack(1))
            put(P+0x720,pack(index))
            put(faces+44*index,pack(0,0,contents)+base.floats(bounds)+pack(curve,0))
            put(curve,pack(np,plane,nf,facets))
            put(plane,planes);put(facets,data)
        else:
            put(model+0x20,pack(1))
            put(P+0x710,pack(index))
            put(table+52*index,pack(contents)+base.floats(bounds)+pack(len(shape),base.BRUSH_SIDES,0))
            for i,side in enumerate(shape):
                ptr=plane+32*i
                bits=sum(int(a<0)<<k for k,a in enumerate(side[:3]))
                put(ptr,base.floats(side)+bytes((3,bits,0,0)))
                put(base.BRUSH_SIDES+8*i,pack(ptr,0))
    def observe(self,cpu,ip,size,ctx):
        if ip==base.MODEL_LOOKUP:
            assert cpu.reg_read(AX)==self.current
            sp=cpu.reg_read(SP)
            cpu.reg_write(AX,model);cpu.reg_write(SP,sp+4);cpu.reg_write(IP,self.word(sp))
            return
        if ip==0x44edb0:self.stage['targets']+=1
        if ip==0x41ef80:self.stage['transform']+=1
        if ip==0x41de10:self.stage['leaf']+=1
        if ip==0x41d8f0:self.stage['brush']+=1
        if ip==0x415f40:self.stage['patch']+=1
        if ip==0x44ef3e:
            self.stage['raw']+=1
            self.raw=cpu.reg_read(AX)
        if ip==base.PREPARED:
            frame=cpu.reg_read(SP)+0x18
            assert self.word(frame+0xf4)==1 and self.word(frame+0xbc)==MASK
        super().observe(cpu,ip,size,ctx)
    def run(self,handle,points):
        self.select(handle)
        self.raw=0
        put=self.cpu.mem_write
        put(P,points+base.floats((-15,-15,18,15,15,72)))
        put(params,pack(0x36,P,P+24,P+36,P+12,420,MASK))
        put(base.STACK,pack(0,0,0,0,base.CALL_END))
        self.cpu.reg_write(CW,0x027f)
        self.cpu.reg_write(SP,base.STACK);self.cpu.reg_write(BP,params)
        self.cpu.emu_start(0x44a759,base.CALL_END,count=20000)
        assert self.cpu.reg_read(IP)==base.CALL_END
        result=self.cpu.reg_read(AX)
        assert result in (0,0xffffffff)
        return self.raw,-int(bool(result))

run=Engine()
totals=collections.defaultdict(collections.Counter)
data=bytearray()
for j in range(793):
    row=cases[40*j:40*j+40]
    handle=struct.unpack_from('<I',row)[0]
    raw,answer,old=struct.unpack_from('<iii',row,28)
    x,y=run.run(handle,row[4:28])
    assert (x,y)==(raw,answer),(j,handle,x,y,raw,answer,old,run.stage)
    data+=struct.pack('<ii',x,y)
    stats=totals[handle]
    stats['matches']+=1
    stats['hits']+=int(y!=0)
    stats['old_unavailable']+=int(old==-2)
    assert old==1 or handle==65 and old==-2
    if j==528:
        assert row[4:28]==(w/'failed.bin').read_bytes() and handle==65
        assert (x,y,old)==(0,0,-2)
        print('saved request:',x,y,old)
print(run.stage)
print(totals)
assert dict(run.stage)==dict(targets=793,transform=433,leaf=433,raw=433,brush=288,patch=145)
summary=dict(engine=mapper.ENGINE_SHA256,case=0x36,entry=0x44a759,stats=totals,counts=run.stage,
             cases=digest(cases),geometry=digest(geom),reference=digest(data),
             scope='Original target dispatch on controlled placement and port-loaded shapes',
             saved=dict(query=digest(cases[528*40+4:528*40+28]),raw=0,result=0,old_status=-2),
             compared=793,denials_per_mode=44)
out=w/'ORIGINAL.json'
payload=(json.dumps(summary,indent=2,sort_keys=True)+'\n').encode()
if not out.exists():out.write_bytes(payload)
assert out.read_bytes()==payload
print(digest(payload))

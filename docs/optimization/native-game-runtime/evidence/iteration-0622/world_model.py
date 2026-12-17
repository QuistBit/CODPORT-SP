from pathlib import Path
import struct,hashlib,sys,runpy,json
sys.dont_write_bytecode=True
d=Path("docs/optimization/native-game-runtime/evidence")
def source(i,f):
 p=d/('iteration-%04d'%i)/f
 b=p.read_bytes().replace(b'\r\n',b'\n')
 assert hashlib.sha256(b).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())[f]['sha256']
 return p
loader=runpy.run_path(str(source(346,"verify_retail_server_sight.py")))['load']
base=loader(source(343,'verify_retail_brush_sight.py'))
mapper=base.load_engine_mapper(source(341,"verify_retail_grenade_engine_paths.py"))
file=Path(sys.argv[1])


import subprocess
from collections import Counter
from unicorn.x86_const import (
 UC_X86_REG_EAX as AX, UC_X86_REG_ECX as CX, UC_X86_REG_EDX as DX,
 UC_X86_REG_ESP as SP, UC_X86_REG_EIP as IP, UC_X86_REG_FPCW as CW)
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE

def sha(b):
    return hashlib.sha256(b).hexdigest()
w=Path('build/native-game-runtime/iteration-0622')
maps={'fixture':None,'pathfinder':'64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0',
      'burnville':'a137d5e9c0ba09b592aa45dc4ed87e278aba3388e28b56b2ef1f1e0a82c51c84'}
def probe(mode,key,operation,b=b''):
    path=w.parent/'iteration-0344'/(key+'.bsp') if maps[key] else 'fixture'
    if maps[key]:assert sha(path.read_bytes())==maps[key]
    p=subprocess.run([w/mode/'test.exe',path,operation],input=b,capture_output=True,timeout=240)
    assert p.returncode==0 and not p.stderr,(mode,key,operation,p.returncode,p.stderr[:600])
    return p.stdout

# Convert the value-only output of v59_load to the original in-memory
# geometry layout. No geometry bytes are written to the evidence record.
A=0x71000000
B=0x70040000
TREE=0x14bd768
IN=base.INPUT
OUT=IN+0x80
MASK=0x0280d003
pack=struct.pack
class Layout:
    def add(self,b):
        off=A+len(self.data)
        self.data+=b
        return off
    def take(self,n):
        self.cursor+=n
        b=self.raw[self.cursor-n:self.cursor]
        assert len(b)==n
        return b
    def values(self,fmt):
        return struct.unpack('<'+fmt,self.take(struct.calcsize('<'+fmt)))
    def __init__(self,raw):
        self.data=bytearray()
        self.cursor=0
        self.raw=raw
        nb,ns,np,nn,nl,nbr,nsr,nm=self.values('8I')
        self.counts=[nb,ns,np,nn,nl,nbr,nsr,nm]
        self.brushes=[]
        self.faces=[]
        self.models=[]
        planes=A
        for _ in range(np):
            self.plane()
        nodes=A+len(self.data)
        for _ in range(nn):
            k,a,b,*_=self.values('9i')
            self.add(pack('<Ihh',planes+k*20,a,b))
        leaves=A+len(self.data)
        for _ in range(nl):
            _,_,si,sn,bi,bn,*_=self.values('9i')
            self.add(pack('<IIHHHxx',0,bi,bn,si,sn))
        br=self.add(self.take(nbr*4))
        sr=self.add(self.take(nsr*4))
        for _ in range(nm):
            self.models.append(self.values('6f6I'))
        brushes=self.add(bytes(nb*52))
        for i in range(nb):
            contents,*bounds,n=self.values('I6fI')
            self.brushes.append((contents,bounds))
            assert n>=6
            sides=self.add(bytes(8*(n-6)))
            for j in range(n-6):
                p=self.plane()
                struct.pack_into('<II',self.data,sides-A+j*8,p,0)
            struct.pack_into('<I6fII',self.data,brushes-A+i*52,contents,*bounds,n-6,sides)
        surfaces=self.add(bytes(ns*44))
        for i in range(ns):
            kind,contents,*bounds=self.values('iI6f')
            self.faces.append((contents,bounds,kind))
            a,b=self.values('II')
            patch=tri=0
            if kind:
                tri=self.add(pack('<HBB',a,b,0)+self.take(a*72))
            else:
                assert a<=4096
                pp=self.add(self.take(a*20))
                ff=self.add(self.take(b*320))
                patch=self.add(pack('<4I',a,pp,b,ff))
            struct.pack_into('<III6fII',self.data,surfaces-A+i*44,0,0,contents,*bounds,patch,tri)
        assert self.cursor==len(raw)
        self.roots={0x14bd6c4:nodes,0x14bd6cc:leaves,0x14bd6d4:br,0x14bd6dc:sr,
                    0x14bd6e8:nb,0x14bd6ec:brushes,0x14bd714:ns,0x14bd718:surfaces}
    def plane(self):
        p=self.take(16)
        n=struct.unpack('<4f',p)[:3]
        kind=next((k for k,v in enumerate(n) if v==1),3)
        sign=sum((v<0)<<k for k,v in enumerate(n))
        return self.add(p+bytes((kind,sign,0,0)))

class Retail(base.Retail):
    def put(self,a,x):
        self.cpu.mem_write(a,pack('<I',x&0xffffffff))
    def __init__(self,layout):
        binary=file.read_bytes()
        assert sha(binary)==mapper.ENGINE_SHA256
        c=self.cpu=Uc(UC_ARCH_X86,UC_MODE_32)
        mapper.map_engine(c,binary)
        c.mem_map(0x70000000,0x200000)
        c.mem_map(A,(len(layout.data)+4095)&~4095)
        c.mem_write(A,bytes(layout.data))
        for p,v in layout.roots.items():self.put(p,v)
        self.put(0x14bd720,0)
        self.put(0x152bc58,B)
        self.put(0x152bc5c,0x2c8)
        for i in [0,536]:self.put(B+0x2c8*i+0xf8,2047)
        c.mem_write(TREE,bytes(0x28))
        assert [self.word(self.word(a)+32) for a in [0x14bd64c,0x14c77c0]]==[0,1]
        self.points={base.SET_UP:'world',base.PREPARED:'prepared',0x41ef24:'bsp',
                     0x41de10:'leaf',0x41d8f0:'brush',0x41b690:'bounds',
                     0x415690:'curve',0x419580:'mesh',0x420540:'sector'}
        for ip in [base.MODEL_LOOKUP,base.MEMSET,*self.points]:
            c.hook_add(UC_HOOK_CODE,self.observe,begin=ip,end=ip)
        self.count=Counter()
    def observe(self,c,ip,size,context):
        if ip in self.points:
            key=self.points[ip]
            if key=='world':
                sp=c.reg_read(SP)
                assert self.word(sp+4)==self.previous and self.word(sp+12)==0
                assert self.word(sp+20)==self.mask and self.word(sp+24)==0
            elif key=='prepared':
                state=c.reg_read(SP)+0x18
                assert self.word(state+0xc0)==1 and self.word(state+0xf4)==0
                assert bytes(c.mem_read(state,24))==self.ends
            self.count[key]+=1
        else:super().observe(c,ip,size,context)
    def query(self,data):
        before=self.count.copy()
        self.previous,self.mask=struct.unpack_from('<II',data)
        self.ends=data[8:]
        c=self.cpu
        c.mem_write(IN,self.ends[:12]+bytes(4)+self.ends[12:]+bytes(36))
        self.put(OUT,self.previous)
        c.mem_write(base.STACK,pack('<7I',base.CALL_END,OUT,IN+48,536,0,self.mask,0))
        c.reg_write(SP,base.STACK)
        c.reg_write(CW,0x027f)
        for reg,ptr in ((AX,IN+16),(CX,IN+32),(DX,IN)):c.reg_write(reg,ptr)
        c.emu_start(0x44eab0,base.CALL_END,count=6000000)
        assert c.reg_read(IP)==base.CALL_END,hex(c.reg_read(IP))
        result=self.word(OUT)
        change=self.count-before
        assert change['world']==change['prepared']==1
        assert change['sector']==int(result==0)
        return result,change
def row(old,mask,start,end):
    return pack('<iI6f',old,mask,*start,*end)

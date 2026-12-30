"""Point sight from the original SERVER through world and entity geometry.
The V59 layout, normal inputs and comparison process are local only."""
from world_model import (A,B,TREE,IN,OUT,MASK,Layout,Retail,base,sha,pack,maps,
                         UC_HOOK_CODE,AX,SP,IP,CW,CX,DX)
from pathlib import Path
import struct,sys,subprocess
from collections import Counter
w=Path('build/native-game-runtime/iteration-0623')
ENT=0x14f5c54
NONE=2047
objects=[TREE]+[IN+0x2000+k*0x40 for k in range(1,8)]
empty=objects[7]

def probe(mode,key,operation,b=b''):
    path=w.parent/'iteration-0344'/(key+'.bsp') if maps[key] else 'fixture'
    if maps[key]:assert sha(path.read_bytes())==maps[key]
    p=subprocess.run([w/mode/'test.exe',path,operation],input=b,capture_output=True,timeout=240)
    assert p.returncode==0 and not p.stderr,(mode,key,operation,p.returncode,p.stderr[:600])
    return p.stdout

class Scene(Layout):
    def __init__(self,raw):
        super().__init__(raw)
        nb,ns,np,nn,nl,nbr,nsr,nm=self.counts
        brushbase=self.roots[0x14bd6ec]-A
        brbase=self.roots[0x14bd6d4]-A
        brushes=self.add(self.data[brushbase:brushbase+52*nb]+bytes(52))
        self.roots[0x14bd6ec]=brushes
        self.roots[0x14bd73c]=brushes+nb*52
        refs=self.add(self.data[brbase:brbase+4*nbr]+pack('<I',nb))
        self.roots[0x14bd6d4]=refs
        self.model511=pack('<IIHHHxx',0,nbr,1,0,0)
        models=bytearray()
        for m in self.models:
            si,sn,bi,bn=m[8:12]
            first=(A+len(self.data)-refs)//4
            if bn:self.add(pack('<%dI'%bn,*range(bi,bi+bn)))
            models+=pack('<6fIIHHHxx',*m[:6],0,first,bn,si,sn)
        self.roots[0x14bd6e0]=nm
        self.roots[0x14bd6e4]=self.add(models)

class Server(Retail):
    def __init__(self,scene):
        super().__init__(scene)
        self.cpu.mem_write(0x14bd758,scene.model511)
        self.cpu.mem_write(empty,bytes(40))
        for ip in [0x44e600,0x44da80,0x412c50,0x41e4d0,0x41ef80]:
            self.cpu.hook_add(UC_HOOK_CODE,self.observe,begin=ip,end=ip)
        self.once=Counter()
    def observe(self,c,ip,size,context):
        if ip==base.MODEL_LOOKUP:
            assert c.reg_read(AX)==self.handle
        elif ip==base.MEMSET:
            super().observe(c,ip,size,context)
        elif ip==0x44e600:
            slot,rem=divmod(c.reg_read(AX)-ENT,0x6c)
            assert rem==0 and slot<540
            self.visits.append(slot)
            self.count['candidate']+=1
        elif ip==0x44da80:self.count['model']+=1
        elif ip==0x412c50:self.count['temporary']+=1
        elif ip==0x41e4d0:self.count['swap']+=1
        elif ip==0x41ef80:self.count['transformed']+=1
        elif ip==base.SET_UP:
            sp=c.reg_read(SP)
            h=self.handle=self.word(sp+12)
            assert self.word(sp+20)==self.mask and self.word(sp+24)==0
            assert self.word(sp+4)==(0 if h else self.previous)
            self.count[('world' if h==0 else 'box' if h==511 else 'capsule' if h==510 else 'inline')]+=1
        elif ip==base.PREPARED:
            t=c.reg_read(SP)+0x18
            assert self.word(t+0xc0)==1 and self.word(t+0xf4)==0
            if not self.handle:assert bytes(c.mem_read(t,24))==self.ends
            self.count['prepared']+=1
        else:self.count[self.points[ip]]+=1
    def execute(self,b):
        self.visits=[]
        c=self.cpu
        old,mask,*rest=struct.unpack_from('<II6f4ifi',b)
        a,z,p0,p1,o0,o1,split,n=rest[:3],rest[3:6],*rest[6:]
        assert n<=16 and len(b)==56+n*72
        self.previous,self.mask=old,mask
        self.ends=b[8:32]
        c.mem_write(IN,self.ends[:12]+bytes(4)+self.ends[12:]+bytes(36))
        self.put(OUT,old)
        for i,owner in ((p0,o0),(p1,o1)):
            if i!=NONE:self.put(B+0x2c8*i+0xf8,owner)
        heads=[0]*7
        for i in reversed(range(n)):
            slot,owner,node,flags,model,contents,*v=struct.unpack_from('<5iI12f',b,56+72*i)
            obj=B+0x2c8*slot
            self.put(obj+0xc,model)
            self.put(obj+0xa0,flags)
            self.put(obj+0xa8,int(model!=0))
            c.mem_write(obj+0xac,base.floats(v[6:]))
            self.put(obj+0xc4,contents)
            c.mem_write(obj+0xe0,base.floats(v[:6]))
            self.put(obj+0xf8,owner)
            entry=ENT+0x6c*slot
            self.put(entry+4,heads[node])
            heads[node]=entry
        for j,head in enumerate(heads):
            child=objects[2*j+1:2*j+3] if j<3 else [empty,empty]
            c.mem_write(objects[j],pack('<I8xIfI8xII',0 if not j else 1 if j<3 else 2,
                                        0xffffffff,0 if j else split,head,*child))
        before=self.count.copy()
        c.mem_write(base.STACK,pack('<7I',base.CALL_END,OUT,IN+48,p0,p1,mask,0))
        c.reg_write(SP,base.STACK)
        c.reg_write(CW,0x027f)
        for reg,ptr in ((AX,IN+16),(CX,IN+32),(DX,IN)):c.reg_write(reg,ptr)
        c.emu_start(0x44eab0,base.CALL_END,count=6000000)
        assert c.reg_read(IP)==base.CALL_END,hex(c.reg_read(IP))
        change=self.count-before
        result=struct.unpack('<i',c.mem_read(OUT,4))[0]
        assert change['world']==1 and change['prepared']==1+change['model']
        assert change['sector']>0 if result<=0 else not change['sector']
        assert change['swap']==change['capsule']
        return result,self.visits,change

zero=(0,0,0)
origin=(1000,0,0)
high=(1012,0,0)
low=(988,0,0)
def target(slot=12,owner=NONE,node=0,flags=0,model=0,mask=MASK,org=origin,
           angles=zero,mins=(-1,-1,-1),maxs=(1,1,1)):
    return pack('<5iI12f',slot,owner,node,flags,model,mask,*org,*angles,*mins,*maxs)
def req(targets,start=high,end=low,mask=MASK,previous=0,passes=(536,0),
        owners=(NONE,NONE),split=1000):
    return pack('<iI6f4ifi',previous,mask,*start,*end,*passes,*owners,split,len(targets))+b''.join(targets)

"""Execute the original GAME in the E0397 empty world with divergent angles."""
from pathlib import Path
import sys,hashlib,struct,json
parent=Path('docs/optimization/native-game-runtime/evidence/iteration-0395/motion.py')
exec(parent.read_text(encoding="utf-8").split('\ncases=[]')[0])
w=Path('build/native-game-runtime/iteration-0397')
class Angles(Probe):
    def invoke(self,ip):
        self.vector(a+0x124,(8,65,112))
        self.vector(a+0x138,(4,280,233))
        self.vector(self.entity+0xec,(0,18,0))
        self.cpu.mem_write(a+0x148,data(311))
        self.cpu.mem_write(a+0xf4,struct.pack('<2f',5,13))
        self.put(a+0x134,self.override)
        self.put(a+0x260,41)
        self.cpu.mem_write(a+0x269,b'\x19')
        self.yaw=0.
        super().invoke(ip)
    def observe(self,cpu,ip,size,_):
        s=cpu.reg_read(UC_X86_REG_ESP)
        if ip==ref['TRAP'] and self.get(s+4)==0x70:
            assert self.get(s+8)==0x70064000 and self.get(s+12)==1 and self.get(s+24)==1
            cpu.mem_write(self.get(s+16),struct.pack('<2f',*self.rotation))
            self.vector(self.get(s+20),self.delta)
            self.events.append('root_goal')
            self.stop_after_call(result=0)
            return
        if ip==0x20054c10:self.yaw=asfloat(cpu.mem_read(s+8,4))
        for at,name in [(0x20054c10,'offset'),(0x20055840,'target'),(0x20054de0,'body'),(0x20054cf0,'look'),(0x2000ec70,'rotate')]:
            if ip==at:self.events.append(name)
        super().observe(cpu,ip,size,_)
out=[]
def check(mode,override,rotation,delta):
    p=Angles(raw)
    p.override=override
    p.rotation=rotation
    p.run(mode,delta,0,2047)
    assert p.inputs and p.outputs and p.result==1
    assert p.get(a+0x260)==41 and p.cpu.mem_read(a+0x269,1)==b'\x19'
    assert p.events[-1]=='prepare_dobj'
    def read(offset,n):
        return struct.unpack('<'+str(n)+'f',p.cpu.mem_read(a+offset,4*n))
    row=dict(mode=mode,override=override,q=rotation,delta=delta,yaw=p.yaw,events=p.events,
        base=read(0x124,3),alt=read(0x138,3),desired=read(0x148,1)[0],body=p.vector(p.entity+0xec),
        look=read(0xf4,11),physics=p.pose[0],local=p.pose[1],world=struct.unpack_from('<3f',p.inputs,44))
    out.append(row)
    print(mode,override,rotation,row['yaw'],row['desired'],row['body'][1],row['world'])
for mode,ov,q in [(6,0,(0,1)),(4,1,(0,1)),(4,0,(1,1)),(6,1,(-1,1)),(3,1,(.2,.9)),(2,1,(1,1)),(5,0,(.125,.75)),(7,0,(0,1)),(0,1,(.875,.25))]:
    check(mode,ov,q,(2,-1,3))
print('constants',struct.unpack('<fdf',pbytes:=bytes(Angles(raw).cpu.mem_read(0x2009a2ac,16))))
(w/'ORIGINAL.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],cases=out),indent=2)+'\n').encode())

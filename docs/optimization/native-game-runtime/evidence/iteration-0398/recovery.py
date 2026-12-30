"""Replay the zero-result path of GAME with controlled trace and node providers."""
from pathlib import Path
parent=Path('docs/optimization/native-game-runtime/evidence/iteration-0395/motion.py')
exec(parent.read_text(encoding="utf-8").split('\ncases=[]')[0])
w=Path('build/native-game-runtime/iteration-0398')
class Blocked(Probe):
    def observe(self,cpu,ip,size,_):
        s=cpu.reg_read(UC_X86_REG_ESP)
        def arg(n):return self.get(s+4+n*4)
        if ip==ref['TRAP'] and arg(0)==0x33:
            assert arg(6)==slot and arg(7)==0x02820011
            record=b''.join(bytes(cpu.mem_read(arg(k),12)) for k in (2,5,3,4))
            self.traces.append(record)
            start=self.vector(arg(2))
            cpu.mem_write(arg(1),struct.pack('<7fIIIHH4B',0,*start,0,0,1,0,1,0,2046,0,0,0,1,1))
            self.events.append('solid')
            self.stop_after_call(result=0)
        elif ip==0x2006f0b0:
            assert cpu.reg_read(UC_X86_REG_EAX)==self.entity+0xe0
            assert [arg(i) for i in (0,1,3,4)]==[0x43c00000,0x43000000,64,0xffffffff]
            self.events.append('nearby')
            for j,pos in enumerate(self.nodes):
                ptr=0x70068000+j*0x80
                self.vector(ptr+0x38,pos)
                self.put(arg(2)+8*j,ptr)
                self.put(arg(2)+8*j+4,0)
            self.stop_after_call(result=len(self.nodes))
        else:super().observe(cpu,ip,size,_)
p=Blocked(raw)
print([asfloat(p.cpu.mem_read(addr,4)) for addr in [0x2009a2f0,0x2009a1bc,0x2009a598]])
def sample(nodes):
    p=Blocked(raw)
    p.nodes=nodes
    p.run(4,(2,-1,3),0,2046)
    assert p.result==0 and p.events.count("nearby")==1 and p.events[-2:]==["publish","prepare_dobj"]
    return p
cases=[]
blob=bytearray()
for nodes in ([[]]+[[(5,6,7+dz)] for dz in [128,8,7.75,0,-.25,-8,-17.999,-18,-18.001,-128]]+
             [[(5,6,12),(8,6,11)],[(8,6,11),(5,6,12)],[(5,6,19),(10,6,8)],
              [(6,6,12),(8,6,11),(5,6,14),(6,6,11),(5,6,10)],[(6,6,12)]*63+[(5,6,8)]]):
    p=sample(nodes)
    assert p.vector(p.entity+0xe0)==p.vector(a+0x26c) and p.get(a+0x2ac)==0
    physics=bytes(p.cpu.mem_read(a+0x26c,264))
    cases.append(dict(nodes=len(nodes),first=nodes[:5],last=nodes[-1:],order=p.events,
        ground=p.get(a+0x284)&65535,position=p.vector(a+0x26c),velocity=p.vector(a+0x278)))
    print(len(nodes),p.vector(a+0x26c))
    blob.extend(p.inputs+physics+struct.pack('<III',len(nodes),len(p.traces),p.get(0x20125634)))
    for pt in nodes:blob.extend(struct.pack('<3f',*pt))
    blob.extend(b''.join(p.traces))
(w/'vectors.local').write_bytes(blob)
(w/'ORIGINAL.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],cases=cases,
    controlled='solid collision and ordered query replies',vectors_sha256=hashlib.sha256(blob).hexdigest()),indent=2)+'\n').encode())

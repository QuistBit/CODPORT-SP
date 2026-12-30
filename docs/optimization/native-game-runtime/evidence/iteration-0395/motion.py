"""Trace x86 movement owners with a controlled delta, empty traces and DObj sink."""
from pathlib import Path
import runpy,struct,hashlib,sys,json
from unicorn.x86_const import (UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_FPCW, UC_X86_REG_EAX)
from unicorn import UcError
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0395')
ref=runpy.run_path(str(ev/'iteration-0339/verify_retail_actor_grenade_reference.py'))
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==ref['GAME_SHA256']
a,stop,sp,slot=ref['ACTORS'],ref['STOP'],ref['STACK']+0xf000,ref['SLOT']
def data(x):return struct.pack("<f",x)
def asfloat(b):return struct.unpack("<f",b)[0]
class Probe(ref['Fixture']):
    def run(self,mode,delta,angle,ground):
        self.events=[]
        self.traces=[]
        self.delta=delta
        self.pose=None
        self.inputs=None
        self.outputs=None
        self.put(a+0x264,mode)
        self.put(a+0x284,ground)
        self.put(a+0x2a4,1)
        self.put(a+0x2a8,slot)
        self.put(a+0x2b4,50)
        self.put(a+0x2d0,0x02820011)
        self.put(a+0x35c,2047)
        self.vector(a+0x2b8,(-15,-15,0))
        self.vector(a+0x2c4,(15,15,72))
        self.vector(a+0x278,(10,5,0))
        self.put(a+0x120,1)
        self.vector(a+0x124,(0,angle,angle))
        self.vector(self.entity+0xec,(0,angle,0))
        self.cpu.mem_write(a+0x148,data(angle))
        self.cpu.mem_write(0x2012f968,data(800))
        self.put(0x20298a6c,0xffffffff)
        self.put(0x202dfcf0,0x70064000)
        self.put(0x200e9ad0,1)
        self.put(0x20125634,0)
        self.invoke(0x200696e0)
    def invoke(self,ip):
        self.put(sp,stop)
        self.put(sp+4,slot)
        self.cpu.reg_write(UC_X86_REG_ESP,sp)
        self.cpu.reg_write(UC_X86_REG_FPCW,0x27f)
        try:self.cpu.emu_start(ip,stop,count=50000)
        except UcError:
            print(self.events,hex(self.cpu.reg_read(UC_X86_REG_EIP)),[hex(x) for x in self.recent[-12:]])
            raise
        assert self.cpu.reg_read(UC_X86_REG_EIP)==stop
    def observe(self,cpu,ip,size,_):
        if not hasattr(self,'recent'):self.recent=[]
        self.recent.append(ip)
        s=cpu.reg_read(UC_X86_REG_ESP)
        def arg(n):return self.get(s+4+n*4)
        if ip==ref['TRAP']:
            op=arg(0)
            if op==0x70:
                assert arg(1)==0x70064000 and arg(2)==1 and arg(5)==1
                cpu.mem_write(arg(3),struct.pack('<2f',0,1))
                self.vector(arg(4),self.delta)
                self.events.append('root')
            elif op==0x33:
                assert arg(6)==slot and arg(7)==0x02820011
                record=b''.join(bytes(cpu.mem_read(arg(k),12)) for k in (2,5,3,4))
                self.traces.append(record)
                cpu.mem_write(arg(1),data(1)+record[12:24]+bytes(24)+struct.pack('<HHI',2047,0,0))
                self.events.append('trace')
            elif op==0x7b:
                assert arg(1)==slot and arg(2)==0x3d4ccccd
                self.events.append('prepare_dobj')
            else:raise AssertionError(hex(op))
            self.stop_after_call(result=0)
        elif ip==ref['NOTIFY']:
            assert arg(0)==slot and arg(2)==arg(3)==0
            self.events.append('ground_change')
            self.stop_after_call()
        elif ip==0x20052dc0:
            self.events.append('prepare')
        elif ip==0x20051180:
            self.events.append('movement')
            self.pose=(self.get(a+0x2ac),self.vector(a+0x298))
        elif ip==0x200669b0:
            self.events.append('physics')
            self.inputs=bytes(cpu.mem_read(a+0x26c,264))
        elif ip==0x20051388:
            self.outputs=bytes(cpu.mem_read(a+0x26c,264))
            self.result=cpu.reg_read(UC_X86_REG_EAX)
        elif ip==0x20051672:
            self.events.append('publish')
        elif ip==0x70010060:
            self.vector(arg(1),self.args[arg(0)])
            self.stop_after_call()
cases=[]
vectors=bytearray()
for mode,delta,angle,ground in [(0,(0,0,0),0,2046),(4,(2,-1,3),0,2046),(4,(2,-1,3),0,2047),(6,(2,-1,3),0,2047),
                              (5,(2,-1,3),0,2047),(2,(2,-1,3),0,2047),(6,(2,-1,3),90,2047),(3,(2,-1,3),0,2046),(7,(2,-1,3),0,2046)]:
    p=Probe(raw)
    p.run(mode,delta,angle,ground)
    print(mode,angle,p.events,p.pose,p.vector(a+0x298),p.vector(p.entity+0xe0))
    assert p.inputs and p.outputs and p.result==1
    assert p.events[-1]=='prepare_dobj' and p.get(a+0x2ac)==0
    assert p.get(a+0x25c)==(mode or 4) and p.get(a+0x268)&255==1
    assert p.vector(a+0x26c)==p.vector(p.entity+0xe0)
    cases.append(dict(mode=mode,angle=angle,ground=ground,root=delta,order=p.events,
        movement=p.pose,world=p.vector(a+0x298),position=p.vector(a+0x26c),
        velocity=p.vector(a+0x278),counter=p.get(0x20125634),trace_count=len(p.traces)))
    vectors.extend(p.inputs+p.outputs+struct.pack('<III',p.result,p.get(0x20125634),len(p.traces))+b''.join(p.traces))
p=Probe(raw)
p.put(a+0x264,8)
p.put(a+0x284,0xbeef07fe)
p.put(0x200e9960,0x70010060)
p.vector(a+0x26c,(55,56,57))
p.vector(a+0x298,(5,6,7))
p.vector(p.entity+0xe0,(5,6,7))
p.args=((6.5,6,8),(-12.125,95.125,-7))
p.invoke(0x20069590)
assert p.get(a+0x284)==0xbeef07ff and p.vector(a+0x26c)==(55,56,57)
assert p.vector(a+0x278)==(30,0,20) and p.vector(a+0x298)==(0,0,0)
assert p.vector(p.entity+0xe0)==p.args[0] and p.vector(p.entity+0xec)==p.args[1]
orient=p.vector(a+0x124)
print('lerp',orient)
(w/'physics.local').write_bytes(vectors)
(w/'ORIGINAL.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],cases=cases,lerp_orientation=orient,
    physics_sha256=hashlib.sha256(vectors).hexdigest()),indent=2)+'\n').encode())

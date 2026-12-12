"""Observe the ownership split in a full turn nested in Begin/End."""
from pathlib import Path
import runpy
e=Path(__file__).resolve().parent
exec((e/'angles.py').read_text(encoding="utf-8").split('\nfor mode,ov,q in')[0])
old=runpy.run_path(str(ev/'iteration-0389/verify_retail_prediction.py'))
class Rollback(Angles):
    def observe(self,cpu,ip,size,_):
        s=cpu.reg_read(UC_X86_REG_ESP)
        if ip==ref['TRAP']:
            op=self.get(s+4)
            if op in (0x81,0x69):
                self.events.append(hex(op))
                self.stop_after_call()
                return
        super().observe(cpu,ip,size,_)
    def take(self):
        def read(base,size):return bytes(self.cpu.mem_read(base,size))
        return dict(look=read(a+0xf4,8),axes=read(a+0xfc,36),base=read(a+0x120,20),
            alternate=read(a+0x134,20),desired=read(a+0x148,4),physics=read(a+0x26c,264),
            transform=read(self.entity+0xe0,24),ground=read(self.entity+10,2))
    def invoke(self,ip):
        for addr,val in [(old['SCRATCH_SLOT'],old['SAVED']),(old['SCRATCH_RECORD'],old['RECORD']),
                (old['LEVEL_DEPTH'],0),(old['LIVE'],old['ANIMS']),(old['SAVED'],old['ANIMS']),(0x202db224,ref['ENTITIES'])]:
            self.put(addr,val)
        self.vector(a+0x124,(8,65,112))
        self.vector(a+0x138,(4,280,233))
        self.vector(self.entity+0xec,(0,18,0))
        self.cpu.mem_write(a+0x148,data(311))
        self.cpu.mem_write(a+0xf4,struct.pack('<2f',5,13))
        self.cpu.mem_write(a+0xfc,struct.pack('<9f',1,0,0,0,-1,0,0,0,1))
        self.cpu.mem_write(self.entity+10,struct.pack('<H',2046))
        self.put(a+0x134,1)
        self.yaw=0.
        self.before=self.take()
        Probe.invoke(self,old['BEGIN'])
        Probe.invoke(self,ip)
        self.during=self.take()
        Probe.invoke(self,old['END'])
        self.after=self.take()
        assert self.get(old['LEVEL_DEPTH'])==0
p=Rollback(raw)
p.rotation=(-1,1)
p.run(6,(2,-1,3),0,2047)
assert all(p.before[k]!=p.during[k] for k in p.before)
restored=[k for k in p.before if p.before[k]==p.after[k]]
retained=[k for k in p.before if p.during[k]==p.after[k]]
print(p.events,restored,retained)
assert restored==['axes','base','alternate','desired','physics','transform']
assert retained==['look','ground']
(w/'ROLLBACK.json').write_bytes((json.dumps(dict(game=ref['GAME_SHA256'],events=p.events,
    restored=restored,retained=retained,changed_inside=list(p.before)),indent=2)+'\n').encode())

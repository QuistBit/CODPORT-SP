"""Observe retail GAME movement through the real ENGINE 0x7B and rollback."""
import sys,textwrap
from pathlib import Path
from types import SimpleNamespace
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0400')
args=SimpleNamespace(evidence=ev,game=Path(sys.argv[1]),engine=Path(sys.argv[2]))
src=(ev/'iteration-0389/verify_retail_prediction.py').read_text(encoding="utf-8")
prefix,trial=src.split('def verify(args):\n')
exec(prefix)
exec(textwrap.dedent(trial.split('    results = {}')[0]))
intern=0x70010110
class Ground(Trial):
    def register(self):
        self.put(0x200e9a94,intern)
        self.put(0x200e9ad0,1)
        self.cpu.reg_write(UC_X86_REG_ESP,stack_top)
        self.cpu.emu_start(0x2002f89f,0x2002f8bf,count=30)
        assert self.cpu.reg_read(UC_X86_REG_EIP)==0x2002f8bf and self.word(0x202e0670)==401
        self.word(0x202e066e,31)
    def sample(self):
        n=NODE_POOL+10*NODE_BYTES
        return dict(actor=self.word(actor+0x284),entity=self.word(self.entity+10),
            life=self.get(actor+0x2a4),origin=self.vector(self.entity+0xe0),
            physics=self.vector(actor+0x26c),mode=self.get(actor+0x2ac),
            clock=struct.unpack('<ffHHfff',self.dwords(n+0x28,24)))
    def observe(self,cpu,ip,size,ctx):
        stack=cpu.reg_read(UC_X86_REG_ESP)
        def arg(n):return self.get(stack+4+4*n)
        if ip==intern:
            assert self.dwords(arg(0),17)==b'groundEntChanged\0' and arg(1)==1
            self.stop_after_call(result=401)
        elif ip==trap and arg(0)==0x70:
            cpu.mem_write(arg(3),struct.pack('<2f',0,1))
            self.vector(arg(4),(2,-1,3))
            self.stop_after_call(result=0)
        elif ip==trap and arg(0)==0x33:
            assert arg(6)==slot and arg(7)==0x02820011
            v=self.vector(arg(2) if self.solid else arg(5))
            flag=int(self.solid)
            cpu.mem_write(arg(1),struct.pack('<7fIIIHH4B',1-flag,*v,0,0,flag,0,flag,0,2047-flag,0,0,0,flag,flag))
            self.stop_after_call(result=0)
        elif ip==0x2006f0b0:
            self.stop_after_call(result=0)
        elif ip==game_ref['NOTIFY']:
            assert [arg(i) for i in range(4)]==[slot,0,401,0]
            self.obs.append(['notify',self.sample()])
            if self.mutate:
                self.put(actor+0x2a4,0)
                self.word(self.entity+10,91)
                self.word(ENTITY_DOBJ+slot*2,0)
            self.stop_after_call()
        else:
            if ip==trap and arg(0)==0x7b:
                assert arg(1)==slot and arg(2)==TIME_BITS
                self.obs.append(['dispatch',self.sample()])
            if ip==0x47b190:self.prepared.append(arg(0))
            super().observe(cpu,ip,size,ctx)
def run(old,entity,solid,mutate=False):
    t=Ground()
    t.register()
    t.obs=[];t.prepared=[];t.solid=solid;t.mutate=mutate
    dobj=DOBJ_POOL+2*88
    t.word(ENTITY_DOBJ+2*slot,2);t.put(dobj,LIVE);t.word(dobj+0x12,slot+1)
    t.word(ANIMS+8,1);t.word(ANIMS+14,1);t.word(ANIMS+16,0)
    t.put(ANIMS+20,ANIMS+0x100);t.put(ANIMS+0x104,ANIMS+0x200)
    t.rows(LIVE,(9,10,0));t.rows(SAVED,(11,12,0));t.put(POOL_COUNT,4)
    for idx in (9,10,11,12):
        t.node(idx,0)
        n=NODE_POOL+idx*NODE_BYTES
        t.cpu.mem_write(n+0x28,struct.pack('<ffHHffff',.375,.125,3,2,.1,1,.5,1))
    t.word(FREE_HEAD,30)
    t.word(NODE_POOL+30*NODE_BYTES+0xa,31)
    t.word(NODE_POOL+31*NODE_BYTES+8,30)
    t.word(t.entity+10,entity)
    for off,val in [(0x120,1),(0x264,4),(0x284,old),(0x2a4,1),(0x2a8,slot),(0x2b4,50),(0x2d0,0x02820011),(0x35c,2047)]:
        t.put(actor+off,val)
    t.vector(actor+0x278,(10,5,0));t.vector(actor+0x2b8,(-15,-15,0));t.vector(actor+0x2c4,(15,15,72))
    t.cpu.mem_write(0x2012f968,struct.pack('<f',800))
    t.put(0x20298a6c,0xffffffff)
    before=t.sample()
    assert t.invoke(BEGIN)==[['0x81',LIVE,SAVED]]
    assert t.invoke(POSE)==[['0x7b',slot,TIME_BITS]]
    after=t.sample()
    getter=t.invoke(GROUND)
    t.invoke(END)
    end=t.sample()
    print(old,entity,solid,mutate,t.prepared,after,getter,end)
    return dict(before=before,events=t.obs,after=after,prepared=t.prepared,ground_read=getter,end=end)
samples=[run(*c) for c in [(2046,2047,False),(2047,2046,False),(2047,2046,True),(2046,2047,True),(2046,2046,False,True)]]
for i,s in enumerate(samples):
    before,after,end=s['before'],s['after'],s['end']
    rows=s['events']
    assert [r[0] for r in rows]==['notify']*(before['actor']!=after['actor'])+['dispatch']
    first=rows[0][1]
    assert first['actor']==first['entity']==after['actor'] and first['origin']==first['physics']
    assert not first['mode'] and all(row[1]['clock']==before['clock'] for row in rows)
    assert s['ground_read']==[['string',17 if after['actor']==2047 else 31]]
    assert end['actor']==before['actor'] and end['entity']==after['entity']
    assert end['clock']==before['clock'] and end['life']==1 and end['origin']==before['origin']
    if i==4:
        assert not s['prepared'] and after['entity']==91 and not after['life'] and after['clock']==before['clock']
    else:
        assert s['prepared']==[0,1] and after['clock'][:4]==(.375,.375,3,3) and after['clock'][-1]==.75
with zipfile.ZipFile(args.game.parent/'main/pak5.pk3') as z:
    death=z.read('animscripts/death.gsc')
    predict=z.read('animscripts/predict.gsc')
    assert all(b'groundEntChanged' in death.splitlines()[k-1] for k in (84,88))
    assert all(b'PredictOriginAndAngles' in predict.splitlines()[k-1] for k in (78,116))
(w/'GROUND.json').write_bytes((json.dumps(dict(game=sha(game),engine=sha(engine),death=sha(death),predict=sha(predict),
    token='groundEntChanged',notify_args=['slot',0,'token',0],cases=samples),indent=2)+'\n').encode())

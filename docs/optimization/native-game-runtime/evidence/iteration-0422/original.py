"""Same controlled fixture as E0423. Observe the stop call before and after 109."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0421/original.py').read_text(encoding="utf-8")
exec(src.split('\nsample(1)')[0])
work=Path('build/native-game-runtime/iteration-0422')
baseCommand=command
def command(op,p):
    baseCommand(op,p)
    if op==109 and not note:
        assert get(ent+0x29c)==rec
        events422.append(dict(at='109',args=[get(p+4+4*j) for j in range(2,8)],queue=q(),leaf=state(index)))
def watch(cpu,ip,n,_):
    if not note:
        assert get(ent+0x29c)==rec
        events422.append(dict(at='release',queue=q(),leaf=state(index)))
m.hook_add(UC_HOOK_CODE,watch,begin=0x2003702d,end=0x2003702d)
sample(0)
check("sibling bank",3,42)
for label,leaf,wt,up,goal,exit_only in [
 ('fading',4,.375,1.,0.,False),('inactive',4,0.,1.,0.,False),
 ('ancestor off',4,.375,0.,.75,False),('loop',3,.375,1.,.75,False),
 ('exit fading',4,.375,1.,0.,True)]:
    sample(1,1)
    check(label,leaf,43)
    floats(addr(leaf)+40,[.625,.5]);put(addr(leaf)+48,7+(6<<16))
    floats(addr(leaf)+52,[.35,goal,wt,.5])
    floats(addr(1)+52,[.15,up,up,1.])
    sibling=7-leaf
    if node(sibling):
        assert not state(sibling)[0]
        m.mem_write(addr(sibling)+4,struct.pack('<H',48))
        put(strings+8*48,1)
    before=states()
    events422=[]
    note=0
    m.reg_write(UC_X86_REG_ECX,actor)
    execute(label,0x20057610 if exit_only else 0x20036f60,['free'] if exit_only else [109,'free'])
    after=states()
    assert not get(ent+0x29c)
    print(label,before[leaf],after[leaf],after[1],q(),len(events422))
    if exit_only:assert before==after and q()['top']==1 and not events422
    else:
        assert [x['at'] for x in events422]==['109','release']
        assert all(x['queue']==dict(top=0,queue=[[3,0]]) for x in events422)
        assert events422[0]['leaf']==before[leaf] and events422[1]['leaf']==after[leaf] and not after[leaf][0]
    assert before[sibling]==after[sibling]
    if node(sibling):
        m.mem_write(addr(sibling)+4,b'\0\0')
        put(strings+8*48,0)
    evidence.append(dict(label=label,leaf=leaf,before=before,after=after,observations=events422))
out=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],cases=evidence)
(work/'TRACE.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())

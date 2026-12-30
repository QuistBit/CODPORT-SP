"""Vary only a named ancestor and goal during the owned 109 dispatch."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0422/original.py').read_text(encoding="utf-8")
exec(src.split('baseCommand=command')[0])
work=Path('build/native-game-runtime/iteration-0423')
baseCommand=command
observe=False
def command(op,p):
    baseCommand(op,p)
    if op!=109 or not observe:return
    assert index in [3,4] and node(index) and node(1)
    assert not state(1)[0]
    m.mem_write(addr(1)+4,struct.pack('<H',48))
    put(strings+8*48,1)
    floats(addr(1)+52,[.125,goal,.75,1.])
    floats(addr(index)+40,[.625,.5]);put(addr(index)+48,7+(6<<16))
    floats(addr(index)+52,[.35,0.,.375,.5])
    evidence.append(dict(leaf=index,goal=goal,argv=[get(p+4+4*j) for j in range(2,8)],before=[state(index),state(1)]))
sample(0)
for k in (3,4):
    check('prime',k,42)
    for goal in (0.,.5):
        observe=True
        check('repeat',k,43,seed=True)
        for stop in (False,True):
            if stop:
                note=0
                execute('stop',0x20036f60,[109,'free'])
            leaf,branch=state(index),state(1)
            evidence[-1].update(stop=stop,after=[leaf,branch])
            print(k,goal,stop,leaf,branch)
            assert branch[0]==(48 if goal else 0)
            assert word(strings+8*48)==int(bool(goal))
            assert leaf[0]==(0 if stop else 43)
            assert leaf[2:6]==([.625,.5,7,6] if stop or k==3 else [0]*4)
            m.mem_write(addr(1)+4,b'\0\0')
            put(strings+8*48,0)
        observe=False
        if not goal:check('prime',k,42,seed=True)
out=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],cases=evidence)
(work/'TRACE.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())

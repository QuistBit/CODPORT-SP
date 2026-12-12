"""Vary only future state, record and operation in the supplied local fixture."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0419/original.py').read_text(encoding="utf-8")
exec(src.split("check('first'")[0])
from unicorn.x86_const import UC_X86_REG_ECX
work=Path('build/native-game-runtime/iteration-0421')
put(actor,ent)
evidence=[]
def q():
    n=get(actor+0xa0)
    return dict(top=get(actor+0xbc),queue=[[get(actor+0x38+j*8),get(actor+0x3c+j*8)] for j in range(n)])
def sample(top,pending=None):
    put(actor+0xa4,4,9)
    put(actor+0xbc,top)
    put(actor+0xa0,int(bool(pending)))
    if pending:put(actor+0x38,pending,9)
def observe(label,release=False):
    global note
    note=0
    before=q()
    leaf=state(index)
    live=bool(get(ent+0x29c))
    set109=live and not release and bool(word(rec+72))
    m.reg_write(UC_X86_REG_ECX,actor)
    execute(label,0x20057610 if release else 0x20036f60,([109] if set109 else [])+(['free'] if live else []))
    assert not get(ent+0x29c)
    after=q()
    expected=before
    if not release and before['top']==1:
        expected=dict(top=0,queue={0:[[3,0]],1:[[3,0]],2:[]}[before['queue'][0][0] if before['queue'] else 0])
    assert after==expected
    if set109:
        assert not state(index)[0] and leaf[2:6]==state(index)[2:6]
    else:assert state(index)==leaf
    evidence.append(dict(label=label,record=live,before=before,after=after,actions=list(events),
        name_before=leaf[0],name_after=state(index)[0],phase_cycle_preserved=leaf[2:6]==state(index)[2:6]))
sample(1)
check('direct with top',4,42)
sample(1,1)
check('reuse with pending replace',4,43,seed=True)
assert rows[-1]['same_address'] and rows[-1]['previous']
evidence.append(dict(label='direct reuse',before=q(),same_address=True,queue_unchanged=True,actions=rows[-1]['events']))
observe('state exit',True)
assert state(4)[0]==43
observe('state exit again',True)
observe('stop pending replace no record')
sample(1,2)
check('pending push',4,44)
observe('stop pending push')
sample(1)
check('top nine',3,45)
floats(addr(3)+40,[.625,.5]);put(addr(3)+48,7+(6<<16))
observe('stop top nine')
observe('stop already drained')
sample(1)
check('zero clip',4,46)
put(rec+72,0)
observe('stop clip zero')
sample(0)
check('no state',3,47,seed=True)
observe('stop non nine')
sample(1,2)
observe('pending push no record')
out=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],rows=evidence,
    scope='Controlled future stack and record, actual reducer and handlers, no scheduler. Clip zero is a synthetic field test.')
(work/'ORIGINAL.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print('PASS',len(evidence))

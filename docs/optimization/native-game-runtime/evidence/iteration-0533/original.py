from pathlib import Path
import hashlib,json,struct
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0463/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nresults=[]')[0])
work=Path('build/native-game-runtime/iteration-0533')
from unicorn.x86_const import UC_X86_REG_EDI as DI
from collections import Counter
import random

import runpy
fixtures=runpy.run_path(str(work/'cases.py'),run_name='verify')
failures={0x4608a3:'leaf-owner',0x460912:'leaf-object',0x460992:'leaf-range',0x4609ce:'leaf-key',
          0x46034e:'parent-missing',0x4601e3:'parent-owner',0x460252:'parent-object',0x460340:'parent-key',
          0x4602f2:'parent-range',0x4605d2:'store-owner',0x46068a:'store-range'}
methods={0x4603c0:'write-index',0x460090:'clear-parent',0x460750:'clear',
         0x45f1d0:'copy',0x45f0d0:'remove-numeric',0x45f180:'remove-string'}
def read_case(c,developer=0):
    data=fixtures['observation'](c)
    code,nodes=seed(data,developer)
    actor_state(0,100)
    for offset in (0x80,0xf8,0x68,0x6c,0x7c):put(0x200e9900+offset,get(0x8d88d0+offset))
    stores=[];ops=[];flow=[];problems=[];allpc=[]
    def step(p):
        fp=m.reg_read(BP);off=get(fp+12)-heap;sp=get(fp+8)
        op=code[off];allpc.append(off)
        if op==0x21:
            v,k=vec(sp,2)
            stores.append(None if not k else v if k==5 else ['type',k])
        if op in (0x15,0x16,0x17,0x21):ops.append(op)
    def visit(pc):
        if pc in failures:
            problems.append(failures[pc])
            m.reg_write(PC,end);m.emu_stop();return
        if pc in (0x4603c0,0x460090,0x460750):
            assert ops[-1]=={0x4603c0:21,0x460090:22,0x460750:23}[pc]
        flow.append(methods[pc])
    hook(0x463887,step)
    for pc in (*failures,*methods):hook(pc,visit)
    tid=run(0x4693f0,144,0,nodes['probe'],0)&65535
    assert problems==([c['problem']] if c['problem']else []),(c['tag'],problems,ops,flow,stores)
    if not problems:
        run(0x469560,tid)
        assert not get(0xa6cfc8) and get(0xa6cf90)==0xa68e70 and not get(0xa6cfd4)
        assert stores[-len(c['values']):]==c['values'],(c['tag'],stores,c['values'],ops,flow)
    return dict(tag=c['tag'],source=sha(data),developer=developer,ops=ops,flow=flow,visits=len(allpc),diagnostics=problems,
        answers=stores[-len(c['values']):]if not problems else [])
rows=[]
for i,c in enumerate(fixtures['cases']):
    try:rows.append(read_case(c))
    except Exception:print('at',i,c['tag']);raise
def group(prefix):
    return [s for s in rows if s['tag'].startswith(prefix)]
for row in rows:
    ops=row['ops'];trace=row['flow']
    assert ops.count(21)==trace.count('write-index') and ops.count(22)==trace.count('clear-parent') and ops.count(23)==trace.count('clear')
    current=None
    for k in trace:
        if k in ('clear','clear-parent','write-index'):current=k
        if k=='copy':assert current=='write-index',row
        if k.startswith('remove-'):assert current=='clear',row
    if row['tag'].startswith('root') and '-rhs' in row['tag']:
        literal=row['tag'].endswith('rhs0')
        assert ops.count(23)==int(literal) and ('copy'in trace)==(not literal),row['tag']
flow=Counter(s for row in rows for s in row['flow'])
counts=dict(calls=len(rows),errors=sum(bool(r['diagnostics']) for r in rows),values=sum(len(r['answers'])for r in rows),
    stores=sum(r['ops'].count(0x21)for r in rows),visits=sum(r['visits']for r in rows),events=flow)
out=dict(game=sha(game),engine=sha(image),prior=sha(prior),counts=counts,methods={hex(k):v for k,v in methods.items()},
    diagnostics={hex(k):v for k,v in failures.items()},cases=rows,
    scope='Synthetic scripts in the original ENGINE compiler and interpreter. GAME receiver 144 prepared through E0465. Failures observe the first diagnostic branch. No source map load or serialization claim.')
print(counts)
(work/'ORIGINAL.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())

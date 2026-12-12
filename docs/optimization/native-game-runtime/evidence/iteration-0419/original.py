"""Actor-only inquiry. Reuse the local paired E0414 tree and definitions."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0412/original.py').read_text(encoding="utf-8")
exec(src.split('run("first"')[0].replace('if seed and (leaf==3 or not token)', 'if (seed or label=="explicit loop") and (leaf==3 or not token)').replace('0x20037050 if note','0x20066b80 if note').replace('    if op==115:', '    if op==109:restarts.append(a(7))\n    if op==115:'))
work=Path('build/native-game-runtime/iteration-0419')
actor=0x70008000
put(ent,11)
put(ent+0x108,actor)
put(ent+0x10c,actor+0x700)
put(ent+0x1d8,100)
put(ent+0x2c0,0)
put(0x202db23c,actor)
put(0x202dfcf0,t)
put(actor+0xa4,4,0)
put(actor+0xbc,0)
put(actor+0x2a4,1)
put(0x202dfa24,456)
restarts=[]
calls=[]
def visit(cpu,ip,n,_):calls.append(ip)
for target in (0x20036c70,0x20012d50,0x20037050):
    m.hook_add(UC_HOOK_CODE,visit,begin=target,end=target)
def check(label,leaf,note,root=0,seed=False):
    a=bytes(m.mem_read(actor+0x38,0x88))
    before=get(ent+0x29c)
    calls.clear()
    restarts.clear()
    run(label,leaf,note,root,seed)
    assert a==bytes(m.mem_read(actor+0x38,0x88))
    assert calls==([0x20036c70,0x20012d50] if note else [])
    assert restarts==[int(bool(note) and leaf!=3)]
    if note:
        assert get(rec+72)==20<<16|leaf
        assert (get(rec+76)&65535)==root
    rows[-1].update(previous=bool(before),same_address=bool(before and get(ent+0x29c)==before),
                    constructor=calls.count(0x20012d50),restart=restarts[0],queue_region_unchanged=True)
    del rows[-1]['record']
    print(label,rows[-1]['events'],state(leaf)[:6])
check('first',4,42)
check('repeat',4,43,seed=True)
check('loop',3,44)
check('repeat loop',3,45,seed=True)
check('outside',2,46)
check('explicit',4,47,1)
check('explicit repeat',4,48,1,True)
check('explicit loop',3,42,1)
check('explicit loop repeat',3,43,1,True)
check('stop',3,0,seed=True)
assert sum('allocate' in r['events'] for r in rows)==1
assert sum('free' in r['events'] for r in rows)==1
out=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],rows=rows[2:],
  controlled="E0414 synthetic five-node tree, VM arguments, allocation, constant clips, attached Actor with zero pending depth, passive look and supplied tree, phase seeds, no AI scheduler.")
(work/'ORIGINAL.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())

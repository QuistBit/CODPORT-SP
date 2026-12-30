"""Observe pre- and post-publication barriers on the E0438 original setup."""
from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0436')
work440=Path('build/native-game-runtime/iteration-0440')
previous=json.loads((ev/'ORIGINAL.json').read_bytes())
src=(ev/'original.py').read_text(encoding="utf-8-sig").split('exec(body3,scope)')[0]
exec(src)
probe=r"""
publish_events=[]
def state():
    return dict(pos=read(child+0xe0),angles=read(child+0xec),base=read(child+0x20),
        trajectory=get(child+0x14),rotation=bytes(m.mem_read(child+0x38,36)),
        mode=get(client+4),ps=read(client+0x14),history=read(client+0x74bc,6),acc=read(client+0x364),
        height=read(client+0xc0,1)[0],health=get(client+0xe4))
def observe(cpu,ip,n,_):
    if ip==0x20045490:
        publish_events.append((ip,state()))
    elif ip in (0x20045653,0x20012b0c):
        if ip==0x20045653:
            assert get(reg(SP))==66 and get(reg(SP)+4)==child
            assert not any(m.mem_read(child+0x18,8)) and not any(m.mem_read(child+0x2c,12))
        publish_events.append((ip,state()))
    elif ip==0x20012b4c and publish_events and publish_events[-1][0]==0x20012b0c:
        publish_events.append((ip,state()))
for address in (0x20045490,0x20045653,0x20012b0c,0x20012b4c):
    m.hook_add(UC_HOOK_CODE,observe,begin=address,end=address)
"""
exec(probe+body3,scope)
data=scope['publish_events']
tape=scope['samples']
assert hashlib.sha256(tape).hexdigest()==previous['private']['sha256']
assert scope['receipt']['tail']==previous['tail']
assert len(data)==28
out=[]
for k in range(0,len(data),4):
    block=data[k:k+4]
    assert [ip for ip,v in block]==[0x20045490,0x20045653,0x20012b0c,0x20012b4c]
    entry,link,returned,copied=[v for ip,v in block]
    assert link==returned and link['ps']==entry['ps'] and link['base']==link['pos'] and link['trajectory']==1
    assert link['angles']==entry['angles'] and link['rotation']==entry['rotation']
    assert copied==dict(link,ps=link['pos'])
    assert link['mode']==entry['mode'] and link['mode'] in (1,5)
    assert link['height']==entry['height']
    out.append(dict(mode=entry['mode'],height=entry['height'],trajectory=link['trajectory'],
        distinct_pre_copy=link['ps']!=link['pos'],changed_history=link['history']!=entry['history'],
        changed_accum=link['acc']!=entry['acc'],angles_preserved=True))
assert any(i['changed_accum'] for i in out) and any(i['distinct_pre_copy'] for i in out)
result=dict(game=previous['game'],engine=previous['engine'],matched_tape=previous['private'],
    boundaries=['45490','45653','12B0C','12B4C'],cases=out)
(work440/'original.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS',len(out),{k:sum(r[k] for r in out) for k in ('distinct_pre_copy','changed_history','changed_accum')})

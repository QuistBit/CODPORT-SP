"""Bind the E0477 conversion inputs to GAME's actual type 13 terrain reader.
The E0474 queries carry controlled responses, never a game collision claim."""
from pathlib import Path
import json,hashlib,sys
from unicorn.x86_const import UC_X86_REG_ECX as CX,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('cases=[]')[0])
w=Path('build/native-game-runtime/iteration-0501')
support=json.loads(pinned(472,'REFERENCE.json'))
assert support['game']==sha(game)
assert get(0x2004d5cd)==0x820011
def service(u,addr,size,ctx):
    global index
    assert arg(1)==51 and arg(7)==slot and arg(8)==0x820011
    t=profile['traces'][index]
    assert [vec(arg(i),3) for i in [3,4,5,6]]==t['q']
    v=t['response']
    put(arg(2),*v[:4]);m.mem_write(arg(2)+47,bytes([v[4]]))
    index+=1;ret(0)
trap=heap+0x100000
m.hook_add(UC_HOOK_CODE,service,begin=trap,end=trap)
put(0x200a4834,trap)
m.reg_write(UC_X86_REG_FPCW,0x027f)
results=[]
for j,(i,k) in enumerate([(0,0),(1,9),(2,0),(3,6),(4,9),(5,0),(6,11),(8,11),(9,10),(10,12),(11,8),(0,7)]):
    init()
    row=ref['cases'][i];profile=support['cases'][k]
    slot=144+j%2
    assert not row['flag'] and profile['entry']
    cells=row['saved']
    if row['queries']:cells=row['sample']
    assert len(cells)==6
    loc=body(slot,0,cells)
    e=entity(slot)
    put(e+0xe0,*profile['origin']);put(e+0xf0,profile['yaw']);put(e+0x13c,0x820011)
    assert current(slot)==loc
    index=0
    if row['queries']:
        m.reg_write(CX,e)
        run(0x2004d310,0)
        assert index==len(profile['traces'])
        assert vec(loc+12,3)==profile['after']['cells'][3:]
    else:assert vec(loc,6)==row['final'][2:]
    assert vec(loc,3)==cells[:3]
    results.append(dict(slot=slot,input=row['input'],mode=row['mode'],label=row['label'],saved=row['saved'],
        before=cells,profile=k,traces=index,final=vec(loc,6)))
print('type13',len(results),'queries',sum(r['traces'] for r in results))
(w/'REFERENCE.json').write_bytes((json.dumps(dict(game=sha(game),mask=0x820011,cases=results),indent=2)+'\n').encode())

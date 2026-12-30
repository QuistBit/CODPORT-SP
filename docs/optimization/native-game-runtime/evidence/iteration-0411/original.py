"""Trace the user's GAME destruction path and held ENGINE client references.
Use the same pinned fixture limits as E0409 for association and publication."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0407/original.py').read_text(encoding="utf-8")
exec(src.split('model(0);setdef(16)')[0].replace('exec(header)',"""header=header.replace('events.clear();put(stack,end,slot)','events.clear();put(stack,end,ent if start==0x20046200 else slot)')
header=header.replace('        if op==47:', '''        if op==67:
            assert get(p+8)==ent and field() and server_id() and not get(owned)
            events.append(op)
            return ret()
        if op==47:''')
exec(header)"""))
work=Path('build/native-game-runtime/iteration-0411')
put(0x202db224,ent-slot*712)
put(0x202db230,0,0,0x70007600)
put(0x200e9a00,0x70014100)
put(0x200e9a90,0x70014200)
def control(cpu,ip,n,_):
    p=reg(SP)
    if ip==0x70014100:
        assert get(p+4)==slot and get(p+8)==0
        assert not field() and not server_id() and get(owned)==1
        assert get(owned+4)==t and get(ent+0x98)==generation
        events.append("entity-release")
    if ip==0x70014200:
        assert ent<=get(p+4)<ent+712 and get(p+8)==0
    return ret()
for a in (0x70014100,0x70014200,0x2004dac0,0x20046090):
    m.hook_add(UC_HOOK_CODE,control,begin=a,end=a)
setdef(16)
for k in range(2):
    generation=3+k
    assert not get(0x202db230) and not get(0x202db234)
    put(ent+6,slot);put(ent+0x98,generation);model(3)
    execute('attach',bind,[145,89,94,92])
    t=field()
    h=server_id()
    if not k:publish('first transfer',[])
    else:
        assert h!=last and client_id()==last and mask(last)==1 and mask(h)==2
        assert get(owned+4)==prior and t!=prior
        publish('transfer replacement',[105,90])
        assert len(destroyed)==len(reclaimed)==1
    assert client_id()==h and mask(h)==3
    execute('free',0x20046200,[67,94,'entity-release'])
    assert get(ent+0x98)==generation+1 and not field()
    assert get(0x202db230)==get(0x202db234)==ent and not get(ent+0x2c4)
    assert not server_id() and client_id()==h and mask(h)==1 and tree(h)==t
    assert get(owned)==1 and not get(external)
    assert len(destroyed)==len(reclaimed)==k
    rows[-1].update(generation_after=get(ent+0x98),held_client=True,listed=True)
    last,prior=h,t
    if not k:put(0x202db230,0,0)
publish('empty transfer',[105,90])
assert destroyed==constructed and reclaimed==list(allocations) and len(destroyed)==2
assert not get(owned) and not client_id()
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],rows=rows,
 controlled="Empty non-Actor dependencies, unlink, registry and string leaves, initial slot and reuse after list removal. E0409 model, definition, allocator and bank-only constructor.")
(work/'ORIGINAL.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(len(rows),destroyed,reclaimed)

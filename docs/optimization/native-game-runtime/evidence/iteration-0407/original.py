"""Execute the user's GAME setmodel with actual ENGINE tree and DObj pools."""
from pathlib import Path
src=(Path('docs/optimization/native-game-runtime/evidence/iteration-0404/exchange.py')).read_text(encoding="utf-8")
header=src.split('model(3);setdef(16)')[0]
old='assert get(t)==definition and get(t+4)==1 and get(obj(h)+12)==t+8+2*get(definition+4)'
assert header.count(old)==1
header=header.replace(old,'''assert get(t)==definition and get(t+4) in (0,1)
            n=get(definition+4)
            assert get(obj(h)+12)==t+8+2*n+(1-get(t+4))*(3*n+1)''')
header=header.replace("        assert op in",'''        if op==47:
            k=get(p+8)-31
            assert 1<=k<=4
            lookups.append(k)
            return ret(names[k])
        if op==66:
            assert get(p+8)==ent and m.mem_read(ent+0x12d,1)[0]==requested
            events.append(op)
            return ret()
        assert op in''')
exec(header)
work=Path('build/native-game-runtime/iteration-0407')
assert get(0x2008a95c)==0x20032c70
names=[0x70004400+32*i for i in range(5)]
for i,a in enumerate(names):
    m.mem_write(a,(b'model%d'%i if i else b'')+b'\0')
put(0x200bdc78+4*4,0x70007000)
lookups=[]
def leaf(cpu,ip,n,_):
    if ip==0x70014000:
        assert get(reg(SP)+4)==0
        return ret(names[requested])
    assert ip==0x20081ebf
    return ret(int(get(reg(SP)+4)!=get(reg(SP)+8)))
for ip in (0x70014000,0x20081ebf):
    m.hook_add(UC_HOOK_CODE,leaf,begin=ip,end=ip)
put(0x200e994c,0x70014000)
def setmodel(label,index):
    global requested
    requested=index
    lookups.clear()
    execute(label,0x20032c70,[94]+([92] if index else [])+[66])
    assert lookups==list(range(1,index+1))
    assert field()==t and not get(owned) and not get(external)
    assert bool(server_id())==bool(index)
    rows[-1].update(model=index,lookups=list(lookups),next_bank=get(t+4))
    if index:
        assert tree(server_id())==t
        rows[-1].update(offset=get(obj(server_id())+12)-t)
model(0);setdef(16)
execute('select before model',bind,[145,89,94])
t=field()
assert t and not server_id()
publish('publish empty',[])
assert not client_id() and field()==t
setmodel('late model',3)
publish('first transfer',[])
a=client_id()
setmodel('same model',3)
assert server_id()!=a and client_id()==a
setmodel('clear before transfer',0)
assert client_id()==a
setmodel('different before transfer',4)
publish('replace',[])
setmodel('clear',0)
publish('empty after clear',[])
assert not client_id() and field()==t
execute('repeat selection',bind,[145,95])
setmodel('attach after empty transfer',3)
publish('last transfer',[])
setmodel('clear before stop',0)
execute('stop without model',detach,[94])
assert not field() and get(owned)==1
publish('dispose',[105,90])
assert not server_id() and not client_id() and not get(owned)
assert len(reclaimed)==len(allocations)==1 and len(constructed)==len(destroyed)==4
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],nodes=16,
    controlled='VM string, table names, comparison result, link leaf, allocator, model descriptor, post-bank construction and empty active state. Same boundaries as E0406.',
    allocation_bytes=list(allocations.values()),created=constructed,disposed=destroyed,rows=rows)
(work/'ORIGINAL.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(len(rows),constructed,destroyed,[(r['step'],r.get('offset'),r.get('next_bank')) for r in rows if 'model' in r])

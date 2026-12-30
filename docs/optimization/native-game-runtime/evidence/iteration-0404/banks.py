"""Same tree, actual refresh for model changes while a client holds the old DObj."""
from pathlib import Path
src=(Path(__file__).parent/'exchange.py').read_text(encoding="utf-8")
header=src.split('model(3);setdef(16)')[0]
old='assert get(t)==definition and get(t+4)==1 and get(obj(h)+12)==t+8+2*get(definition+4)'
assert header.count(old)==1
exec(header.replace(old,'''assert get(t)==definition and get(t+4) in (0,1)
            n=get(definition+4)
            assert get(obj(h)+12)==t+8+2*n+(1-get(t+4))*(3*n+1)'''))
put(0x200bdc78+4*4,0x70007000)
model(3);setdef(16)
execute('initial association',bind,[145,89,94,92])
t=field();a=server_id()
publish('initial ownership',[])
def offset(h):return get(obj(h)+12)-t
assert offset(a)==40 and get(t+4)==1
def rebuild(label,v):
    model(v);m.reg_write(AX,ent)
    execute(label,0x200448f0,[94,92])
    h=server_id()
    assert tree(h)==t and field()==t and not get(owned) and not get(external)
    rows[-1].update(offset=offset(h),next_bank=get(t+4))
    return h
b=rebuild('model change with client retained',4)
assert mask(a)==1 and mask(b)==2 and client_id()==a and offset(a)==40 and offset(b)==89
c=rebuild('second model change before transfer',3)
assert destroyed==[b] and mask(a)==1 and mask(c)==2 and offset(c)==89 and offset(a)==40
publish('transfer surviving object',[])
assert destroyed==[b,a] and mask(c)==3 and tree(c)==t and get(t+4)==0
d=rebuild('model change after transfer',4)
assert mask(c)==1 and mask(d)==2 and offset(c)==89 and offset(d)==40
publish('transfer back',[])
assert destroyed==[b,a,c] and mask(d)==3 and tree(d)==t and not reclaimed
execute('remove',0x20046288,[94],0x20046314)
assert mask(d)==1 and get(owned)==1 and get(owned+4)==t
publish('last client releases', [105,90])
assert destroyed==[b,a,c,d] and not mask(d) and len(reclaimed)==len(allocations)==1
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],nodes=16,allocation_bytes=list(allocations.values()),
            controlled='Model index changes with one dummy descriptor, same constructor and allocation boundaries as exchange.py',
            created=constructed,disposed=destroyed,rows=rows)
(work/'BANKS.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('1 tree, handles',constructed,'release order',destroyed)

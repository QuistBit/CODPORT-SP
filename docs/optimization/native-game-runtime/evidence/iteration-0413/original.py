"""Follow the model-first order with no dynamic tree at SetModel time."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0407/original.py').read_text(encoding="utf-8")
exec(src.split('model(0);setdef(16)')[0].replace('next_bank=get(t+4)','next_bank=get(t+4) if t else None'))
work=Path('build/native-game-runtime/iteration-0413')
assert sys.argv[3] in ('joined','separated')
separated=sys.argv[3]=='separated'
model(0);setdef(3)
put(ent+0x134,0x20000)
t=field()
assert not t and not server_id() and not client_id()
setmodel('initial model without tree',3)
a=server_id()
assert a and not tree(a) and not get(obj(a)+12) and mask(a)==2
if separated:
    publish('model-only transfer',[])
    assert client_id()==a and mask(a)==3
execute('attach' if separated else 'attach before transfer',bind,[145,89,94,92])
t=field();b=server_id()
assert t and b and tree(b)==t and get(obj(b)+12)==t+14
assert len(constructed)==2 and destroyed==([] if separated else [a])
assert (client_id()==a and mask(a)==1) if separated else not client_id()
publish('transfer',[])
assert server_id()==client_id()==b and mask(b)==3
if separated:
    setmodel('clear while attached',0)
    assert not server_id() and client_id()==b
    execute('remove tree without model',detach,[94])
    publish('empty after clear',[105,90])
else:
    execute('detach',detach,[94,92])
    assert not field() and server_id() and not tree(server_id()) and mask(b)==1
    publish('transfer detached',[105,90])
assert not get(owned) and not get(external) and reclaimed==list(allocations)
t=0
if not separated:
    setmodel('clear model without tree',0)
    publish('dispose',[])
assert not server_id() and not client_id() and len(constructed)==len(destroyed)==(2 if separated else 3)
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],nodes=3,rows=rows,
    created=constructed,disposed=destroyed,controlled='E0409 string/getter, link boundary, allocator, model descriptor, slot, complete geometry skipped. Definition size fixed at three, no animation, actor or waiter.')
(work/('ORIGINAL-separated.json' if separated else 'ORIGINAL.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())
print([(x['step'],x['events']) for x in rows],constructed,destroyed)

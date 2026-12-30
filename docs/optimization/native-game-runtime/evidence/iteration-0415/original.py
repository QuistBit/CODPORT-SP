"""Trace VM entity lifetime through model and tree changes using the E0414 inputs."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0412/original.py').read_text(encoding="utf-8")
exec(src.split('run("first"')[0].replace('model(3)\nexecute', '''assert get(0x8d89d4)==0x45fd60 and get(0x8d89d0)==0x45f8f0
put(0x200e9a00,0x45f8f0,0x45fd60)
assert m.mem_read(0x13f9d52,1)[0]
model(3)
execute'''))
work=Path('build/native-game-runtime/iteration-0415')
mode=sys.argv[3]
assert mode in ('replace','detach','reuse','empty','held')
def identity(h):return word(obj(h)+18) if h else 0
def owner(n):
    v=0x9a8e68+n*12
    return [word(v),word(v+2),get(v+4)&31]
original=identity(client_id())
assert original and original!=slot and owner(original)[1]==slot
calls=[]
def see(cpu,ip,n,_):
    if ip in (0x45f8f0,0x45fd60):
        assert (get(reg(SP)+4),get(reg(SP)+8))==(slot,0)
        calls.append(['free' if ip==0x45f8f0 else 'get',hex(get(reg(SP))),owner(original)])
    if ip==0x477020:calls.append(['release',reg(AX),word(get(reg(SP)+4)+18)])
    if ip==0x47dc00:calls.append(['clear',reg(BX)==t,word(strings+8*42)])
for ip in (0x45f8f0,0x45fd60,0x477020,0x47dc00):
    m.hook_add(UC_HOOK_CODE,see,begin=ip,end=ip)
track=[]
def view(h):
    if not h:return None
    a=tree(h)
    return [h,mask(h),identity(h),int(a==t),get(obj(h)+12)-a if a else None]
def observe(label):
    track.append(dict(stage=label,server=view(server_id()),client=view(client_id()),
        original=owner(original),record=bool(get(ent+0x29c)),token=word(strings+8*42),
        nodes=get(0xa6d000),live_tree=field()==t,retiring=get(owned),reclaimed=len(reclaimed)))
    if label!='drain':
        assert states()==before and track[-1]['token']==1
    else:
        assert not get(0xa6d000) and not track[-1]['token'] and reclaimed==[next(iter(allocations))]
    if label=='change' and mode=='replace':
        assert server_id()!=client_id() and tree(server_id())==tree(client_id())==t
        assert get(obj(server_id())+12)-get(obj(client_id())+12)==16
    if label=='after change' and mode=='empty':assert not server_id() and not client_id() and field()==t
    if label=='free':assert owner(original)[2]==17 and not get(ent+0x29c)
    if label=='next':assert identity(server_id()) and identity(client_id())==original and tree(server_id())!=tree(client_id())
    if mode=='detach':assert get(ent+0x29c)==rec
    print(label,view(server_id()),owner(original))
def free():
    if mode=='held':
        # One controlled external object reference in addition to the mapping.
        m.mem_write(0x9a8e68+original*12,struct.pack('<H',1))
    execute("free",0x20046200,(["free"] if get(ent+0x29c) else [])+[67,94])
    assert get(ent+0x98)==generation+1 and not field()
    observe("free")
run("start",4,42)
before=states()
observe("start")
def main():
    if mode=='replace' or mode=='empty':
        setmodel('change model',4 if mode=='replace' else 0)
        observe('change')
        publish('transfer',[])
        observe('after change')
        if mode=='empty':
            setmodel('reattach model',3)
            observe('reattach')
            publish('transfer',[])
        free()
    elif mode in ('reuse','held'):
        free()
        put(0x202db230,0,0)
        put(ent+6,slot)
        put(ent+0x134,0x20000)
        model(3)
        execute("next",bind,[145,89,94,92])
        observe('next')
    else:
        execute('detach',detach,[94,92])
        observe('detach')
    publish('drain',[105,90])
    observe('drain')
try:main()
except:
    print('ip',hex(reg(IP)),events,calls)
    raise
assert [a for a in calls if a[0]=='clear']==[['clear',True,1]]
assert all(a[1]==0 for a in calls if a[0]=='release')
if mode in ('reuse','held'):
    assert (identity(server_id())==original)==(mode=='reuse')
else:assert all(not x['server'] or x['server'][2]==original for x in track)
print('PASS',mode,calls)
result=dict(mode=mode,game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],slot=slot,owner=original,calls=calls,trace=track)
(work/(mode+'.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())

from pathlib import Path
import hashlib,json,sys
def pinned_file(n,name):
    f=Path('docs/optimization/native-game-runtime/evidence')/('iteration-%04d'%n)/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data
exec(pinned_file(541,'original.py').decode().split('static=json.loads(')[0])
w=Path('build/native-game-runtime/iteration-0600')
# Execute the actual script method, the class dispatch and the immediate
# initializer. Supply only VM arguments, allocation, and the final VM push.
# The E0543 harness provides the engine/model calls and registry inputs.
def service_args(cpu,pc,n,d):
    if pc==arg_name:
        assert arg(1)==0
        row['args'].append(0)
        return ret(classes[kind])
    if pc==arg_origin:
        assert arg(1)==1
        row['args'].append(1)
        put(arg(2),*binary(location))
        return ret()
    if pc==arg_count:return ret(argc)
    if pc==arg_number:
        assert arg(1)==2 and argc==3
        row['args'].append(2)
        return ret(flags)
    if pc==alloc:
        assert not row['alloc']
        row['alloc']+=1
        return ret(e)
    if pc==vm_push:
        assert arg(1)==144 and arg(2)==0
        assert get(e+0x240)==item(kind) and us(e+0x12e)==classes[kind]
        assert row['links']==1
        row['pushed']+=1
        return ret()
    assert False
arg_name,arg_origin,arg_count,arg_number,vm_push=map(get,[0x200e9950,0x200e9960,0x200e9974,0x200e993c,0x200e998c])
alloc=0x20045fa0
for point_addr in [arg_name,arg_origin,arg_count,arg_number,vm_push,alloc]:
    m.hook_add(UC_HOOK_CODE,service_args,begin=point_addr,end=point_addr)
selected={cls:first(cls) for _,cls,_ in definitions if cls}
records=[]
for ordinal,(_,cls,model) in enumerate(definitions,1):
    if not cls:continue
    kind=selected[cls]
    assert 0<kind<=ordinal and definitions[kind-1][1]==cls
    for argc,flags,location in [(2,0,(0,0,0)),(3,0,(224,-64,2304)),(3,1,(-48,96,226))]:
        pattern=0
        row=dict(ordinal=ordinal,kind=kind,flags=flags,argc=argc,args=[],alloc=0,pushed=0,name_access=0,fields=[],models=0,extra=0,dobj=0,links=0,traces=[],diagnostics=0,release_entry=False)
        m.mem_write(e,bytes(712))
        w16(e+6,144)
        put(e+0x118,1)
        put(0x202db248,1);put(0x202db258,5000);put(0x202db26c,0)
        put(0x2012eea0+4*kind,0)
        call(0x20030f90)
        s=snap()
        assert row['alloc']==row['pushed']==row['links']==row['dobj']==1
        assert not row['traces'] and not row['name_access'] and not row['diagnostics'] and not row['release_entry']
        assert row['args']==list(range(argc)) and row['fields']==['random','wait','noise']
        assert s['next']==s['handler']==s['name']==0 and s['linked']==1 and s['mode']==kind
        assert s['pos']==list(location)==floats(e+0x20)
        assert s['angles']==[0,0,0 if flags else 90]==floats(e+0x44)
        assert s['box']==[-1,-1,-1,1,1,1] and s['flags']==0x8000 and s['contents']==0x407c0108
        assert s['ground']==(0 if flags else 2047) and get(e+0x130)==flags
        row['result']=s
        records.append(row)
assert len(records)==84 and len(set(t['kind'] for t in records))==26
a=dict(game=sha(game),engine=sha(image),api=sha(api),records=records,inputs=48,immediate=84)
out=(json.dumps(a,separators=(',',':'))+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists() and Path(__file__).parent.resolve()==w.resolve():p.write_bytes(out)
assert p.read_bytes()==out
print('GAME',a['game'],'immediate',len(records),'record',len(out),sha(out))

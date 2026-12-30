"""Exercise the actual field getter and setgoalnode with controlled remapped records."""
from pathlib import Path
import json,hashlib,struct
e=Path(__file__).parent
docs=Path('docs/optimization/native-game-runtime/evidence')
def checked(n,k):
    folder=docs/('iteration-%04d'%n)
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    m=json.loads((folder/'MANIFEST.json').read_bytes())
    assert m.get('files',m)[k]==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    return data
prior_source=checked(643,'source.py').decode()
checked(402,'audit.py')
observed=json.loads(checked(645,'ENTRY.json'))['pathfinder']['observed_goals']
assert observed['range_after']==[1,0] and observed['sentient_commits']==2
before=prior_source[:prior_source.index('    put(0x200ea5c8,3)')].replace('byte(actor+0x78e,flag)','byte(actor+0x78e,0)')
assert before.endswith('    put(0x202e05de,0x139);put(oldsource,0x197);put(idle,0x198)\n')
code=before+"""
    assert turn1==observed['first'] and turn2==observed['last']
    assert u(image,0xa00dc)==0x38 and u(image,0xa00e0)==5 and u(image,0xa00e4)==0
    put(0x200ea5c8,3)
    put(0x200e99a0,stub)
    put(0x200e9970,stub+16)
    remap=(0,2,1) if flag else (0,1,2)
    bucket=[]
    def hook(m,pc,size,user):
        if pc==stub:
            assert arg(0)==0x20041b97 and arg(1)==row+0x38
            bucket.append(('origin',vec(arg(1))));ret()
        elif pc==stub+16:
            assert arg(0)==0x2007442e and arg(1)==0
            put(arg(2),2);bucket.append(('arg',alias));ret(alias)
        elif pc==0x200739a0:
            assert reg(AX)==sent and reg(CX)==row+0x38
            bucket.append(('position',vec(reg(CX))))
        elif pc==0x20051eb0:
            assert reg(AX)==1 and reg(CX)==actor
            bucket.append(('range',vec(sent+0xc)))
        elif pc==0x20074471:
            assert reg(SI)==row and get(sent+0x20)==0xbf800000
            bucket.append(('reset',vec(sent+0xc)))
        elif pc==0x200107d0:
            assert arg(0)==0x20074483 and arg(1)==get(row+0x44)
            bucket.append(('yaw',arg(1)))
        else:raise AssertionError(pc)
    for pc in (stub,stub+16,0x200739a0,0x20051eb0,0x20074471,0x200107d0):
        m.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
    def run(pc,*args):
        put(stack,stop,*args);m.reg_write(SP,stack)
        m.emu_start(pc,stop,count=30000)
        assert reg(IP)==stop and reg(SP)==stack+4
    for j in range(3):
        half(0x201245d0+j*2,remap[j])
        p=nodeBase+remap[j]*116
        m.mem_write(p,bytes(116))
        half(p+0x28,j)
        f(p+0x38,10000.+j,2000.,450.)
    records=[]
    for alias,pos,kind,has_yaw,yaw,expected,expected_range in goals:
        bucket.clear()
        row=nodeBase+remap[alias]*116
        put(row+0x24,kind)
        half(row+0x2a,0x8000 if has_yaw else 0)
        f(row+0x38,*pos,yaw)
        old=vec(sent+0xc)
        changed=old!=pos
        m.reg_write(AX,alias);m.reg_write(SI,4)
        run(0x2006d730)
        assert bucket==[('origin',pos)] and old==vec(sent+0xc)
        run(0x200743f0,slot)
        assert [x[0]for x in bucket]==['origin','arg','position']+['range']*changed+['reset']+['yaw']*has_yaw
        assert all(p==pos for k,p in bucket if k in ('origin','position','range','reset'))
        assert vec(sent+0xc)==pos and get(sent+0x20)==bits(expected) and b(actor+0x78f)==expected_range
        records.append(dict(alias=alias,physical=remap[alias],row_type=kind,position=pos,changed=changed,
            angle_supplied=has_yaw,angle_input=bits(yaw),angle_output=get(sent+0x20),near=expected_range,order=[x[0]for x in bucket]))
    return records
"""
ctx={'__name__':'verify','observed':observed}
def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
ctx['bits']=bits
exec(compile(code,'<controlled placement>','exec'),ctx)
first=observed['first']
last=observed['last']
# Synthetic heights isolate a changed Z while preserving the map's XY and distance classes.
a=first[:2]+[13.5]
b=last[:2]+[19.25]
cases=[
 (1,first,1,False,90.,-1.,1),(2,last,1,True,90.,90.,0),
 (2,b,0,True,90.,90.,0),(2,b,0,False,90.,-1.,0),
 (2,b,1,True,-90.,270.,0),(2,b,1,True,450.,90.,0),
 (1,a,0,True,360.,0.,1),(1,a,0,True,0.,0.,1),
 (1,a,1,True,-0.,-0.,1),(1,a,1,True,-0.000001,360.,1),
 (1,a,1,False,270.,-1.,1),(2,a,0,True,181.,181.,1)]
control,swapped=[ctx['trial']('physical',goals=cases,slot=178,flag=swap)for swap in (0,1)]
assert all(x['physical']!=y['physical'] and {**x,'physical':y['physical']}==y for x,y in zip(control,swapped))
answer=dict(control=control,remapped=swapped,reference=ctx['h'](ctx['raw']),program=ctx['h'](code.encode()),
    field_returns=len(cases)*2,argument_imports=len(cases)*2,synthetic_heights=True,real_game=False)
buf=(json.dumps(answer,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
p=e/'REFERENCE.json'
if not p.exists() and e.resolve()==Path('build/native-game-runtime/iteration-0646').resolve():p.write_bytes(buf)
assert p.read_bytes().replace(b'\r\n',b'\n')==buf
print('PASS',len(cases)*2,'field reads and assignments',sum(x['changed']for x in swapped)*2,'changed positions')

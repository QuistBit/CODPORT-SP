from pathlib import Path
import hashlib,json,sys
def pinned_file(n,name):
    f=Path('docs/optimization/native-game-runtime/evidence')/('iteration-%04d'%n)/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data
prior=pinned_file(600,'original.py').decode()
prior=prior[:prior.index("a=dict(game=sha(game)")]
assert prior.count('records.append(row)')==1
allocation=[]
prior=prior.replace('records.append(row)','records.append(row);allocation.append(rd(e,712))')
exec(prior)
assert records==json.loads(pinned_file(600,'ORIGINAL.json'))['records']
from collections import Counter
import struct
w=Path('build/native-game-runtime/iteration-0634')

trial_source=pinned_file(627,'contact.py').decode()
setup=trial_source[:trial_source.index("from pathlib import Path\nimport struct,hashlib,sys,json,zipfile,math,re")]
setup+=trial_source[trial_source.index('from unicorn.x86_const import UC_X86_REG_EBX'):trial_source.index('def watchContact(')]
exec(setup)
w=Path('build/native-game-runtime/iteration-0634')
from unicorn.x86_const import UC_X86_REG_ECX as CX, UC_X86_REG_EDX as DX
item=ent(143)
def service_contact(cpu,pc,n,d):
    if pc==service:
        op=arg(1)
        if op==0x44:
            mask=arg(6)
            assert arg(5)==2048 and mask==([0x40000,0x80000,0x100000][side-1] if not pt else 0x800000)
            values=floats(arg(2))+floats(arg(3))
            assert values==[p+sign*h for sign in (-1,1) for p,h in zip(origin,extent)]
            pt.append(['area',mask])
            selection=[i for i in supplied if get(ent(i)+0xc4)&mask]
            for j,i in enumerate(selection):put(arg(4)+j*4,i)
            return ret(len(selection))
        assert op==0x4b and arg(4)==friend,(hex(op),hex(arg(4)))
        pt.append(['capsule',hit])
        return ret(hit)
    if pc==0x469a60:
        assert arg(1)==1
        pt.append(['script',enabled])
    elif pc==0x46a630:
        assert arg(2)==0
        pt.append(['payload',arg(1)]);return ret()
    elif pc==0x468640:
        assert [arg(i)for i in range(2,5)]==[0,name,1]
        pt.append(['touch',arg(1)]);return ret()
    elif pc==0x2004e7d0:
        assert [arg(i) for i in range(1,4)]==[who,friend,1]
        pt.append(['actor',1])
    elif pc==0x2005c760:
        assert reg(CX)==actor and reg(DX)==friend
        pt.append(['state',9])
    elif pc==0x2005f2e0:
        raise AssertionError('unexpected path')
for pc in [service,0x469a60,0x46a630,0x468640,0x2004e7d0,0x2005c760,0x2005f2e0]:
    m.hook_add(UC_HOOK_CODE,service_contact,begin=pc,end=pc)
def example(j,team,ordered,script=1,solid=1,handler=1):
    global origin,side,enabled,supplied,hit
    pt.clear()
    origin=records[j]['result']['pos']
    side=team;enabled=script;supplied=ordered;hit=solid
    m.mem_write(actor,bytes(0x122c))
    m.mem_write(who,bytes(712));m.mem_write(friend,bytes(712));m.mem_write(sentient,bytes(96))
    m.mem_write(item,allocation[j])
    w16(item+6,143)
    put(0x202db224,ent(0));put(0x202db22c,146)
    put(who+0xe0,*binary(origin));put(who+0x108,actor,sentient)
    put(who+0xac,*binary([-15,-15,0]),*binary([15,15,72]))
    put(sentient,who,side);put(actor,who,sentient,4,9);put(actor+0x20,1)
    w16(who+6,144);w16(friend+6,141);put(friend+0xa8,1);w16(friend+12,33);put(friend+0xc4,0x405c0008)
    put(who+0x1b4,handler)
    w16(0x13f9d4c,script)
    cells=[(actor,0x122c),(sentient,96),(who,712),(friend,712),(item,712)]
    initial=[rd(a,size)for a,size in cells]
    m.reg_write(BX,who);m.reg_write(CX,who+0xe0)
    go(0x20011e10)
    m.reg_write(DI,who);m.reg_write(CX,who+0xe0)
    go(0x20011c10)
    assert initial==[rd(a,size)for a,size in cells]
    return list(pt)

from unicorn import UC_HOOK_MEM_READ
watched=Counter()
def trace_item(cpu,mode,address,size,value,u):
    watched[(address-item,size)]+=1
m.hook_add(UC_HOOK_MEM_READ,trace_item,begin=item,end=item+711)

counters=Counter()
sequences=[]
for j,s in enumerate(allocation):
    assert struct.unpack_from('<I',s,0)[0]==2
    assert struct.unpack_from('<I',s,0x1b4)[0]==7
    assert struct.unpack_from('<I',s,0xc4)[0]==0x407c0108
    for side,enabled,hit in product((1,2,3),(0,1),(0,1)):
        mask=0x40000<<(side-1)
        assert mask&0x407c0108 and not (0x407c0108&0x800000)
        assert not (0x40000100&(mask|0x800000))
        controls={}
        for order in [[],[141],[143],[141,143],[143,141]]:
            watched.clear()
            got=example(j,side,order,enabled,hit)
            assert watched==(Counter({(436,4):1,(0,1):1}) if 143 in order else Counter())
            expected=[['area',mask]]
            if 141 in order:
                expected.append(['capsule',hit])
                if hit:
                    expected.append(['script',enabled])
                    if enabled:expected.extend([['payload',144],['touch',141],['payload',141],['touch',144]])
                    expected.extend([['actor',1],['state',9]])
            expected.append(['area',0x800000])
            assert got==expected
            if 143 not in order:controls[141 in order]=got
            else:
                assert controls[141 in order]==got
                counters['item_read']+=1
                counters['paired' if 141 in order else 'item_alone']+=1
            counters['cases']+=1
            for key,number in got:counters[key]+=1
            sequences.append([j,side,enabled,hit,order,got])
assert counters==dict(cases=5040,item_read=3024,paired=2016,item_alone=1008,area=10080,capsule=3024,
    script=1512,payload=1512,touch=1512,actor=1512,state=1512)
out=dict(game=hashlib.sha256(game).hexdigest(),engine=hashlib.sha256(image).hexdigest(),
         immediate=84,raw_type=2,touch_handler=7,native=0x407c0108,teams=[0x40000,0x80000,0x100000],
         other_mask=0x800000,contact=dict(counters),initial_inputs=hashlib.sha256(pinned_file(600,'ORIGINAL.json')).hexdigest(),
         observed=hashlib.sha256(json.dumps(sequences,separators=(',',':')).encode()).hexdigest(),
         scope='Original immediate constructors and actor area selection. Provided spatial lists and shape responses. No direct player contact, pickup, VM continuation or linked game frame claim.')
data=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
p=w/'CONTACT.json'
if not p.exists() and Path(__file__).parent.resolve()==w.resolve():p.write_bytes(data)
assert p.read_bytes()==data and (Path(__file__).parent/'CONTACT.json').read_bytes()==data
print(out['observed'],out['contact'])

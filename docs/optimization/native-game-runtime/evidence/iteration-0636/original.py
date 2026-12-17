from pathlib import Path
import hashlib,json,sys
def pinned_file(n,name):
    f=Path('docs/optimization/native-game-runtime/evidence')/('iteration-%04d'%n)/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data
exec(pinned_file(521,'original.py').decode().split('def trace(')[0])
import struct
def nameAt(address):
    return rd(address,64).split(b'\0')[0].decode('ascii')
tab=0x20089760+41*20
dispatch=0x44b310+0x50*4
names=[nameAt(get(0x5646c0+i*16)) for i in range(1,23)]
outside=nameAt(0x556208)
assert nameAt(get(tab))=='groundtype'
assert vec(tab+4,4)==[0x294,4,0x2005b830,0x2005b960]
assert get(dispatch)==0x44aa03 and get(0x200e9994)==0x46a700
assert get(0x200a4834)==service
strings=get(0x8d8bf8)
record=heap+0x80000
box=heap+0x9400
def trace(cpu,pc,n,data):
    if pc==service:
        assert arg(1)==0x50 and arg(2)==index
        sp=m.reg_read(SP)
        # Present the original array of GAME arguments to the real ENGINE dispatcher.
        put(sp-8,box,sp+4)
        m.reg_write(SP,sp-8)
        m.reg_write(PC,0x44a2f0)
        visits.append('request')
    elif pc==box:
        m.reg_write(SP,m.reg_read(SP)+4)
        visits.append('result')
        ret(m.reg_read(AX))
    elif pc==0x4317f0:
        assert m.reg_read(AX)==index
        visits.append('lookup')
    else:
        assert pc==0x46a700
        visits.append('string')
        assert nameAt(arg(1))==expected
for pc in (service,box,0x4317f0,0x46a700):
    m.hook_add(UC_HOOK_CODE,trace,begin=pc,end=pc)
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
def access(cpu,kind,p,n,value,data):
    reads.append((p-record,n))
def change(cpu,kind,p,n,value,data):
    raise AssertionError((p-record,n))
m.hook_add(UC_HOOK_MEM_READ,access,begin=record,end=record+0x12ff)
m.hook_add(UC_HOOK_MEM_WRITE,change,begin=record,end=record+0x12ff)
def case(v):
    global index,visits,reads,expected
    index=v&0xffffffff
    expected=(names[index-1] if index<23 else outside) if index else None
    visits=[];reads=[]
    fp()
    put(0xa6cf90,var);put(0xa6cef8,0);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    put(var,0,0,0xdead,0xbeef)
    put(record+0x290,0x80a50000,index,0x6a555555)
    go(get(tab+16),record)
    assert reads==[(0x294,4)],reads
    assert visits==(['request','lookup','result','string']if index else []),visits
    top=get(0xa6cf90)
    if not index:
        assert top==var and vec(var+8,2)==[0xdead,0xbeef]
        return None
    assert top==var+8 and get(top+4)==1,(hex(top),get(top+4))
    key=get(top)
    value=nameAt(strings+key*8+4)
    assert key and value==expected
    return value
from collections import Counter
import zipfile,re
w=Path('build/native-game-runtime/iteration-0636')
ev_path=Path(__file__).parent
live=json.loads(pinned_file(635,'ENTRY.json'))
stop=live['failed']
assert stop['field']=='groundType' and stop['event']=='step' and stop['script_line']==319
assert stop['tick']==21250 and stop['slot']==178 and stop['line']<stop['terminal']
with zipfile.ZipFile(Path(sys.argv[3])/'pak5.pk3') as z:
    path,=[n for n in z.namelist()if n.lower().replace('\\','/')=='animscripts/shared.gsc']
    shared=z.read(path)
assert sig(shared)==live['pathfinder']['shared_script']
script=shared.splitlines()
for n,k in [(318,b'case "step"'),(319,b'isdefined(self.groundType)'),(320,b'self.groundType'),(321,b'self.hack_groundtype'),(324,b'step_run_dirt'),(327,b'self.groundType')]:
    assert k in script[n-1]
p=w.parent/'iteration-0634/candidate-src/src/game/bg_cod1_surface14.h'
surface=p.read_bytes()
source=json.loads((w.parent/'iteration-0634/game-inputs.json').read_bytes())
assert sig(surface)==source['src/game/bg_cod1_surface14.h']
terms=surface.decode('utf-8-sig').split('c1Surface14Names[23]={',1)[1].split('};',1)[0]
assert re.findall(r'"([a-z]+)"',terms)==[outside]+names
assert len(set(names))==len(names)==22 and outside=='default'
def sequence():
    values=list(range(256))+[0x00100000,0x01600000,0x40000000,0x7fffffff,0x80000000,0xfffffffe,0xffffffff,0]
    x=0x94a754c1
    for i in range(1024):
        x=(1664525*x+1013904223)&0xffffffff
        values.append(x)
    return values+list(reversed(values[:32]))
values=sequence()
traces=[]
counts=Counter()
has=Counter()
for word in values:
    value=case(word)
    counts.update(visits)
    has['string' if value else 'undefined']+=1
    if value==outside:has['default']+=1
    traces.append('%08x %s\n'%(word,value or '-'))
assert len(values)==1320 and has=={'undefined':3,'string':1317,'default':1273},has
assert counts=={k:1317 for k in ('request','lookup','result','string')}
result=dict(game=sha(game),engine=sha(image),api=sha(api),operation=80,registration=dict(actor_field=41,offset=0x294,kind=4),
    calls=counts,returns=has,read_size=4,word_count=len(values),material_table=sig(surface),script=sig(shared),
    sequence=sig(''.join(traces).encode()),live=stop,
    scope='Original game field getter through the native engine argument dispatcher, surface name lookup and string VM publication. Supplied actor word, not a measured movement result.')
content=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
p=w/'GROUND.json'
if not p.exists() and w.resolve()==ev_path.resolve():p.write_bytes(content)
assert content==p.read_bytes()==(ev_path/'GROUND.json').read_bytes()
print(len(values),dict(has),result['sequence'])

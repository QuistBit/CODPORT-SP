from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
go(0x20078b38)
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff)
from unicorn import UC_HOOK_CODE
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0597')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from unicorn import UC_HOOK_MEM_WRITE
for number,name,offset in [(6,'target',0x180),(7,'targetname',0x182)]:
    at=0x2008a200+number*16
    assert textat(get(at))==name and [get(at+i) for i in [4,8,12]]==[offset,4,0]
assert [get(a) for a in (0x200419a0+4*4,0x200e9950,0x200e9a90,0x200e999c)]==[0x20041887,0x469eb0,0x45d5b0,0x46a7a0]
labels=('','null','NULL','spawn_A','spawn_B','SpAwN_A','target','targetname')
ids={s:intern(s)for s in labels}
assert len(set(ids.values()))==len(labels)
def rc(num):return u16(strings+8*num)
def invoke(pc,slot,field):
    fp();m.reg_write(SP,stack);put(stack,end)
    m.reg_write(AX,field);m.reg_write(CX,slot)
    m.emu_start(pc,end,count=100000)
    if reg(PC)==0x462ec0:return False
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),hex(reg(SP)))
    return True
slot=143
p=ent(slot)
m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x118,1)
param=heap+0x304000
put(0xa6cef8,1);put(0xa6cf90,param)
def capture(cpu,pc,n,d):
    assert pc==0x46a7a0
    results.append(arg(1)&65535);return ret()
m.hook_add(UC_HOOK_CODE,capture,begin=0x46a7a0,end=0x46a7a0)

# Queries use controlled VM arguments and outputs like the earlier scan.
addresses=(0x200e9950,0x200e994c,0x200e9a24,0x200e99f4,0x200e99b0,0x200e998c,0x200e99a8,0x200e9974,0x200e99ec)
assert [get(a) for a in addresses]==[0x469eb0,0x469f50,0x45fcb0,0x46aa40,0x46a820,0x46a630,0x46a870,0x46a550,0x46a960]
methods={}
for a,key,pc in [(0x200a4a48,'getent',0x20041f60),(0x200a4a54,'getentarray',0x20042040)]:
    assert textat(get(a))==key and get(a+4)==pc
    methods[key]=pc
rows={i:(textat(get(0x2008a200+i*16)),get(0x2008a204+i*16)) for i in range(38) if get(0x2008a208+i*16)==4}
assert len(rows)==12 and rows[35]==('script_noteworthy',0x282) and rows[34]==('export',0x280)
w16(0x202dfcd0,0x5555)
def observe(cpu,pc,n,d):
    if not querying:return
    if pc==0x46a550:return ret(2)
    if pc==0x469eb0:assert not arg(1);return ret(needle)
    if pc==0x469f50:assert arg(1)==1;return ret(get(0x2008a200+index*16))
    if pc==0x45fcb0:
        assert arg(1)==0x5555 and arg(2)==get(0x2008a200+index*16)
        return ret(index)
    if pc==0x46a820:events.append('array');return ret()
    if pc==0x46a630:
        assert not arg(2)
        events.append(arg(1));return ret()
    if pc==0x46a870:events.append('add');return ret()
    if pc==0x46a960 or pc==0x46aa40:
        if pc==0x46aa40:assert arg(1)==1
        events.append('duplicate' if pc==0x46a960 else 'field')
        m.reg_write(PC,end);m.emu_stop();return
    raise AssertionError(hex(pc))
for addr in addresses:
    pc=get(addr);m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)

querying=False
def trap_error(cpu,pc,n,d):
    assert pc==0x462ec0 and not querying
    failures.append((get(0xa6cfd8),textat(get(0xa6cf94))));m.emu_stop()
m.hook_add(UC_HOOK_CODE,trap_error,begin=0x462ec0,end=0x462ec0)
def writes(cpu,access,addr,size,value,d):
    changes.append((addr-p,size,value))
m.mem_write(ent(0),bytes(712*(slot+1)))
w16(p+6,slot);put(p+0x118,1)
put(0x202db22c,slot+1)
m.hook_add(UC_HOOK_MEM_WRITE,writes,begin=p,end=p+711)
def resolve(which,num,yes):
    global querying,events,index,needle,lookups
    index=which;needle=num
    querying=True
    for how in ('getent','getentarray'):
        events=[]
        go(methods[how])
        want=([slot] if yes else []) if how=='getent' else (['array',slot,'add'] if yes else ['array'])
        assert events==want,(which,num,yes,how,events)
        lookups+=1
    querying=False
def read_value(which,token):
    global results
    results=[]
    assert invoke(0x20041a50,slot,which)
    assert results==([token] if token else []),(which,results,token)
changes=[];failures=[];trials=[];lookups=0
read_value(6,0);read_value(7,0)
for which in (7,6,7,6):
    offset=rows[which][1]
    other=13-which
    for s in ('spawn_A','null','null','','NULL','SpAwN_A','spawn_B'):
        saved=rd(p,712)
        old=u16(p+offset)
        peer=u16(p+rows[other][1])
        new=ids[s]
        prev={k:rc(k) for k in (old,new) if k}
        put(param,new,1)
        changes.clear()
        assert invoke(0x20041750,slot,which)
        assert changes==[(offset,2,new)],changes
        assert rd(p,712)==saved[:offset]+struct.pack('<H',new)+saved[offset+2:]
        assert all(rc(k)==prev[k]+int(k==new)-int(k==old) for k in prev)
        assert get(param+4)==1 and u16(param)==new
        read_value(which,new);read_value(other,peer)
        for token in sorted({old,new,ids['null'],ids[''],ids['NULL'],ids['spawn_A']}):resolve(which,token,token==new)
        resolve(other,new,peer==new)
        trials.append((which,old,s,new,peer))
assert len(trials)==28 and not failures
# Real ENGINE conversion functions run with a copied argument cell. A failure
# stops at the VM error handler. Do not infer exception unwinding or VM cleanup.
vaddr=heap+0x307000
conversions=[]
for which in (6,7):
    offset=rows[which][1]
    for v,t,s in [(3,5,'3'),(0xffffffdb,5,'-37'),(bits(1.25),4,'1.25'),(vaddr,3,'(1.25, -2.00, 3.00)')]:
        if t==3:
            w16(vaddr-2,1);w16(vaddr-4,2);put(vaddr,*binary([1.25,-2,3]))
        put(param,v,t)
        changes.clear()
        assert invoke(0x20041750,slot,which)
        token=u16(p+offset)
        assert token and textat(strings+8*token+4)==s and get(param+4)==1
        assert changes==[(offset,2,token)]
        read_value(which,token)
        resolve(which,token,True)
        conversions.append((which,t,s))
    for value,kind in [(0,0),(intern('localized'),2)]:
        put(param,value,kind);put(0xa6cf94,0);put(0xa6cfd8,0)
        saved=rd(p,712);changes.clear()
        assert not invoke(0x20041750,slot,which)
        assert failures[-1][0]==1 and not changes and saved==rd(p,712)
        read_value(which,u16(p+offset))
assert len(failures)==4 and len(conversions)==8
out=dict(game=sha(game),engine=sha(image),api=sha(api),descriptor={k:rows[k] for k in [6,7]},
    string_writes=len(trials),initial_absences=2,examples=trials[:7],lookups=lookups,conversions=conversions,
    refusal_before_script_error=failures,sequence=sha(json.dumps(trials,separators=(',',':')).encode()),
    scope='Controlled entity allocation, VM argument cell and query boundary. GAME field dispatch, ENGINE cast/intern/string replacement, GAME reads and lookups executed. No 20 Hz frame or gameplay timing claim.')
data=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
path=w/'ORIGINAL.json'
if not path.exists():
    with path.open('xb') as f:f.write(data)
assert path.read_bytes()==data
print(len(trials),lookups,conversions[:4],failures[:2])

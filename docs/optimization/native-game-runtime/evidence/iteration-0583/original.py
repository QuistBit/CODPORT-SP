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
w=Path('build/native-game-runtime/iteration-0583')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Exercise original GAME dispatch and both scans. VM imports supply field
# ordinals, argument tokens, array storage, object results and errors.
def sha256(data):return hashlib.sha256(data).hexdigest()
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
import itertools
from random import Random
rng=Random(8823)
trials=[];counts=Counter()
patterns=[[],[(1,'A')],[(1,'B')],[(1,'A'),(0,'A'),(1,'A')],[(0,'A'),(1,'a'),(1,'A')],[(1,'')]]
for _ in range(36):
    patterns.append([(rng.randrange(2),rng.choice(['','A','a','B']))for _ in range(rng.randrange(1,20))])
tokens={'':0,'A':1,'a':0x8002,'B':65535}
assert not any(k in rows for k in (1,2))
for index in [0,6,7,34,35,1,2]:
    for sample,pairs in enumerate(patterns if index in rows else patterns[:1]):
        put(0x202db22c,64+len(pairs))
        m.mem_write(ent(0),bytes((65+len(pairs))*712))
        for i,(live,label) in enumerate(pairs+[(1,'A')],64):
            p=ent(i);w16(p+6,i)
            m.mem_write(p+0x118,bytes([live]))
            if index in rows:w16(p+rows[index][1],tokens[label])
        for method,query in itertools.product(methods,tokens):
            needle=tokens[query]
            hits=[i for i,(live,label) in enumerate(pairs,64) if live and label and query==label]
            if index not in rows:expected=['field'];code=3
            elif method=='getentarray':expected=['array']+sum(([i,'add'] for i in hits),[]);code=0
            elif len(hits)>1:expected=['duplicate'];code=2
            else:expected=hits;code=1
            events=[];fp();go(methods[method])
            assert events==expected,(index,sample,method,query,events,expected)
            counts[('array','one_or_none','ambiguous','non_string')[code]]+=1
            trials.append([index,sample,method,query,events])
report=dict(game=sha256(game),engine=sha256(image),rows=rows,methods=methods,calls=len(trials),counts=counts,
    sequence=sha256(json.dumps(trials,separators=(',',':')).encode()),
    scope='Controlled identifier table, VM parameter and output services. Native GAME validators, slot scans and duplicate error. No inference of original token normalisation from the controlled IDs.')
blob=(json.dumps(report,indent=2)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(blob)
assert p.read_bytes()==blob
print(report['calls'],counts,report['sequence'])

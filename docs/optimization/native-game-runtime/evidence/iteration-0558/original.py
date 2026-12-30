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
w=Path('build/native-game-runtime/iteration-0558')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
assert [get(0x2008a200+i)for i in(4,8,12)]==[0x12e,4,0x20040e80]
assert [get(0x2008a2e0+i)for i in(4,8,12)]==[0x1f8,0,0]
assert textat(get(0x2008a200))=='classname'and textat(get(0x2008a2e0))=='count'
assert [get(i)for i in (0x200e999c,0x200e997c,0x200e993c)]==[0x46a7a0,0x46a580,0x469b20]
def observe(cpu,pc,n,d):
    if pc==0x469b20:
        assert arg(1)==0;events.append('convert');return
    if pc==0x20040e80:
        assert arg(1)==ent(slot)and arg(2)==0
        events.append('readonly');cpu.emu_stop();return
    events.append(('integer',signed(arg(1))) if pc==0x46a580 else ('string',arg(1)&65535))
    sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for pc in [0x46a7a0,0x46a580,0x469b20,0x20040e80]:
    m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
events=[]
def invoke(field,write=False):
    fp();events.clear()
    m.reg_write(SP,stack);put(stack,end);m.reg_write(AX,field);m.reg_write(CX,slot)
    m.emu_start(0x20041750 if write else 0x20041a50,end,count=20000)
    assert reg(PC)==0x20040e80 if events==['readonly']else reg(PC)==end and reg(SP)==stack+4
    return events.copy()

def identity_cases(keys):
    token={s:intern(s)for s in keys}
    global slot
    rows=[]
    for slot,label in product((0,144,318,941),[None,*sorted(keys)]):
        p=ent(slot)
        m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x118,1)
        w16(p+0x12e,token.get(label,0));m.mem_write(p+0x12d,b'\xf1');put(p+0x130,89)
        original=rd(p,712)
        assert invoke(0)==([('string',token[label])]if label else [])
        assert invoke(0,True)==['readonly'] and rd(p,712)==original
        rows.append((slot,label))
    return rows
def counter_cases():
    global slot
    rows=[]
    i32=[-2147483648,-65536,-1,0,1,2,65536,2147483647]
    floats=[-2147483648.,-13.875,-1.25,-.75,-.0,0.,.75,1.25,99.875,2147483520.]
    for slot,prev,(tag,v)in product((144,318,941),i32,[(5,k)for k in i32]+[(4,k)for k in floats]):
        init(count=0,argc=1,kind=tag,raw=bits(v)if tag==4 else v)
        p=ent(slot);w16(p+6,slot);put(p+0x118,1);w16(p+0x12e,sourceType)
        put(p+0x1f4,347,prev&0xffffffff,172)
        original=rd(p,712)
        assert invoke(14)==[('integer',prev)] and rd(p,712)==original
        assert invoke(14,True)==['convert']
        assert rd(p,0x1f8)==original[:0x1f8] and rd(p+0x1fc,712-0x1fc)==original[0x1fc:]
        assert invoke(14)==[('integer',int(v))]
        rows.append([slot,prev,tag,v,int(v)])
    return rows

import runpy,zipfile,collections
source=d/'iteration-0036/campaign_census.py'
def digest(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))
parse=runpy.run_path(str(source))['entities']
sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
def entities(j):
    rec=sp[j];l=rec['entity_lump']
    with zipfile.ZipFile(Path(sys.argv[3])/rec['archive']) as z:blob=z.read(rec['member'])
    assert digest(blob)==rec['sha256']
    raw=blob[l['offset']:l['offset']+l['bytes']]
    assert digest(raw)==l['sha256']
    for pairs in parse(raw):
        fields={}
        for k,v in pairs:fields.setdefault(k.lower(),v)
        yield fields
import re
pairs=[]
kinds=Counter()
for j in range(len(sp)):
 rows=list(entities(j))
 for i,r in enumerate(rows):
    if not r.get('classname','').startswith("actor_") or not int(r.get('spawnflags')or '0')&1 or not r.get("targetname"):continue
    for t in (t for t in rows if t.get('target')==r['targetname']):
        kinds[t['classname']]+=1
        pairs.append((j,i,t['classname'],r.get('count')))

assert len(sp)==33 and len(pairs)==1284 and kinds['trigger_multiple']==733 and kinds['trigger_once']==441
pfclasses=Counter(a for j,k,a,b in pairs if j==12)
assert pfclasses=={'info_vehicle_node':27,'trigger_multiple':10,'script_vehicle':5,'node_scripted':2}
assert all(b==None for j,k,a,b in pairs if j==12)
names=sorted({t['classname']for j in range(len(sp))for t in entities(j) if t.get('classname')}|{'player','actor_spawner'})
assert max(len(s)for s in names)<60
identities=identity_cases(names)
counts=counter_cases()
assert len(counts)==432
dialogue=[e for e in entities(12) if e.get('targetname')=='friendly_chat']
assert {e['model']for e in dialogue}=={'*17','*44'} and len(dialogue)==2
assert all(e['script_animname'] and len(e)==6 and e['spawnflags']=='10' and e['classname']=='trigger_multiple' for e in dialogue)
def pack(seq):return digest(json.dumps(seq,separators=(',',':')).encode())
blob=struct.pack('<I',len(names))+b''.join(struct.pack('<64s',k.encode('ascii'))for k in names)
for e in dialogue:
    for k,v in sorted(e.items()):
        assert len(k)<64 and len(v)<128
        blob+=struct.pack('<64s128s',k.encode('ascii'),v.encode('ascii'))
for slot,prev,tag,v,last in counts:
    blob+=struct.pack('<IiIIi',slot,prev,tag,bits(v)if tag==4 else v&0xffffffff,last)
with zipfile.ZipFile(Path(sys.argv[3])/'pak4.pk3') as z:decl=z.read('radiant/keys.txt')
assert digest(decl)=='0db2002e8813eb5bbc8dc984b965bcad3378997ce4bf7645f326d6c1599c414d'
report=dict(game=digest(game),engine=digest(image),names=len(names),max_name=max(len(s)for s in names),maps=len(sp),
    reads=len(identities),readonly=len(identities),count_transactions=len(counts),count_transcript=pack(counts),
    classes=pack(identities),pairs=len(pairs),pairs_trigger_multiple=kinds['trigger_multiple'],pairs_trigger_once=kinds['trigger_once'],
    pathfinder_pairs=pfclasses,private_data=digest(blob),declarations=digest(decl),dialogue=len(dialogue),
    scope='GAME field 0 and 14 getters, setter selection, actual count conversion via 469B20 and live +1f8 write. Capture Add* arguments. Classname write stops at readonly entry. Raw BSP pairing excludes any claim of live array cardinality.')
def keep(name,data):
    p=w/name
    if not p.exists():p.write_bytes(data)
    assert p.read_bytes()==data
keep("private.bin",blob);keep("keys.bin",decl)
keep("ORIGINAL.json",(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(len(names),len(identities),digest((w/'ORIGINAL.json').read_bytes()))

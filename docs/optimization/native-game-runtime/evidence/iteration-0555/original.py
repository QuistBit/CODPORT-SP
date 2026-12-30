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
w=Path('build/native-game-runtime/iteration-0555')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

import zipfile
def digest(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(Path(sys.argv[3])/'pak4.pk3') as z:decl=z.read('radiant/keys.txt')
assert digest(decl)=='0db2002e8813eb5bbc8dc984b965bcad3378997ce4bf7645f326d6c1599c414d'
keytypes={}
for line in decl.decode('latin1').splitlines():
 t=line.split('//',1)[0].split()
 if not t:continue
 assert len(t)==2 and t[1].lower()not in keytypes,t
 keytypes[t[1].lower()]={'string':1,'float':4,'int':5}[t[0]]

from unicorn.x86_const import UC_X86_REG_ESI as SI
native=[textat(get(0x2008a200+i*16)) for i in range(38)]
assert get(0x2008a200+38*16)==0
assert [get(p) for p in (0x200e9a1c,0x200e9a20,0x200e997c,0x200e9980,0x200e9994,0x200e99fc)]==[0x462a40,0x462700,0x46a580,0x46a5a0,0x46a700,0x46ac60]
idx={k:intern(k) for k in keytypes}
tab=heap+0x800000
keybuf=tab+0x10000
valbuf=keybuf+0x2000
packed=b''.join(k.encode()+b'\0'+struct.pack('<HB',idx[k],v)for k,v in keytypes.items())+b'\0'
m.mem_write(tab,packed)
put(0x968e58,tab)
def watch(cpu,pc,n,d):
    if pc==0x20040fc7:
        events.append(('native',(reg(SI)-0x2008a200)//16))
        m.reg_write(PC,end);m.emu_stop()
    elif pc==0x462700:events.append('lookup')
    elif pc in (0x46a580,0x46a5a0,0x46a700,0x46ac60):
        if pc==0x46ac60: events.append(('publish',arg(1),arg(2),arg(3)&65535))
        elif pc==0x46a700: events.append((1,rd(arg(1),1024).split(b'\0')[0].decode('latin1')))
        else:events.append((4 if pc==0x46a5a0 else 5,arg(1)))
        sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for a in (0x20040fc7,0x462700,0x46a580,0x46a5a0,0x46a700,0x46ac60):m.hook_add(UC_HOOK_CODE,watch,begin=a,end=a)
events=[]
def check_field(key,value,slot=217):
    fp();events.clear()
    m.mem_write(keybuf,key.encode('latin1')+b'\0')
    m.mem_write(valbuf,value.encode('latin1')+b'\0')
    put(stack,end,keybuf);m.reg_write(SP,stack)
    w16(ent(slot)+6,slot)
    m.reg_write(BX,ent(slot));m.reg_write(AX,valbuf)
    try:m.emu_start(0x20040f70,end,count=200000)
    except Exception:print(hex(reg(PC)),events);raise
    assert reg(PC)==end
    return events.copy()

def crt_tls(cpu,pc,n,tls):
    sp=reg(SP);m.reg_write(AX,tls);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for a,loc,tls in ((0x51f7a9,0x563404,tab+0x20000),(0x20076ccd,0x2009f0bc,tab+0x21000)):
    assert get(loc) and get(get(loc)+20)==0
    put(tls+0x64,get(loc))
    m.hook_add(UC_HOOK_CODE,crt_tls,user_data=tls,begin=a,end=a)
import runpy,collections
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
        yield pairs

stats=Counter();kv=set();allpairs=set();ignored=Counter();dup=Counter();sizes=[]
for j in range(len(sp)):
 num=0
 for pairs in entities(j):
    seen=set()
    for k,v in pairs:
        name=k.lower()
        if name in native:continue
        if name not in keytypes:
            ignored[name]+=1;continue
        if name in seen:dup[name]+=1
        seen.add(name)
        kv.add((k,v));allpairs.add((keytypes[name],v));stats[keytypes[name]]+=1
        num+=1
 sizes.append(num)

assert len(sp)==33 and len(kv)==873 and len(keytypes)==113 and len(set(native)&keytypes.keys())==9
assert sum(sizes)==7538 and sizes[12]==390 and stats=={1:2491,4:1003,5:4044}
assert len(ignored)==64 and dup=={'ambient':1}
rows=[];cases=Counter()
def verify(k,v,group):
    slot=1+len(rows)%900
    ev=check_field(k,v,slot)
    name=k.lower()
    if name in native:
        assert ev==[('native',native.index(name))],(name,ev)
        cases['native']+=1
        t=0;raw=0
    elif name not in keytypes:
        assert ev==['lookup'],(name,ev)
        cases['unknown']+=1
        t=0;raw=0
    else:
        t=keytypes[name]
        assert len(ev)==3 and ev[0]=='lookup' and ev[1][0]==t and ev[2]==('publish',slot,0,idx[name]),(name,ev)
        raw=ev[1][1]
        if t==1:assert raw==v;raw=0
        cases['type'+str(t)]+=1
    assert len(k)<64 and len(v)<128
    rows.append(struct.pack('<64s128sII',k.encode('ascii'),v.encode('ascii'),t,raw))
    cases[group]+=1
for key,val in sorted(kv):verify(key,val,'authored')
for key in sorted(set(native)|set(keytypes)|set(ignored)):
 for variant in (key,key.upper(),''.join(c.upper() if i%2 else c for i,c in enumerate(key))):
    verify(variant,' -12.75x','namespace')
for key in ('script_health','script_wait','script_animname'):
 for val in ('','0','+002',' -42.125','unavailable','1.75e+2','-0.00','-2147483648','2147483647','1.25a'):
    verify(key,val,'crt')
raw=b''.join(rows)
report={'declarations':len(idx),'locked_declarations_sha256':digest(decl),'maps':len(sp),'members':sum(sizes),'authored_by_tag':dict(stats),
    'largest_map':max(sizes),'pathfinder_raw':sizes[12],'names_in_both_tables':len(set(native)&keytypes.keys()),'native':len(native),
    'duplicate_authored':sum(dup.values()),'unique_authored':len(kv),'cases':dict(cases),'rows':len(rows),'private_rows_sha256':digest(raw),
    'crt_locale':'mapped static C, TLS roots supplied','scope':'GAME 20040f70, native dispatch boundary or real ENGINE 462700 with packed installed declarations, GAME conversion until Add* and field setter arguments. Setter and lookup storage loading excluded.'}
def local(name,blob):
 p=w/name
 if p.exists():assert p.read_bytes()==blob
 else:p.write_bytes(blob)
local('private.bin',raw);local('keys.bin',decl)
local('ORIGINAL.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(json.dumps(report))

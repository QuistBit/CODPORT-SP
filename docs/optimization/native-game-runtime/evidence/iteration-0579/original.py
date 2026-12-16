from pathlib import Path
import math,sys,struct,hashlib,zipfile,json,re
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0579')
ev=Path('docs/optimization/native-game-runtime/evidence')
main=Path(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for p in sorted(main.glob('pak*.pk3')):
    z=zipfile.ZipFile(p)
    for f in z.infolist():
        k=f.filename.lower().replace('\\','/')
        if not f.is_dir() and k.startswith(('xmodel/','xmodelalias/','xmodelparts/','xanim/')):idx[k]=(z,f)
def asset(path):
    z,e=idx[path.lower()]
    return z.read(e)
aliases=['body_airborne','head_allied_airborne','helmet_us_airborne']
scripts=[asset('xmodelalias/'+k+'.gsc') for k in aliases]
assert [sha(s)for s in scripts]==['23260443c2347ce1bf21c6d611c28bb721973bd1fdb257859d96ea8be3d1f5a4',
 'd48329a6f00dccb2ae9695d58282f8c87727036cf9e2769f0404c12a7d10af69','bf99b137719a2eeac132b152cb696bf616a164bd9ef4052bbae1171defa0870f']
groups=[[x.decode('ascii') for x in re.findall(rb'"(xmodel/[^"]+)"',s)] for s in scripts]
assert list(map(len,groups))==[4,25,3]
models=[p for group in groups for p in group]
def geometry(path):
    model=asset(path)
    assert struct.unpack_from('<H',model)[0]==14
    key='xmodelparts/'+model[30:model.index(0,30)].decode('ascii')
    raw=asset(key)
    version,n,r=struct.unpack_from('<HHH',raw)
    assert version==14
    pos=6+19*n
    names=[]
    for i in range(n+r):
        e=raw.index(0,pos)
        names.append(raw[pos:e].lower());pos=e+25
    assert len(raw)==pos+len(names)
    qs=[];ts=[];parents=[]
    for i in range(n):
        p=6+i*19
        assert raw[p]<r+i
        parents.append(r+i-raw[p]);ts.append(raw[p+1:p+13])
        q=struct.unpack_from('<3h',raw,p+13)
        w0=int(math.sqrt(max(0,32767**2-sum(x*x for x in q)))+0.5)
        qs.append(struct.pack('<4h',*q,w0))
    return dict(count=n+r,roots=r,labels=names,quat=b''.join(qs),pos=b''.join(ts),
                classes=raw[pos:],parents=bytes(parents),hashes=[sha(model),sha(raw)],key=key)
geo=[geometry(k) for k in models]

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
def verified(n,name):
    f=ev/f'iteration-{n:04d}'/name
    pack=json.loads((f.parent/'MANIFEST.json').read_bytes())
    m=pack.get('files',pack)[name]
    assert sha(f.read_bytes().replace(b'\r\n',b'\n'))==m['sha256']
    return f
verified(430,'original.py');verified(356,'verify_retail_dobj_pose_owner.py')
sys.path.insert(0,str(verified(431,'animated.py').parent))
from animated import setup,sources
_,stub,_=sources(main)
zone=0x73000000
labels=sorted(set(x for p in geo for x in p['labels']))
def sid(s):return 201+labels.index(s)
def wr(where,fmt,*args):u.mem_write(where,struct.pack('<'+fmt,*args))
def part(slot,g):
    base=zone+0x2000*slot
    a.put(obj+0x18+4*slot,base)
    a.put(base+4,base+0x100);a.put(base+0x100,base+0x200)
    a.put(base+0x204,base+0x300);a.put(base+0x300,base+0x380)
    a.put(base+0x380,base+0x500)
    wr(base+0x500,str(g['count']+1)+'H',g['count'],*[sid(n) for n in g['labels']])
    if g['parents']:u.mem_write(base+0x384,g['parents'])
    wr(base+0x304,'H',g['roots'])
    for k,j,data in [(8,0x1000,b''),(12,0x700,g['quat']),(16,0xa00,g['pos']),(20,0xe00,g['classes'])]:
        a.put(base+0x300+k,base+j)
        if data:u.mem_write(base+j,data)
def intercept(cpu,ip,n,_):
    sp=cpu.reg_read(UC_X86_REG_ESP)
    assert a.get(sp+8)==0
    code=a.get(sp+16);length=a.get(sp+12)
    assert code in (11,12) and 16<=length<=272
    block=bytes(cpu.mem_read(a.get(sp+4),length))
    captured.append((code,block))
    if code==12:
        cpu.mem_write(dup+8,block);a.stop_after_call(result=2)
    else:a.stop_after_call(result=4)
def install(items):
    global captured,a,ns,u,obj,dup
    a,ns,_,_=setup(main.parent,stub)
    u=a.cpu;obj=ns['DOBJ'];dup=ns['DUPLICATES']
    u.mem_map(zone,0x50000)
    u.hook_add(UC_HOOK_CODE,intercept,begin=0x45cfa0,end=0x45cfa0)
    a.put(0x13f9d34,1)
    captured=[]
    physical=[]
    for slot,k in enumerate(items):
        part(slot,geo[k]);physical+=geo[k]['labels']
    wr(obj+0x14,'HBB',0,len(items),len(physical))
    u.mem_write(obj+0x48,b'\xff'*8)
    a.invoke(0x4761f0,(obj,))
    assert len(captured)==1 and captured[0][0]==12
    return physical

def mapping(channels):
    root=zone+0x10000
    a.put(root+4,root+0x100)
    a.put(root+0x104,root+0x200)
    a.put(root+0x20c,root+0x300)
    wr(root+0x300,str(len(channels)+1)+'H',len(channels),*[sid(x) if x in labels else 400 for x in channels])
    a.invoke(0x478fc0,(obj+0x18,3),eax=root)
    code,b=captured[-1]
    assert code==11 and len(b)==16+len(channels)
    return list(b[16:]),int.from_bytes(b[:16],'little')
def observe(items):
    phy=install(items)
    assert len(phy)==98 and phy.index(b'tag_origin')==0
    q=captured[-1][1]
    assert len(q)==25 and q[-1]==0
    duplicates=[i for i,n in enumerate(phy) if n in phy[:i]]
    assert list(q[16:-1])==sum(([j+1,phy.index(phy[j])+1] for j in duplicates),[])
    channels=list(reversed(phy))+[b'missing_channel',phy[0],phy[88],phy[4]]
    mapped,mask=mapping(channels)
    assert mapped==[phy.index(x) if x in phy and x not in channels[j+1:] else 127 for j,x in enumerate(channels)]
    assert mask==sum(1<<j for j in set(mapped) if j!=127)
    matches=[a.invoke(0x476190,(sid(x),),eax=obj) for x in phy]
    assert matches==[phy.index(x) for x in phy]
    assert a.invoke(0x476190,(400,),eax=obj)==0xffffffff
    assert a.get(obj+4)==0
    seq=list(range(97,-1,-1))
    seq.remove(0);seq=[0]+seq
    rows={};result=bytearray(bytes(matches+mapped))
    last=0
    for j in seq:
        v,ready,calls=a.read(j)
        assert ready>>j&1 and ready|last==ready
        assert calls==([120,132] if last>>j&1 else [120,124,125,126,132]),(j,calls)
        useful=b''.join(v[o:o+12] for o in (0,16,32,48))
        rows[j]=useful;result+=ready.to_bytes(16,'little')+useful
        last=ready
    assert last==2**98-1
    for k in duplicates:assert rows[k]==rows[phy.index(phy[k])]
    return result

items=list(product(range(4),range(4,29),range(29,32)))
assert len(items)==300
cache={};table=bytearray()
for combo in items:
    pins=tuple(geo[k]['hashes'][1] for k in combo)
    if pins not in cache:cache[pins]=observe(combo)
    table+=bytes([*combo,list(cache).index(pins)])
rows=b''.join(cache.values())
assert all(len(p)==6472 for p in cache.values())
header=b''.join(p.encode('ascii').ljust(64,b'\0') for p in models)
assert len(header)==32*64
vectors=struct.pack('<III',len(models),len(items),len(cache))+header+table+rows
summary=dict(game=sha((main.parent/'gamex86.dll').read_bytes()),engine=sha(Path(sys.argv[2]).read_bytes()),
    aliases=list(map(len,groups)),models=len(geo),assemblies=len(items),unique_part_sets=len(cache),
    resource_sequence=sha(json.dumps([g['hashes'] for g in geo],separators=(',',':')).encode()),
    unique_pose_sets=len(set(map(bytes,cache.values()))),samples=len(cache)*98,root_tag=0,duplicates=4,channels=102,
    inputs='Supplied local resources. DObj with three model handles, controlled pool and IDs. Actual 4761F0, 476190, 478FC0 and GAME+ENGINE bone reads. No active clip.',
    vectors=dict(bytes=len(vectors),sha256=sha(vectors)))
print(summary)
for k,b in [('poses.bin',vectors),('ORIGINAL.json',(json.dumps(summary,indent=2)+'\n').encode())]:
    dest=w/k
    if not dest.exists():dest.write_bytes(b)
    assert dest.read_bytes()==b

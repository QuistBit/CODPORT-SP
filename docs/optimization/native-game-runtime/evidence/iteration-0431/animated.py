"""Measure original animated model-space rows on pinned E0414 inputs. No raw files emitted."""
from pathlib import Path
import math,struct,hashlib,sys,json,zipfile
from unicorn.x86_const import UC_X86_REG_EIP
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0431')
def setup(root,parts):
    f=ev/'iteration-0430/original.py'
    s=f.read_text(encoding='utf-8-sig').split('    def cases():')[0]
    s=s.replace('            if ip==0x51B3DD:',"""            if ip in (0x47bd40,0x479c20,0x4791c0,0x4799a0,0x4766e0):
                self.calls.append(ip)
            if ip==0x51B3DD:""")
    d={}
    exec(compile(s+'    return a,ns,names,tag\n',str(f),'exec'),d)
    return d['original'](root,parts,None)
def sources(main):
    with zipfile.ZipFile(main/'pak0.pk3') as z:
        pins=json.loads((ev/'iteration-0430/rig-plain.json').read_bytes())['inputs']
        def resource(k):
            b=z.read(k)
            assert hashlib.sha256(b).hexdigest()==pins[k]['sha256']
            return b
        return [resource(k) for k in ('xmodel/parachute_animrig','xmodelparts/parachute_animrig1','xanim/player_landing_roll')]
def observed(main,rig,clip):
    a,ns,names,tag=setup(main.parent,rig)
    assert tag==2 and len(names)==48
    u=a.cpu
    obj=ns['DOBJ']
    # Controlled copy of the E0414 two-node projection and a sparse track binding.
    base=0x72000000
    u.mem_map(base,0x300000)
    def write(where,fmt,*args):u.mem_write(where,struct.pack('<'+fmt,*args))
    tree,definition,asset,parts,ids,idx,pairs,flags,qt,tt,ts=[base+k*256 for k in range(11)]
    a.put(0x13F9E38,base+0x10000)
    a.put(0x885E64,0x200000)
    a.put(0xa8f648,1)
    a.put(obj,tree)
    a.put(obj+12,ids)
    write(tree,'IIHH',definition,0,1,2)
    write(definition,'6I',0,2,1,1<<16,0,asset)
    a.put(asset+4,parts)
    write(parts,'8I',200,0,0,idx,pairs,0,0,flags)
    write(ids,'2H3B',0,2,0,0,0)
    # The fixture already owns a duplicate table at string ID 1.
    mapping=a.get(0x8d8bf8)+2*8+4
    assert struct.unpack_from('<HHHBH',clip)==(14,201,30,0,30)
    p=17
    labels=[]
    for i in range(30):
        end=clip.index(0,p);labels.append(clip[p:end]);p=end+1
    indexes=[names.index(s) for s in labels]
    assert len(set(indexes))==30 and 0 not in indexes and indexes.index(tag)==1
    write(idx,'H',30)
    u.mem_write(mapping,sum(1<<j for j in indexes).to_bytes(16,'little')+bytes(indexes))
    u.mem_write(flags,clip[13:17])
    for i in range(30):
        simple=(clip[13+i//8]>>(i%8))&1
        nq=struct.unpack_from('<H',clip,p)[0];p+=2
        qpos=p;p+=nq*(2 if simple else 6)+(nq if 1<nq<201 else 0)
        nt=struct.unpack_from('<H',clip,p)[0];p+=2
        if indexes[i]==tag:
            assert (simple,nq,nt)==(1,1,122)
            z=struct.unpack_from('<h',clip,qpos)[0]
            w=int(math.sqrt(32767**2-z*z)+.5)
            if clip[9+i//8]&(1<<(i%8)):z,w=-z,-w
            write(qt,'hhH',z,w,0)
            write(tt,'IH',ts,nt-1)
            u.mem_write(tt+6,clip[p:p+nt])
            u.mem_write(ts,clip[p+nt:p+nt*13])
            write(pairs+8*i,'II',tt,qt)
        p+=nt*12+(nt if 1<nt<201 else 0)
    assert len(clip)-p==17
    def read(raw):
        assert len(raw)==64
        for i in (0,1):
            o=0xa6d010+68*(i+1)
            u.mem_write(o+40,raw[32*i+4:32*(i+1)])
        a.put(ns['STAMP'],a.get(ns['STAMP'])+1)
        a.calls=[]
        try:row,mask,seq=a.read(tag)
        except Exception:
            print('ENGINE location',hex(u.reg_read(UC_X86_REG_EIP)),a.events,a.calls)
            raise
        assert seq==[120,124,125,126,132] and mask==5
        assert a.calls==[0x47bd40,0x479c20,0x4799a0 if struct.unpack_from('<f',raw,36)[0]==1 else 0x4791c0,0x4766e0],a.calls
        return row
    return read
def trace(mode,raw):
    if mode=='early':
        receipt=dict(trace_sha256='d32a045e2798e98e295f46024604d5038d7a32c37d394c695e4b576ca507d550',steps=134)
    else:
        receipt=json.loads((ev/'iteration-0412'/(mode+'.json')).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==receipt['trace_sha256']
    assert len(raw)==168+88*receipt['steps']
    yield 0,0,0,raw[104:168]
    for i in range(168,len(raw),88):
        tick,attempt,resume=struct.unpack_from('<3I',raw,i)
        yield tick,attempt,resume,raw[i+24:i+88]

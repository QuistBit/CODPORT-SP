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
w=Path('build/native-game-runtime/iteration-0547')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

def census():
    from pathlib import Path
    import runpy,sys,hashlib,json,zipfile,collections,re
    from collections import Counter
    w=Path('build/native-game-runtime/iteration-0547')
    d=Path('docs/optimization/native-game-runtime/evidence')
    p=d/'iteration-0036'
    source=p/'campaign_census.py'
    def sha(b):return hashlib.sha256(b).hexdigest()
    prior=json.loads((p/'campaign-module-metadata.json').read_bytes())
    assert prior['generator_sha256']==sha(source.read_bytes().replace(b'\r\n',b'\n'))=='ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c'
    parse=runpy.run_path(str(source))['entities']
    assets=Path(sys.argv[3])
    maps=[];coverage=Counter();classes=Counter();sources=Counter()
    records={}
    for m in prior['BSP_members']:
        if m['map_category']=='mp-path':continue
        lump=m['entity_lump']
        with zipfile.ZipFile(assets/m['archive']) as z:
            with z.open(m['member']) as stream:
                stream.seek(lump['offset']);raw=stream.read(lump['bytes'])
        assert sha(raw)==lump['sha256']
        rows=parse(raw)
        assert len(rows)==m['entity_count']
        data=[];names=collections.defaultdict(list)
        for i,r in enumerate(rows):
            e={}
            for k,v in r:e.setdefault(k.lower(),v)
            data.append(e)
            if 'targetname'in e:names[e['targetname']].append(i)
        records[m['fs_key']]=data

    return records
bsp=census()
assert len(bsp)==33
assert get(0x200a4a58)==0x20042040 and textat(get(0x200a4a54))=='getentarray'
assert textat(get(0x2008a270))=='targetname' and get(0x2008a274)==0x182 and get(0x2008a278)==4
scratch=heap+0x800000
# Controlled services only. Constructor and typed field search execute in GAME.
put(0x200a4834,scratch)
m.mem_write(scratch+0x50,b'\xd9\x05'+struct.pack('<I',scratch+0x48)+b'\xc3')
points={0x20040d70:'key',0x200750ab:'atof',0x20074f0d:'atoi',scratch:'engine'}
for key,offset in [('argc',0x9974),('intern',0x9950),('field',0x994c),('index',0x9a24),
                    ('array',0x99b0),('entity',0x998c),('append',0x99a8)]:
    points[get(0x200e0000+offset)]=key
assert len(points)==11
def monitor(cpu,pc,n,d):
    op=points[pc]
    if op=='key':
        k=textat(arg(1))
        assert k==['wait','random','accumulate','threshold'][len(keys)]
        value=props.get(k,textat(arg(2)))
        keys.append(k)
        m.mem_write(scratch+0x80,value.encode('ascii')+b'\0')
        put(arg(3),scratch+0x80)
        return ret(int(k in props))
    if op=='atof':
        m.mem_write(scratch+0x48,struct.pack('<f',float(textat(arg(1)))))
        m.reg_write(PC,scratch+0x50)
        return
    if op=='atoi':return ret(int(textat(arg(1))))
    if op=='engine':
        assert arg(2)==unit and arg(1)==[49,66][len(traps)]
        traps.append(arg(1))
        if arg(1)==66:
            assert get(unit+0xc4)==0x405c0008 and get(unit+0xa0)==1
            assert get(unit+0x1d8)==32000 and get(unit+0x1b8)==10
            assert get(unit+0x1bc)==get(unit+0x1c0)==5
        return ret()
    if op=='argc':return ret(2)
    if op=='intern':assert arg(1)==0;return ret(query)
    if op=='field':assert arg(1)==1;return ret(0x2008c1e0)
    if op=='index':assert textat(arg(2))=='targetname';return ret(7)
    if op=='array':calls.append([]);return ret()
    if op=='entity':
        assert not arg(2) and len(calls)==1
        calls[0].append(arg(1));return ret()
    if op=='append':appends.append(calls[0][-1]);return ret()
    raise ValueError(op)
for pc in points:m.hook_add(UC_HOOK_CODE,monitor,begin=pc,end=pc)
def word(a,v):m.mem_write(a,struct.pack('<H',v))
def search():
    calls.clear();appends.clear()
    m.reg_write(SP,stack);put(stack,end)
    m.emu_start(0x20042040,end,count=50000)
    assert reg(PC)==end and calls==[appends]
    return list(appends)
all_rows=[];groups=[];calls=[];appends=[]
for ordinal,(label,rows)in enumerate(sorted(bsp.items())):
    targets={};subset=[]
    for i,props in enumerate(rows):
        if props.get('classname','').lower()!='trigger_damage':continue
        model=props.get('model','')
        assert model.startswith('*') and int(model[1:])>0
        target=props.get('targetname','')
        role=targets.setdefault(target,len(targets)+1) if target else 0
        slot=len(subset)+64
        unit=ent(slot)
        m.mem_write(unit,bytes(0x2c8))
        word(unit+6,slot);word(unit+0x182,role)
        m.mem_write(unit+0x118,b'\x01')
        flags=int(props.get('spawnflags','0'));put(unit+0x130,flags)
        keys=[];traps=[];fp()
        go(0x20044050,unit)
        assert traps==[49,66] and len(keys)==4
        assert get(unit+0x130)==flags and u16(unit+0x182)==role
        assert get(unit+0x210)==bits(float(props.get('wait','0.5')))
        assert not (get(unit+0x214) or get(unit+0x250) or get(unit+0x1f8))
        subset.append(dict(map=ordinal,slot=slot,group=role,model=int(model[1:]),flags=flags,wait=get(unit+0x210)))
    if not subset:continue
    all_rows+=subset
    m.mem_write(ent(0),bytes(64*0x2c8))
    put(0x202db22c,64+len(subset))
    for target,query in list(targets.items())+[('',600)]:
        expected=[r['slot']for r in subset if r['group']==query]
        assert search()==expected
        if expected:
            q=ent(expected[0]);m.mem_write(q+0x118,b'\x00')
            assert search()==expected[1:]
            m.mem_write(q+0x118,b'\x01')
            word(q+0x182,0)
            assert search()==expected[1:]
            word(q+0x182,query)
        groups.append(dict(map=ordinal,group=query,matches=expected,windows=target=='window'))
assert len(all_rows)==284 and sum(len(g['matches'])for g in groups)==270
assert sum(len(g['matches'])for g in groups if g['windows'])==100
doc=dict(game=sha(game),engine=sha(image),api=sha(api),maps=len(bsp),rows=all_rows,groups=groups,
    calls=[49,66],native_contents=0x405c0008,scope='Original constructor and filtered entity lookup. Supplied key/value, conversion and engine services, packed test slots and representative intern IDs.')
data=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(data)
print(sha(data),len(all_rows),len(groups),len(set(r['map']for r in all_rows)),sum(g['group']==600 for g in groups))

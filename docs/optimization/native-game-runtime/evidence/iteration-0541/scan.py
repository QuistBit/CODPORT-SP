from pathlib import Path
import hashlib,json,sys,zipfile
def sha(data):return hashlib.sha256(data).hexdigest()
prior_assets=Path('docs/optimization/native-game-runtime/evidence/iteration-0520')
def verify_defs(assets):
    meta=(prior_assets/'DEFS.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha(meta)==json.loads((prior_assets/'MANIFEST.json').read_bytes())['files']['DEFS.json']['sha256']
    order=json.loads(meta);defs={}
    for pak in sorted(Path(assets).glob('pak*.pk3')):
        with zipfile.ZipFile(pak) as z:
            for x in z.infolist():
                n=x.filename.lower().replace('\\','/')
                if n.startswith('weapons/sp/')and not x.is_dir():
                    defs[n]=z.read(x)
    return order,defs
def entries(assets):
    order,files=verify_defs(assets)
    assert len(order)==len(files)==len(set(y[2]for y in order))==48
    data=[]
    for i,x in enumerate(order):
        (k,b),=[(k,b)for k,b in files.items() if sha(b)==x[2]]
        assert b.startswith(b'WEAPONFILE\\')and sha(k[11:].encode())==x[0] and len(b)==x[1]
        tokens=b.decode('latin1').split('\\')
        def field(name):
            assert tokens.count(name) in (0,1)
            return tokens[tokens.index(name)+1] if name in tokens else ''
        data.append((k[11:],field('radiantName'),field('worldModel')))
    return data
from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0541')
d=Path('docs/optimization/native-game-runtime/evidence')
p=d/'iteration-0036'
source=p/'campaign_census.py'
def sha(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((p/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==sha(source.read_bytes().replace(b'\r\n',b'\n'))=='ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c'
parse=runpy.run_path(str(source))['entities']
assets=Path(sys.argv[1])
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

defs=entries(assets)
matches=[];kinds=Counter()
for m,es in records.items():
    for idx,ent in enumerate(es):
        key=ent.get('classname','')
        if not key.startswith('weapon_'):continue
        row=[j+1 for j,t in enumerate(defs) if t[1]==key]
        item=row[0]if row else 0
        data=dict(map=m,index=idx,item=item,matches=len(row),has_name='targetname' in ent,
            suspended=bool(int(ent.get('spawnflags',0))&1),exact=bool(item and defs[item-1][2]==ent.get('model')),
            same_path=bool(item and defs[item-1][2].lower()==ent.get('model','').lower()))
        matches.append(data)
        kinds[item]+=1
def c(v):return json.dumps(v,ensure_ascii=True)
emit=[]
for a in matches:
    e=records[a['map']][a['index']]
    assert a['same_path'] and a['item']>0 and int(e.get('spawnflags','0'))in (0,1)
    assert len(e['classname'])<64 and len(e['model'])<64
    flags=int(a['suspended'])
    emit.append('{'+','.join([c(e['classname']),c(e['model']),str(a['item']),str(flags),str(int(a['has_name'])),str(int(e.get('count','0')))])+'}')
fixtures=('static const Case input[]={\n'+',\n'.join(emit)+'\n};\n').encode()
(w/'authored.inc').write_bytes(fixtures)
doc=dict(maps=len(records),counts=kinds,fixtures=sha(fixtures),rows=matches)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'MAPS.json').write_bytes(payload)
print(len(records),len(matches),kinds,len(payload),sha(payload))

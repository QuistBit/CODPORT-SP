from pathlib import Path
import runpy,sys,hashlib,json,zipfile,struct,collections
from collections import Counter
import math
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0036/campaign_census.py'
def digest(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))=='ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c'
parse=runpy.run_path(str(source))['entities']
def take(main):
    old=json.loads((d/'iteration-0547/ORIGINAL.json').read_bytes())
    db={r['map']for r in old['groups'] if r['windows']}
    sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
    for j in sorted(db):
        rec=sp[j];l=rec['entity_lump']
        with zipfile.ZipFile(Path(main)/rec['archive']) as z:blob=z.read(rec['member'])
        pin=digest(blob)
        assert pin==rec['sha256']
        assert blob[:8]==b'IBSP;\0\0\0'
        def lump(i):
            n,off=struct.unpack_from('<II',blob,8+i*8)
            assert off+n<=len(blob)
            return memoryview(blob)[off:off+n]
        models=list(struct.iter_unpack('<6f6I',lump(27)))
        materials=list(struct.iter_unpack('<64sII',lump(0)))
        planes=list(struct.iter_unpack('<4f',lump(2)))
        sides=lump(3)
        brushes=[];offset=0
        for ns,mi in struct.iter_unpack('<HH',lump(4)):
            assert ns>=6
            axial=struct.unpack_from('<f4xf4xf4xf4xf4xf4x',sides,offset)
            bounds=axial[::2]+axial[1::2]
            extra=[planes[struct.unpack_from('<I',sides,offset+8*t)[0]]for t in range(6,ns)]
            brushes.append((materials[mi][2]&0xdfff7ffb,bounds,extra))
            offset+=8*ns
        raw=blob[l['offset']:l['offset']+l['bytes']]
        assert digest(raw)==l['sha256']
        allfields=[{k.lower():v for k,v in pairs}for pairs in parse(raw)]
        for pairs in parse(raw):
            fields={}
            for k,v in pairs:fields.setdefault(k.lower(),v)
            if fields.get('targetname')!='window':continue
            assert fields['classname']=='trigger_damage'
            idx=int(fields['model'][1:]);model=models[idx]
            start,count=model[-2:]
            assert 0<idx<510 and count>0 and start+count<=len(brushes)
            yield j,rec,idx,fields,[e for e in allfields if fields.get('target') and e.get('targetname')==fields['target']],models,pin
from pathlib import Path
import struct
w=Path('build/native-game-runtime/iteration-0548')
def cases():
    with (w/'contacts.bin').open('rb') as f:
        while t:=f.read(28):
            j,m,p,n,*o=struct.unpack('<4I3f',t)
            yield j,m,p,o,list(struct.iter_unpack('<3fii',f.read(n*20)))
test={(j,m):(o,rows)for j,m,p,o,rows in cases()}
def f32(n):return struct.unpack('<f',struct.pack('<f',n))[0]
def center(meta):return [f32((f32(meta[k]-1)+f32(meta[k+3]+1))*.5) for k in range(3)]
def grids(root):
    for j,rec,m,f,others,models,pin in take(root):
        o,rows=test[j,m]
        assert o==center(models[m])
        ext=[next(r[k] for r in rows if r[4]==k+1 and not r[3]) for k in range(3)]
        ax=int(ext[1]-o[1]>ext[0]-o[0])
        opts=[]
        for q in others:
            if not q.get('model','').startswith('*'):continue
            base=center(models[int(q['model'][1:])])
            x,y=[max(0,2*(int(int(f32(ext[k]-base[k]))/24) or 1))for k in (ax,2)]
            opts.append((x,y))
        yield j,rec,m,opts,others,ax,pin
out=Path('build/native-game-runtime/iteration-0550')
reference=json.loads((d/'iteration-0548/ORIGINAL.json').read_bytes())
assert digest((w/'contacts.bin').read_bytes())==reference['records']['sha256']
data=collections.defaultdict(list);ambiguity=Counter();calls=Counter()
for j,rec,idx,opts,others,axis,pin in grids(sys.argv[1]):
    assert pin==reference['inputs'][str(j)]
    targets=[e for e in others if e.get('model','').startswith('*')]
    assert len(opts)==len(targets)==1 and targets[0]['classname']=='script_brushmodel'
    assert not targets[0].get('origin') and not targets[0].get('angles')
    if len(others)!=1:ambiguity[j]+=1
    x,y=opts[0]
    assert x>0 and y>0
    data[j].append((x,y))
    origin,rows=test[j,idx]
    calls[j]+=sum([r[3]for r in rows if r[4]==k].index(0)+1 for k in (1,2,3))
table={}
for j,pairs in data.items():
    table[j]=dict(models=len(pairs),ambiguous=ambiguity[j],contacts=calls[j],
        containers=sum(1+x for x,y in pairs),vectors=sum(x*y for x,y in pairs),
        entries=sum(x*(y+1)for x,y in pairs),
        shapes=Counter(str(x)+'x'+str(y) for x,y in pairs))
assert table[12]['models']==49 and table[12]['containers']==157
assert table[12]['contacts']==3357 and sum(ambiguity.values())==1
assert len(data)==6 and sum(map(len,data.values()))==100
# Only dimensions enter the independent program. No map data in the header.
text='static const unsigned char sizes[][2]={'+','.join('{%d,%d}'%t for t in data[12])+'};\n'
raw=(json.dumps(dict(cases=reference['records'],source_inputs=reference['inputs'],estimates=table,
    synthetic_sizes=digest(text.encode()),scope='Counts use the sole inline target per group. One name also belongs to an entity without a model. No claim about runtime resolution or retained counts.'),indent=2,sort_keys=True)+'\n').encode()
(out/'grid.inc').write_bytes(text.encode())
(out/'GRID.json').write_bytes(raw)
print(digest(raw),table[12])

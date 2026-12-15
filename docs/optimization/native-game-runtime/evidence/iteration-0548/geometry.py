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
        for pairs in parse(raw):
            fields={}
            for k,v in pairs:fields.setdefault(k.lower(),v)
            if fields.get('targetname')!='window':continue
            assert fields['classname']=='trigger_damage'
            idx=int(fields['model'][1:]);model=models[idx]
            start,count=model[-2:]
            assert 0<idx<510 and count>0 and start+count<=len(brushes)
            yield (j,rec,idx,model,brushes[start:start+count],fields,pin)

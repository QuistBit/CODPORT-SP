from pathlib import Path
import struct,json,zipfile,sys,hashlib,collections
w=Path('build/native-game-runtime/iteration-0452')
def load(data):
    assert data[:4]==b'IBSP' and struct.unpack_from('<I',data,4)[0]==59
    def lump(k,stride):
        size,at=struct.unpack_from('<II',data,8+8*k)
        assert not size%stride and at+size<=len(data)
        return range(at,at+size,stride)
    materials=[struct.unpack_from('<I',data,a+68)[0] for a in lump(0,72)]
    brushes=[materials[struct.unpack_from('<H',data,a+2)[0]]&0xdfff7ffb for a in lump(4,4)]
    surfaces=[materials[struct.unpack_from('<H',data,a)[0]] for a in lump(24,16)]
    def report(items):
        def count(mask):return sum(bool(x&mask) for x in items)
        return dict(total=len(items),support=count(0x810011),hull=count(0x2810011),full=count(0x281c011),
            lifted=sorted([hex(x),n] for x,n in collections.Counter(items).items() if x&0x800010 and not x&0x10001),
            occupancy=sorted([hex(x),n] for x,n in collections.Counter(items).items() if x&0xc000 and not x&0x2810011))
    return dict(sha256=hashlib.sha256(data).hexdigest(),brushes=report(brushes),surfaces=report(surfaces))
selected={}
for p in sorted(Path(sys.argv[1]).glob('pak[0-9].pk3')):
    with zipfile.ZipFile(p) as z:
        for name in z.namelist():
            parts=name.lower().split('/')
            if len(parts)==2 and parts[0]=='maps' and name.lower().endswith('.bsp'):
                selected[name]=(p,name)
results={}
for key,(p,name) in sorted(selected.items()):
    with zipfile.ZipFile(p) as z:
        data=z.read(name)
        results[key]=dict(pack=p.name,**load(data))
for k,x in results.items():
    if any(x[how][tag] for how in ('brushes','surfaces') for tag in ('lifted','occupancy')) or 'training' in k or 'pathfinder' in k:print(k,x['brushes'],x['surfaces'])
print('maps',len(results))
(w/'world.json').write_bytes((json.dumps(results,separators=(',',':'))+'\n').encode())

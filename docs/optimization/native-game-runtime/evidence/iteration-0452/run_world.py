from pathlib import Path
import struct,json,zipfile,sys,hashlib,subprocess
w=Path('build/native-game-runtime/iteration-0452')
maps=json.loads((w/'world.json').read_bytes())
rows={}
for name,info in maps.items():
    expected=sum(n for _,n in info['brushes']['lifted'])
    if not expected and name!='maps/training.bsp':continue
    with zipfile.ZipFile(Path(sys.argv[1])/info['pack']) as z:
        data=z.read(name)
    assert hashlib.sha256(data).hexdigest()==info['sha256']
    r=subprocess.run([str(w/'world/test.exe')],input=struct.pack('<I',len(data))+data,stdout=subprocess.PIPE,timeout=100,check=True)
    stats=list(map(int,r.stdout.split()))
    print(name,stats)
    assert len(stats)==7 and sum(stats[:2])==expected and stats[-1]==expected*4
    rows[name]=dict(zip(('world','inline','support_diff','hull_diff','support_hits','hull_hits','queries'),stats))
(w/'observed.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())

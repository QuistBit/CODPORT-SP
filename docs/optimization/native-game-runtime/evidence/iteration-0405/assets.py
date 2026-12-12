from pathlib import Path
import hashlib,sys,zipfile,json
w=Path('build/native-game-runtime/iteration-0405')
pins={}
with zipfile.ZipFile(Path(sys.argv[1])/'main'/'pak0.pk3') as z:
    for name in ['c47','crate_misc1','barrels','crate_misc2','crate_champagne1']:
        p='xmodel/'+name
        q='xmodelparts/'+z.read(p)[30:].split(b'\0')[0].decode('ascii')
        for path in [p,q]:
            data=z.read(path)
            pins[path]=[len(data),hashlib.sha256(data).hexdigest()]
            dest=w/'vfs'/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
(w/'ASSETS.json').write_bytes((json.dumps(pins,indent=2)+'\n').encode())

from pathlib import Path
import json,sys,hashlib,zipfile
w=Path('build/native-game-runtime/iteration-0404')
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0403')
assets=json.loads((e/'ORIGINAL.json').read_bytes())['resources']
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3') as z:
    for dest,name in [('first','animation_rig_parachute'),('second','c47')]:
        path='animtrees/'+name+'.atr'
        raw=z.read(path)
        assert hashlib.sha256(raw).hexdigest()==assets[path]['sha256']
        (w/(dest+'.atr')).write_bytes(raw)

from pathlib import Path
import zipfile,hashlib,sys
w=Path('build/native-game-runtime/iteration-0418')
z=zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3')
a=z.read('animscripts/scripted.gsc')
assert hashlib.sha256(a).hexdigest()=='f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'
for name,b in [('scripted.txt',a),('human.atr',z.read('animtrees/generic_human.atr')),('other.atr',z.read('animtrees/animation_rig_parachute.atr'))]:
 print(name,len(b),hashlib.sha256(b).hexdigest())
 assert not (w/name).exists() or (w/name).read_bytes()==b
 (w/name).write_bytes(b)

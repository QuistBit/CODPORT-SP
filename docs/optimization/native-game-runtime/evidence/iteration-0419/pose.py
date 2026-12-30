from pathlib import Path
import zipfile,sys,json,hashlib
a=zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3').read('animscripts/SetPoseMovement.gsc')
assert hashlib.sha256(a).hexdigest()=='bfbda770825e513c19be2d0cd5200bf70a9421e2ec70bd9c0fe40b593e78bb56'
p=Path('build/native-game-runtime/iteration-0419/pose.txt')
assert not p.exists() or p.read_bytes()==a
p.write_bytes(a)

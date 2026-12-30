"""Reuse the unchanged field corpus; verify public LF witnesses and private bytes."""
from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0569')
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0566')
prev=w.parent/'iteration-0566'
def digest(data):return hashlib.sha256(data).hexdigest()
manifest=json.loads((e/'MANIFEST.json').read_bytes())['files']
def stage(k,b):
 p=w/k
 if not p.exists() and __name__!='verify':
    with p.open('xb') as f:f.write(b)
 assert p.read_bytes()==b,k
for name in 'sample.h roster.c life.c session.c trigger.c ORIGINAL.json RADIUS.json TEXT.json SPAWNERS.json BIAS.json BIRTH.json POSE.json'.split():
 data=(prev/name).read_bytes()
 lf=data.replace(b'\r\n',b'\n')
 assert lf==(e/name).read_bytes().replace(b'\r\n',b'\n') and digest(lf)==manifest[name]['sha256'],name
 stage(name,data)
for name in 'private.bin keys.bin radius.bin text.bin spawners.bin bias.bin pose.bin'.split():
 stage(name,(prev/name).read_bytes())

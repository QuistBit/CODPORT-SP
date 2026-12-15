from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0541')
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0539')
for original,local in [('probe.c','health.c'),('item.c','registered.c'),('world.c','world.c')]:
    raw=(e/original).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()==json.loads((e/'MANIFEST.json').read_bytes())['files'][original]['sha256']
    if original==local:assert raw.decode().strip()==(w/local).read_text(encoding="utf-8-sig").strip()
    elif __name__=='verify':assert (w/local).read_bytes()==raw
    else:(w/local).write_bytes(raw)

"""Materialize only the E0421 test dependency set from ordinary 68afe48 blobs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
if not __debug__:
    raise RuntimeError('Assertions required')
base='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
old,out=map(Path,sys.argv[1:])
assert out.resolve().is_relative_to((Path.cwd()/'build/worker').resolve())
def keys(side):
    d=json.loads((old/('paired-'+side+'-inputs.json')).read_bytes())
    return sorted(k[len('candidate-src/'):] for k in d if k.startswith('candidate-src/src/'))
paths=keys('plain')
assert paths==keys('asan')
assert {k for k in paths if k.endswith('.c')}=={'src/game/cod1_gsc/gsc_'+n+'.c' for n in ('native_imports','session','fixture')}
raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join(base+':'+k+'\n' for k in paths).encode())
manifest={}
# Path witness required by X86/run.cmd. Never passed to cl.
key='src/game/gsc_host/g_cod1_entity_host.c'
anchor=subprocess.check_output(['git','show',base+':'+key])
p=out/key
p.parent.mkdir(parents=True,exist_ok=True)
if not p.exists():
    p.write_bytes(anchor)
assert p.read_bytes()==anchor
manifest[key]=hashlib.sha256(anchor).hexdigest()
offset=0
for k in paths:
    j=raw.index(b'\n',offset)
    fields=raw[offset:j].split()
    offset=j+1
    if fields[-1]==b'missing':
        print('historical only',k)
        continue
    oid,typ,size=fields
    assert typ==b'blob' and k.endswith(('.c','.h','.inc')) and '..' not in Path(k).parts,k
    v=raw[offset:offset+int(size)]
    assert hashlib.sha1(b'blob '+size+b'\0'+v).hexdigest()==oid.decode()
    offset+=len(v)+1
    p=out/k
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        assert p.read_bytes()==v
    else:
        p.write_bytes(v)
    manifest[k]=hashlib.sha256(v).hexdigest()
assert offset==len(raw)
text=json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n'
(out/'inputs.json').write_bytes(text)
print('source files',len(manifest),hashlib.sha256(text).hexdigest())

"""Materialize the pinned E0607 build with the complete verified delta through E0626."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0624')
base=w.parent/'iteration-0605'
ev=Path('docs/optimization/native-game-runtime/evidence')
source=w/'candidate-src'
root=w/'paired-replay'
verify=__name__=='verify'
def read(p):return json.loads(p.read_bytes())
def seal(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def aggregate(d):return seal(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(i,f):
    p=ev/f'iteration-{i:04d}'/f
    b=lf(p.read_bytes())
    assert seal(b)==read(p.parent/'MANIFEST.json')['files'][f]
    return json.loads(b)
def put(p,b):
    if verify:assert p.read_bytes()==b,p
    elif p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b)
def files(p):
    return {f.relative_to(p).as_posix():seal(f.read_bytes()) for f in p.rglob('*')if f.is_file()}
first=old(605,'BUILD_INPUTS.json')
rebuilt=old(605,'REBUILT.json')
base_files=files(base/'paired-replay')
assert aggregate(base_files)==rebuilt['inputs'] and len(base_files)==1999
assert rebuilt['inputs']['sha256']=='bb4fa12977c15b23a7f770111c221bb2d9753730be3f965ae001fbc551b4c44b'
changes={}
cursor=first['source']['after']
for i in range(607,625):
    d=old(i,'BUILD_INPUTS.json')['source'] if i!=624 else read(w/'source.json')
    assert d['before']==cursor
    cursor=d['after']
    changes.update(d['changes'])
assert cursor['sha256']=='07845805629b5a31a9603a9d6be9daa841bc0343a9c5b441a8e39cf2ddfe8d49'
changes.update(d['revision_headers'])
candidate=files(source)
assert aggregate({k:v for k,v in candidate.items() if k.startswith('src/')})==cursor
absent=set(base_files)-set(candidate)
assert absent=={'Build-Windows.cmd','tools/build_windows.ps1','tools/build_windows.py'}
assert len(candidate)==2044
# E0607's replay omits release-only packaging. Compare it separately
# with the full E0607 input archive and retain the same build boundary.
extra=set(candidate)-set(base_files)-set(changes)
assert len(extra)==8 and all(k.startswith('packaging/windows/') for k in extra)
for k in extra:
    assert candidate.pop(k)==seal((base/'candidate-src'/k).read_bytes())
combined={}
for key,h in sorted({**base_files,**candidate}.items()):
    p=source/key if key in candidate else base/'paired-replay'/key
    raw=p.read_bytes()
    assert seal(raw)==h
    b=lf(raw)
    if key in changes:assert changes[key]==h
    else:assert base_files[key]==seal(b),key
    combined[key]=seal(b)
    put(root/key,b)
assert files(root)==combined and len(combined)==2039
assert all(combined[k]==combined['src/game/q_shared.h'] for k in d['revision_headers'])
assert combined['tools/build_windows.ps1']==first['inputs']['tools/build_windows.ps1']
record={'experiment':'E0626','base':rebuilt['inputs'],'normalized':aggregate(combined),
        'files':len(combined),'changes':changes,'driver':combined['tools/build_windows.ps1']}
put(w/'SET.json',(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
print(record['normalized'],len(combined),len(changes))

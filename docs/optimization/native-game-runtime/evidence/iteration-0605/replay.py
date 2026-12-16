"""Reconstruct the exact compiler inputs in a private build directory.
Uses only Git objects, a fixed list and six local first-party patches.
No checkout, branch, environment or Git configuration changes.
"""
from pathlib import Path
import sys,subprocess,hashlib,json
if not __debug__:raise SystemExit('Python assertions required')
root=Path.cwd()
here=Path(__file__).absolute().parent
dst=Path('build/native-game-runtime/iteration-0605/paired-replay')
plan=(here/'plan.json').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(plan).hexdigest()=='f843f070e9320efd91f94db55219e372ad45f4f4717e8fef478a41f6964f514b'
record=json.loads(plan)
parent=record['basis']
def git(*a,src=None):return subprocess.check_output(['git',*a],input=src)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def agg(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def batch(paths):
    rows=dict()
    for line in git('ls-tree','-rz',parent,'--','src','tools','main/training_player.cfg','main/ui/menudef.h','packaging/windows','Build-Windows.cmd').split(b'\0')[:-1]:
        meta,name=line.split(b'\t',1)
        name=name.decode()
        if name.startswith('src/') or name in paths:
            mode,tp,key=meta.split()
            assert mode in (b'100644',b'100755') and tp==b'blob'
            rows[name]=key
    import io
    ds=io.BytesIO(git('cat-file','--batch',src=b''.join(k+b'\n'for k in rows.values())))
    blobs={}
    for name,key in rows.items():
        k,kind,n=ds.readline().rstrip().split()
        assert k==key and kind==b'blob'
        z=ds.read(int(n))
        assert ds.read(1)==b'\n'
        blobs[name]=lf(z)
    assert not ds.read()
    return blobs

assert git('rev-parse',parent+':src').decode().strip()==record['src_tree']
assert git('rev-parse',parent+':tools').decode().strip()==record['tools_tree']
assert dst.resolve()==root/dst and not dst.is_absolute() and not dst.is_symlink()
patches=[]
for key,entry in record['patches'].items():
    p=here/(key+'.patch')
    data=p.read_bytes()
    assert p.resolve()==p and pin(data)=={k:entry[k]for k in ('bytes','sha256')}
    assert data.count(b'\n+++ ')==entry['files']
    patches.append(str(p))
data=batch(record['selected'])
assert len(data)==1920 and agg({k:pin(v)for k,v in data.items()})==record['start']
if __name__!='verify':
    assert not dst.exists()
    dst.mkdir(parents=True)
    for k,b in data.items():
        name=dst/k
        assert name.resolve()==root/dst/k and name.resolve().is_relative_to(root/dst)
        name.parent.mkdir(exist_ok=True,parents=True)
        with name.open('xb') as f:f.write(b)
    for check in (['--check'],[]):
        git('-c','core.autocrlf=false','apply','--no-index','--whitespace=nowarn',
            '--directory='+dst.as_posix(),*check,*patches)
actual={}
for p in dst.rglob('*'):
    assert p.resolve()==root/p
    if p.is_file():actual[p.relative_to(dst).as_posix()]=pin(p.read_bytes())
assert len(actual)==record['files'] and agg(actual)==record['normalized']
assert agg({k:v for k,v in actual.items() if k.startswith('src/')})==record['sources']
assert sum(k not in actual for k in data)==record['removed']==1
assert sum(k not in data for k in actual)==record['added']==80
assert sum(actual[k]!=pin(data[k]) for k in data if k in actual)==record['modified']==313
print(len(actual),record['normalized']['sha256'])

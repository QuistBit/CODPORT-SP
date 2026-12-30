"""Assemble an isolated common source set and its separate client ABI patch.
Writes only private compiler inputs below the current experiment's build directory.
"""
from pathlib import Path
import difflib,hashlib,subprocess,sys,json
root=Path.cwd()
top=Path('build/native-game-runtime/iteration-0602')
control=top/'owner-study/integration'
s=top/'owner-study/readers-src'
out=top/'paired-lf'
parent='12466608eefa295154686b389c2b01b0a53d8ab6'
old=Path('docs/optimization/native-game-runtime/evidence/iteration-0597/AUDIT.json')
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def lf(b):return b.replace(b'\r\n',b'\n')
def agg(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
assert git('rev-parse',parent+':src').strip()==b'3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert pin(lf(old.read_bytes()))==read(old.parent/'MANIFEST.json')['files']['AUDIT.json']
assert out.resolve()==root/out and control.resolve()==root/control
if __name__!='verify':assert not out.exists()
m=read(old)
names=sorted({k for v in m['by_consumer'].values() for k in v if k.startswith(('src/cgame/','src/client/'))})
assert len(names)==18
full={p.relative_to(s).as_posix():p.read_bytes() for p in (s/'src').rglob('*')if p.is_file()}
source=read(s.parent/'source.json')
assert agg({k:pin(v)for k,v in full.items()})==source['after']==read(s.parent/'PILOT.json')['source']['after']
control_receipt=read(control/'common-only/LINKS.json')
assert control_receipt['targets']['wolf']['rc']==1120 and control_receipt['targets']['cgame']['rc']==0
control_log=(control/'common-only/wolf/link.log').read_bytes()
assert b'_CL_Cod1KeyBindingStartupQuery' in control_log and b'LNK2019' in control_log
assert pin(control_log)==control_receipt['targets']['wolf']['log']
recipes=['tools/windows-x86.json','tools/windows-headers.json']
for k in recipes:
    full[k]=(s/k).read_bytes()
    assert lf(full[k])==lf(git('show',parent+':'+k))
headers=json.loads(full[recipes[1]])
revisions={v for g in headers.values()for v in g.values()}
assert len(revisions)==31
others=['main/training_player.cfg','main/ui/menudef.h']+['packaging/windows/'+q for q in (
    'wolfconfig.cfg','Play-Training.cmd','Play-Training-Multi.cmd','Play-Training-Single.cmd',
    'Play-Training-Native.cmd','Play-Training.ps1','THREADING-MODES.md')]
for k in sorted(revisions.union(others)):full[k]=(s/k).read_bytes()
for k in source['revision_headers']:assert full[k]==full['src/game/q_shared.h']
for k in ('tools/build_windows.py','tools/build_windows.ps1','Build-Windows.cmd'):
    full[k]=git('show',parent+':'+k)
assert len(full)==1987
for f in (s/'tools/tests').glob('*.c'):
    k=f.relative_to(s).as_posix()
    b=lf(f.read_bytes())
    if k.endswith('opt_r47b_campaign_features_test.c'):
        before=b'1,1,1,0,0,0,0,0,1,0,0,1,1,1,0};'
        after=b'1,1,1,0,0,0,1,1,1,0,0,1,1,1,1};'
        assert b.count(before)==1
        b=b.replace(before,after)
        expected=lf((control/'profile_b.c').read_bytes()).split(b'#define main OriginalMain\n')[1].split(b'\n#undef main')[0]
        assert b.replace(b'../../src/game/gsc_host/g_cod1_campaign_features47.h',b'g_cod1_campaign_features47.h')==expected
    full[k]=b
assert len(full)==1992
after={k:pin(lf(v))for k,v in full.items()}
patch=[]
manifest={}
for k in names:
    assert k.startswith(('src/cgame/','src/client/')) and '..' not in k
    b=lf(git('show',parent+':'+k))
    a=lf(full[k])
    assert b!=a and b.endswith(b'\n') and a.endswith(b'\n')
    assert pin(b)==read(control/'common-only/RESULT.json')['control_files'][k]
    manifest[k]={'old':pin(b),'paired':pin(a)}
    diff=difflib.unified_diff(b.decode().splitlines(True),a.decode().splitlines(True),'a/'+k,'b/'+k,n=3)
    patch.extend(diff)
    if __name__!='verify':write(out/k,b)
for k,v in full.items():
    if k not in names:write(out/k,lf(v))
patch_file=control/'client-ABI85-61.patch'
data=''.join(patch).encode()
assert data.count(b'\n+++ b/src/')==18
write(patch_file,data)
if __name__!='verify':
    assert all((out/k).resolve()==root/out/k for k in names)
    for check in (['--check'],[]):
        git('-c','core.autocrlf=false','apply','--no-index','--whitespace=nowarn','--directory='+out.as_posix(),*check,str(patch_file))
    for k in names:
        b=(out/k).read_bytes()
        assert pin(lf(b))==after[k] and (out/k).resolve()==root/out/k
        if b!=lf(b):(out/k).write_bytes(lf(b))
actual={p.relative_to(out).as_posix():pin(p.read_bytes())for p in out.rglob('*')if p.is_file()}
assert actual==after,sorted(k for k in actual if actual[k]!=after.get(k))[:4]
receipt=dict(parent=parent,proposal=source['after'],protected_files=manifest,patch=pin(data),total_inputs=len(actual),
    normalized_inputs=agg(after),normalized_src=agg({k:v for k,v in actual.items() if k.startswith('src/')}),
    scope='Separate client patch applied to a private build copy only. No branch or live checkout edits.')
write(control/'PAIRED_SET.json',(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode())
print(len(manifest),pin(data),receipt['normalized_src'])

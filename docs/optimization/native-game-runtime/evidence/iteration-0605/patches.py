from pathlib import Path
import sys,subprocess,hashlib,json,collections,difflib
parent='41c79ea146271f636cc721438353ee5218b1eb59'
base=Path('build/native-game-runtime/iteration-0604')
s=base/'paired-replay'
audit=base.parent/'iteration-0605'
def read(p):return json.loads(p.read_bytes())
def git(*a,src=None):return subprocess.check_output(['git',*a],input=src)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def agg(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
previous=read(base/'SET.json')
assert previous['files']==1999 and previous['normalized']['sha256']=='4afd5cede84f3dd67275d78e68be35f4fa80e3978093cc9d3759ece3c4835242'
src=read(audit/'source.json')
assert previous['raw']==src['before'] and src['after']==read(audit/'BUILD_INPUTS.json')['source']['after']
assert sorted(src['changes'])==['src/client/snd_cod1_ambient.inc','src/client/snd_dma.c']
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
after={p.relative_to(s).as_posix():p.read_bytes()for p in s.rglob('*')if p.is_file()}
assert agg({k:pin(v)for k,v in after.items()})==previous['normalized']
candidate=audit/'candidate-src'
files={p.relative_to(candidate).as_posix():p.read_bytes()for p in (candidate/'src').rglob('*')if p.is_file()}
assert agg({k:pin(v)for k,v in files.items()})==src['after']
assert {k for k,v in files.items()if after.get(k)!=lf(v)}==set(src['changes'])
for k in src['changes']:
    after[k]=lf(files[k])
pn={k:pin(v)for k,v in after.items()}
record=dict(normalized=agg(pn),raw=src['after'],src=agg({k:v for k,v in pn.items()if k.startswith('src/')}),files=len(after),changes=src['changes'])
before=batch(after)
diffs=[k for k in sorted(set(before)|set(after)) if before.get(k)!=after.get(k)]
def named(k):
    if k.startswith(('src/cgame/','src/client/')):return 'client'
    if k.startswith('tools/tests/'):return 'tests'
    if k.startswith('src/server/'):return 'server'
    if k.startswith('src/game/cod1_gsc/') or k.startswith('src/game/gsc_host/'):return 'scripts'
    if k.startswith('src/game/g_'):return 'game'
    assert k.startswith(('src/game/','src/qcommon/','tools/source-revisions/')),k
    return 'shared'
def build(k):
    assert '\\' not in k and all(x not in ('','..','.') for x in k.split('/')) and not k.startswith('/')
    for v in (before,after):
        if k in v:assert v[k] and v[k].endswith(b'\n') and not b'\r' in v[k] and not b'\0' in v[k],k
    a,b=('a/'+k if k in before else '/dev/null'),('b/'+k if k in after else '/dev/null')
    old,new=(v.get(k,b'').decode('utf-8').splitlines(True) for v in (before,after))
    return ''.join(difflib.unified_diff(old,new,a,b,n=3)).encode('utf-8')
def out(path,data):
    if __name__!='verify' and not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as f:f.write(data)
    assert path.read_bytes()==data,path
dst=audit/'portable'
assert dst.resolve()==Path.cwd()/dst
names=sorted({named(k)for k in diffs})
assert len(diffs)==394 and len(before)==1920 and len(after)==1999
protected={k for k in diffs if named(k)=='client'}
patch=(base/'portable/client.patch').read_bytes()
assert pin(patch)['sha256']==read(base/'plan.json')['patches']['client']['sha256']
old_client={l[6:]for l in patch.decode().splitlines()if l.startswith('+++ b/')}
assert len(old_client)==29 and len(protected)==30 and protected==old_client|set(src['changes'])
out(audit/'SET.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
patches={}
for name in names:
    members=[k for k in diffs if named(k)==name]
    patch=b''.join(build(k)for k in members)
    if name=='client':
        assert len(members)==30 and set(members)==protected
    assert patch.count(b'\n+++ ')==len(members)
    out(dst/(name+'.patch'),patch)
    patches[name]=dict(**pin(patch),files=len(members))
    print(name,len(members),len(patch),flush=True)
plan=dict(basis=parent,src_tree=git('rev-parse',parent+':src').decode().strip(),
    tools_tree=git('rev-parse',parent+':tools').decode().strip(),
    selected=sorted(k for k in after if not k.startswith('src/')),patches=patches,
    start=agg({k:pin(v)for k,v in before.items()}),normalized=record['normalized'],sources=record['src'],
    added=sum(k not in before for k in diffs),removed=sum(k not in after for k in diffs),files=len(after),
    modified=sum(k in after and k in before for k in diffs),approval_for_live_client_edits=False)
assert len(plan['selected'])==50
out(dst/'plan.json',(json.dumps(plan,sort_keys=True,indent=2)+'\n').encode())

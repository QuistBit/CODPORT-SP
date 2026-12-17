"""Cross-check worker Git blobs, original dependency views and linked ENGINE without staging or running it."""
import hashlib,json,runpy,subprocess,sys
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0651').resolve()
nr=w.parent
base,other=(Path(s).resolve() for s in sys.argv[1:])
commits={"audio":"cbe4e62f9f7fee53b2ee9a6f3569634a2ae472a4","motion":"161b4b3ee03dea21b25b8a7cbca39f5f339607e9"}
paths={"audio":["audio-a10/RESULT.json","audio-a14/trace.py","audio-a15/RESULT.json","audio-a16/prepare.py","audio-a16/life.py","audio-a16/RESULT.json","audio-a17/RESULT.json","audio-a18/overlay18.py","audio-a18/RESULT.json","audio-a18/add.py","audio-a19/prepare.py","audio-a19/RESULT.json","audio-a19/verify.py","audio-a19/receive.py"],"motion":["motion-m20/observer.py","motion-m21/prepare.py","motion-m21/evaluate.inc","motion-m22/prepare.py","motion-m22/before.inc","motion-m22/pose.inc","motion-m22/player.inc","motion-m22/session.inc","motion-m22/after.inc","motion-m22/verify.py","motion-m24/prepare.py","motion-m24/observer.inc","motion-m24/verify.py"]}
kept=["audio-a14/trace.py","audio-a16/life.py","audio-a18/overlay18.py","audio-a18/add.py","audio-a19/RESULT.json","audio-a19/verify.py","audio-a19/receive.py","motion-m20/observer.py","motion-m21/evaluate.inc","motion-m22/before.inc","motion-m22/pose.inc","motion-m22/player.inc","motion-m22/session.inc","motion-m22/after.inc","motion-m22/verify.py","motion-m24/observer.inc","motion-m24/verify.py"]
def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args])
def blob(root,sha,ref):
    b=git(root,'show',sha+':'+ref)
    assert (root/ref).read_bytes().replace(b'\r\n',b'\n')==b,ref
    return b
texts={}
for role,root in [('audio',base),('motion',other)]:
    sha=commits[role]
    assert not git(root,'status','--porcelain','--','docs/coordination/work')
    assert git(root,'rev-parse',sha).decode().strip()==sha
    for name in paths[role]:
        texts[name]=blob(root,sha,'docs/coordination/work/'+name)
assert pin(texts['audio-a19/RESULT.json'])['sha256']=='c6ddbcd0db34de099ef9d9e6dbb2ca3366c0e35e7b2c61352b1246ea5f564c01'
ad=base/'docs/coordination/work/audio-a19'
wk=base/'build/worker'
d=wk/'a19/set01'
sys.path.insert(0,str(ad))
import prepare
# Anchor the worker input paths explicitly while keeping the main working directory.
prepare.worker=wk
prepare.old=wk/'a16/set01'
prepare.trial=wk/'a18'
prepare.delta=prepare.trial/'overlay01'
original=prepare.module
def bind(k,f,h):
    m=original(k,f,h)
    if k=='baseline':
        m.worker=wk
        m.a09=wk/'a09/stage02'
        m.a15=wk/'a15/projection01'
    return m
prepare.module=bind
verify=runpy.run_path(str(ad/'verify.py'))
exe=d/'bin/WolfSP.exe'
receipt=verify['inspect'](exe)
verify['full'](receipt,nr,d)
assert pin(exe.read_bytes())==receipt['engine']
assert receipt['engine']['sha256']=='a53eb8cd88e78e91407ce730211cd6042e83683558f53c8f626b1f8f925bac88'
print('A19',receipt['engine'],receipt['closure']['object_count'],len(receipt['return_codes']))
for f,h in receipt['readers'].items():assert pin(texts[f])['sha256']==h
m=other/'build/worker'
mm=['m21/private.inc','m22/actor-block.inc','m22/ready.inc','m22/controller.inc','m22/m21-lines.json','m24/controller-body.inc']
workers={f:pin((m/f).read_bytes()) for f in mm}
assert workers['m21/private.inc']['sha256']=='1aaf6a66b55fedde446b13df48365fca831e86a76be7022c1b30da210285c4bb'
for name in kept:
    target=w/name
    target.parent.mkdir(exist_ok=True)
    if not target.exists():target.write_bytes(texts[name])
    assert target.read_bytes()==texts[name]
r=dict(commits=commits,git_lf={f:pin(b)for f,b in texts.items()},pinned=workers,carried=kept,
       engine=receipt['engine'],closure=receipt['closure'],return_codes=receipt['return_codes'])
(w/'TRANSFER.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
print('verified',len(texts),'blobs',len(workers),'built fragments',len(kept),'review inputs')

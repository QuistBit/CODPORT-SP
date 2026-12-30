"""Observe only the owned Training process through the current objective and any natural handover."""
from pathlib import Path
import ctypes,hashlib,json,sys,os,re,subprocess,time
from ctypes import wintypes as wt
if not __debug__:raise RuntimeError('assertions required')
which=sys.argv[2]
assert which in ('candidate',)
w=Path('build/native-game-runtime/iteration-0664')/which
session=w/'session'
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0666-ordinary-'+which and r.resolve()==Path.cwd()/r
controls=w/'controls'
sys.path.insert(0,str(Path('tools/automation').resolve()))
import native_campaign_runtime as native
def digest(b):return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes()
    return dict(bytes=len(b),sha256=digest(b))
def read(p):return json.loads(p.read_bytes())
def owner_match(a):
    assert a['pid']>0 and Path(a['image']).resolve()==(r/'runtime/WolfSP.exe').resolve()
    assert a['creation_filetime']>0
    data=read(report)
    assert data['experiment']==pair['experiment'] and data['source_head']==pair['parent']
    assert data['diagnostic_scope']['candidate_sources']==pair['candidate']
    assert data['status']=='running' and data['owner']==a
    rec=json.loads((session/'plan.txt').read_bytes().splitlines()[0])
    assert rec['owner']==a and rec['status']=='launched'
    assert Path(rec['report'])==report.resolve()
    kernel,_=native.windows_api()
    handle=kernel.OpenProcess(0x1000,False,a['pid'])
    if not handle:raise ctypes.WinError()
    try:assert native.process_identity(kernel,handle,a['pid'])==a
    finally:kernel.CloseHandle(handle)


assert read(report)['status']=='running'
a=read(report)['owner']
owner_match(a)
tl=[json.loads(line)for line in(session/'startup.jsonl').read_bytes().splitlines()]
assert tl[-1]['event']=='handover' and tl[-1]['end_input']==1359
b=console.read_bytes()
assert b'Server: us_intro' in b and b'Server: pathfinder'not in b
q=console.parent/'e0330route'
assert q.resolve()==Path.cwd()/q and session.resolve()==Path.cwd()/session
assert len(list(q.iterdir()))==1359 and (q/'step1359.bin').read_bytes()==b'P000\n'
issued=session/'training-queue'
issued.mkdir()
assert issued.resolve()==Path.cwd()/issued
k=[int(x)for x in re.findall(rb'^\[E0330 ROUTE\] \w+ seq=(\d+) ',b.split(b'Server: us_intro')[-1],re.M)]
assert k
with (session/'queue-close.jsonl').open('x')as f:
 def save(**fields):
    print(json.dumps(dict(when_utc_ns=time.time_ns(),**fields),sort_keys=True),file=f,flush=True)
    os.fsync(f.fileno())
 save(event='handover_replay',pid=a['pid'],creation=a['creation_filetime'],prefix=dict(bytes=len(b),sha256=digest(b)),last_seen=k[-1],script=pin(Path(__file__)))
 for number in [1,k[-1]+12]:
    assert 1<=number<1359
    p=q/('step%04d.bin'%number)
    dest=issued/p.name
    assert not dest.exists() and p.is_file()and p.resolve()==Path.cwd()/p and len(p.read_bytes())==5
    info=pin(p)
    save(event='disable_old_step',name=p.name,command=info)
    owner_match(a)
    p.rename(dest)
    assert pin(dest)==info
    save(event='retained',name=p.name,command=pin(dest))
 save(event='closed',prefix=pin(console),code=0)
print('preserved original Training commands off queue',k[-1],1,k[-1]+12)

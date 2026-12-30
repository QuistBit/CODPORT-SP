"""Join the original consumer and the recent real deletion producer to the linked E0663 sources."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0661'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='5219a9106bc75feee7bd23c6887a3732bbeb7c91'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

prev=w.parent/'iteration-0660'
prior_ev=ev/'iteration-0660'
active='9d66bea94e061e91efea75827a624a7f76b5706e'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
retained=w.parent/'iteration-0659'
historical=ev/'iteration-0334'
prior=read(prior_ev/'BUILD_INPUTS.json')
source_tree='5ce825f4a3a0d8ca2055551ee51560e830866e92'
def historical_bytes(k):
    file=historical/k
    data=lf(file.read_bytes())
    assert pin(data)==read(historical/'MANIFEST.json')['files'][k]
    return data
def verify_worker(rootdir,tag,sha,expected):
    git('-C',str(rootdir),'merge-base','--is-ancestor',sha,'HEAD')
    prefix='docs/coordination/work/'+tag
    files={}
    for k in git('-C',str(rootdir),'ls-tree','-r','--name-only',sha,'--',prefix).decode().splitlines():
        p=Path(k)
        assert p.parent.as_posix()==prefix
        b=git('-C',str(rootdir),'show',sha+':'+k)
        assert b==lf((rootdir/k).read_bytes())
        put(w/tag/p.name,b)
        files[p.name]=pin(b)
    assert len(files)==expected
    return dict(commit=sha,files=files)
check_base()
import runpy,io,contextlib
audio=Path(sys.argv[1])
import zipfile
a67=verify_worker(audio,'audio-a67','b1d775b349833f890ed64ae9071652e1bf2fc20b',4)
a70=verify_worker(audio,'audio-a70','e9bd01b320055213579fdfb36670b26845b52f13',4)
pak=Path(sys.argv[2])
def execute(f,*args):
    r=subprocess.run([sys.executable,'-I','-B',w/f,*args],capture_output=True,timeout=60)
    print(f,r.returncode,pin(r.stdout),flush=True)
    if r.returncode or r.stderr:print(r.stderr.decode('utf-8','replace'),flush=True)
    assert r.returncode==0 and not r.stderr
    return r.stdout
build=root/'build'
runtime=build/'native-campaign-runtime'
ledger=w/'ledger.log'
put(ledger,execute('audio-a67/audio.py',runtime))
assert seal(ledger)['sha256']==read(w/'audio-a70/pins.json')['ledger']
args=[build,pak,ledger]
trial=read(w/'candidate/ENTRY.json')
assert trial['artifacts']['console.log']['sha256']==read(w/'audio-a70/pins.json')['console']
chain=json.loads(execute('audio-a70/voice.py',*args))
negative=execute('audio-a70/test.py',*args)
assert negative.strip()==b'rejected 9'
assert chain['shots']==len(trial['route']['rounds'])==12 and chain['open_seq']==560
assert chain['seq_alias_tick_ms_completion'][2]==[543,9,187350,5784,193450]
assert all(x[-1] is not None for x in chain['seq_alias_tick_ms_completion'][:-1])
with zipfile.ZipFile(pak) as z:script=z.read('maps/training.gsc')
assert pin(script)['sha256']==read(w/'audio-a70/pins.json')['script']
assert b'if (level.started_run != true)' in script.splitlines()[310]
assert b'level.started_run = true' in script.splitlines()[343]
check=[]
for version,entry in [('e0662',read(prior_ev/'candidate/ENTRY.json')),('e0663',trial)]:
    path=runtime/(version+'-ordinary-candidate')/'profile/main/console.log'
    assert seal(path)==entry['artifacts']['console.log']
    lines=path.read_bytes().decode('latin1').splitlines()
    def capture(pat):return [(i,m)for i,l in enumerate(lines,1) if(m:=re.match(pat,l))]
    voices=capture(r'^\[voice start\] owner=223 tick=(\d+) seq=(\d+) alias=training_elder([12])$')
    assert [i for i,m in voices]==[v['line']for v in entry['voices']]
    assert voices[0][1][2]=='144' and voices[0][1][3]=='1'
    (line,m),=capture(r'^\[sound completion\] owner=223 tick=(\d+) seq=144 event=animscript facesound woken=1$')
    done=int(m[1])
    runners=capture(r'^\[runner course goal\] owner=(\d+)/1 tick=(\d+) serial=\d+ step=1 ')
    first=min(int(m[2])for _,m in runners)
    assert (first<done)==(len(voices)==1)
    if len(voices)==2:assert int(voices[1][1][1])==done and voices[1][0]>line
    check.append(dict(experiment=version,first_step=first,completion=done,request_count=len(voices),gap=first-done))
assert [d['gap']for d in check]==[800,-800]
write(w/'DIALOGUE.json',dict(A67=a67,A70=a70,negative=9,control_ledger=seal(ledger),script=pin(script),
     evidence=chain,runner_observation=check,matching_branch=True,vm_resume_directly_observed=False,
     audio_at_device_verified=False,same_duration_claim=False,last_alias_complete=False))
print(check,chain)

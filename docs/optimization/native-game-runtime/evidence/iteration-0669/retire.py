from pathlib import Path
import sys, hashlib, subprocess, json, os, re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0658/baseline'
pristine=base/'profile-src'
last=w.parent/'iteration-0663'
where=Path(__file__).resolve().parent
active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
historical='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
proof_src='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
stage=w/'compile-game'
gfields=w/'game-fields'
kit=w/'kit'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)

def scan(folder):return {p.relative_to(folder).as_posix():seal(p) for p in folder.rglob('*') if p.is_file()}
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
current=historic(668,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==current['src_tree'] and current['integrated']
assert tools==rev(parent+':tools')==current['tools_tree']==rev(historical+':tools')
assert current['game']['sha256']=='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
pair=w.parent/'iteration-0605'
paired=pair/'paired-replay'
portable=pair/'portable'
old='41c79ea146271f636cc721438353ee5218b1eb59'
plan=historic(605,'plan.json')
assert plan['basis']==old and hashbytes(lf((portable/'plan.json').read_bytes()))=='f843f070e9320efd91f94db55219e372ad45f4f4717e8fef478a41f6964f514b'
assert plan==read(portable/'plan.json')
p0=w/'p0'
gate=ev/'iteration-0337/campaign-entry.patch'
def batch(ref,paths=None,selected=None):
    rows={}
    for line in git('ls-tree','-rz',ref,'--',*(paths or ['src','tools','main/training_player.cfg','main/ui/menudef.h','packaging/windows','Build-Windows.cmd'])).split(b'\0')[:-1]:
        meta,name=line.split(b'\t',1)
        name=name.decode()
        if selected is None or name.startswith('src/') or name in selected:
            mode,tp,key=meta.split()
            assert mode in (b'100644',b'100755') and tp==b'blob'
            rows[name]=key
    import io
    ds=io.BytesIO(subprocess.check_output(['git','cat-file','--batch'],input=b''.join(k+b'\n'for k in rows.values())))
    blobs={}
    for name,key in rows.items():
        k,kind,n=ds.readline().rstrip().split()
        assert k==key and kind==b'blob'
        z=ds.read(int(n))
        assert ds.read(1)==b'\n' and blob(z)==key.decode()
        blobs[name]=lf(z)
    assert not ds.read()
    return blobs
def pins(data):return {k:pin(v) for k,v in data.items()}
def changes(a,b):
    return sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
check_base()
assert where==w
motion='a2ab449c63908bfdd93c054c50cc0f0da1888a89'
m75='a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2'
m80='4aec0648421e9a53b4d8fadb12a24e18a05fbe58'
prior=historic(605,'REBUILT.json')
prefix='src/game/gsc_host/g_cod1_actor_'
registry=prefix+'registry.inc'
observe=prefix+'observation.inc'
c=read(p0/'COMPATIBILITY.json')
def pairtext(k):
    z=(paired/k).read_bytes()
    assert pin(z)==c['changes'][k]['candidate']
    return z.decode()
def currenttext(k):
    z=git('show',parent+':'+k)
    assert pin(z)==c['changes'][k]['head'] and z==lf(Path(k).read_bytes())
    return z.decode()
def replace(data,old,new):
    assert old and data.count(old)==1,old
    return data.replace(old,new)
reg=currenttext(registry)
obs=currenttext(observe)
reg2=pairtext(registry)
obs2=pairtext(observe)
def source_for(data):
    return data[data.index('typedef struct {\n    uint32_t since;\n    GscEntityRef source;'):data.index('} Cod1ActorSuppressionPlane;')+len('} Cod1ActorSuppressionPlane;')]
types='typedef struct { uint64_t serial;GscEntityRef owner; } Cod1ObservationTarget;'
reg=replace(reg,types,types+'\n'+source_for(reg2))
fields='    cod1ActorLocalDefaults_t defaults;'
reg=replace(reg,fields,fields+'\n    Cod1ActorSuppressionPlane suppressionPlanes[4];')
field='    int32_t nativeEnemyDeadline38;'
extra='    /* Sentient +3C. One reference per owner, cleared on retirement. */\n    uint32_t nativeAttackers3c;'
assert extra in reg2
reg=replace(reg,field,field+'\n'+extra)
signed=obs2[obs2.index('static int32_t ActorThreatSigned('):obs2.index('\n}',obs2.index('static int32_t ActorThreatSigned('))+3]
timer=obs2[obs2.index('static int ActorThreatTimer('):obs2.index('/* 72F60 unlinks')]
release=lf((w/'threat_release.inc').read_bytes()).decode()
fn=signed+timer+release
before='static void ActorRetireSentient( uint32_t index ) {'
reg=replace(reg,before,fn+before)
reg2=replace(reg2,'static void ActorThreatRelease(cod1SentientRecord_t*,cod1SentientRecord_t*);\n',fn)
reg2=replace(reg2,'        ActorThreatRelease(s,other);\n','')
oldbody="        if(other->kind==COD1_ACTOR_LEASE_ACTOR && other->actorIndex<COD1_ACTOR_CAPACITY){\n            cod1ActorRecord_t *observer=cod1Actors+other->actorIndex;\n            observer->observations.row[index].word[0]=0;\n            memset(observer->observationTargets+index,0,sizeof(observer->observationTargets[index]));\n        }"
newbody='        ActorThreatRelease(s, other, i, index);'
reg=replace(reg,oldbody,newbody)
reg2=replace(reg2,oldbody,newbody)
start=obs2.index('/* 72F60 unlinks')
end=obs2.index('/* Only a fresh observer is admitted.',start)
former=obs2[start:end]
obs2=replace(replace(replace(obs2,former,''),signed,''),timer,'')
def comments(data):
    return data.replace("/* Native row provenance is separate from the 0x40 bytes. If a target slot is\n * reused, preserve its historical row and refuse until native4D9D0/reuse\n * clearing is implemented. Neither zeroing nor silently rebinding stale\n * history is justified by the current source contract. */",'/* Retirement clears the binding and the first word of the native row.\n * Reject any surviving mismatched binding here, without reassigning it or\n * discarding the historical tail of the row. */').replace('General inactive/reused\n     * target reconciliation4D9D0 and unowned restore/history remain OPEN.',"Unowned restore data and\n     * inactive targets still require an explicit current binding.")
obs,obs2=map(comments,(obs,obs2))
assert re.sub(r'/\*.*?\*/','',obs,flags=re.S)==re.sub(r'/\*.*?\*/','',currenttext(observe),flags=re.S)
kernel=reg[reg.index(signed):reg.index('static void ActorRetireActor(')]
assert kernel==reg2[reg2.index(signed):reg2.index('static int ActorMapTreeReserve(')]
for paths,scope in [({registry:reg,observe:obs},'ordinary-src'),({registry:reg2,observe:obs2},'p0-retire')]:
    for k,data in paths.items():
        assert data.endswith('\n') and not re.search(r'^(<<<<<<<|>>>>>>>|=======)',data,re.M)
        assert not any(line.rstrip()!=line for line in release.splitlines())
        put(w/scope/k,data.encode())
for sha,ident in [(m75,75),(m80,80)]:
    git('merge-base','--is-ancestor',sha,motion)
    pre='docs/coordination/work/motion-m%d/'%ident
    for name in (['README.md','receipt.json','fixture.c','prepare.py'] if ident==75 else ['README.md']):
        raw=git('show',sha+':'+pre+name)
        assert raw==git('show',motion+':'+pre+name)
        put(w/f'm{ident}'/name,raw)
prior=read(w/'m75/receipt.json')
assert hashbytes((w/'m75/fixture.c').read_bytes())==prior['fragments']['fixture.c']
assert prior['compiler_rc']==prior['test_rc']==0
assert prior['executable'].startswith('ba2214e2')
assert 'bee07cef' in (w/'m80/README.md').read_text('utf-8')
record=dict(experiment='E0671',parent=parent,motion=motion,M75=m75,M80=m80,base=active,reference='e78edc6ccea414e986c9bced12bdbcd97fad24bf',lines=[96,98,100,102,108,118,120],scope='typed links at retirement, distinct from expiry; no AI target setter or mission rule',kernel=pin(kernel.encode()),previous_release=pin(former.encode()),current=scan(w/'ordinary-src'),paired=scan(w/'p0-retire'),worker=scan(w/'m75'))
write(w/'D04.json',record)
print('D04 identical release',record['kernel'],'two ABI sets, M75',m75)

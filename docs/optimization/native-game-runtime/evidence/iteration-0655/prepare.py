"""Reconstruct the accepted five E0654 inputs, then add the isolated A30 and A34 observers."""
from pathlib import Path
import shutil,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0655')
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
root=w/'candidate-src'
parent=w.parent/'iteration-0652'
base=parent/'candidate-src'
control=w.parent/'iteration-0646/candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def grab(p):return json.loads(p.read_bytes())
def put(p,b):
    if __name__!='verify' and (not p.is_file() or p.read_bytes()!=b):p.write_bytes(b)
    assert p.read_bytes()==b,p
def sub(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a))
    return s.replace(a,b)
def prior(n,f):
    p=ev/f'iteration-{n:04d}'
    b=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==grab(p/'MANIFEST.json')['files'][f],f
    return json.loads(b)
host='src/game/gsc_host/'
source=prior(652,'pose-source.json')
first=prior(652,'source.json')
assert source==grab(parent/'pose-source.json') and first==grab(parent/'source.json')
key=host+'g_cod1_actor_map_sight_pose.inc'
assert set(first['changes'])-set(source['changes'])=={key}
before=scan(base)
assert aggregate(before)==first['after'] and len(before)==1999
before[key]=pin((control/key).read_bytes())
assert aggregate(before)==source['after'] and source['after']['sha256']=='8ada2bd6ea09dcffc0b5b733c68814fe219dd98aa215ea1c48cc2012dc804452'
accepted=prior(652,'applied.json')
assert set(source['changes'])==set(accepted['edits']) and not accepted['new']
for name,steps in accepted['edits'].items():
    s=read(control/name)
    for old,new in steps:s=sub(s,old,new)
    assert s==read(base/name) and before[name]==source['changes'][name]
def patch(a,b):
    x,y=a.splitlines(True),b.splitlines(True)
    rows=[]
    for op,i,j,p,q in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if op=='equal':continue
        rows.append([i,p,b''.join(x[i:j]).decode(),b''.join(y[p:q]).decode()])
    return dict(control=pin(a),candidate=pin(b),edits=rows)
def apply(d,data,reverse=False):
    a,b=('candidate','control') if reverse else ('control','candidate')
    assert pin(data)==d[a]
    lines=data.splitlines(True)
    step=0
    for i,p,t,u in d['edits']:
        if reverse:i,p,t,u=p,i,u,t
        assert p==i+step
        r=t.encode().splitlines(True)
        q=u.encode().splitlines(True)
        assert lines[p:p+len(r)]==r
        lines[p:p+len(r)]=q
        step+=len(q)-len(r)
    result=b''.join(lines)
    assert pin(result)==d[b]
    return result
import difflib,runpy,zipfile,subprocess,sys
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def canon(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
transfer=grab(where/'TRANSFER.json')
for k in transfer['carried']:assert pin(lf(where/k))==transfer['git_lf'][k]
sha='120fda7db6cb24935fae22624730588bd2fb39e2'
carried=["audio-a34/stage.py","audio-a34/bridge.inc","audio-a34/recorder.inc","audio-a34/read34.py","audio-a34/pack.py","audio-a34/RESULT.json"]
plan=grab(where/'audio-a30/RESULT.json')
obs=plan['source']
bindings=plan['bindings']
cbase=w.parent/'iteration-0624/candidate-src'
ebase=w.parent/'iteration-0626/candidate-src'
common='src/qcommon/common.c'
engine=grab(where/'audio-a33/RESULT.json')['plan']
change=runpy.run_path(str(where/'audio-a33/prepare.py'))['delta']
def origin(side,k):
    if side=='game':
        assert k!=key and k in before and pin((base/k).read_bytes())==before[k]
        return lf(base/k)
    if side=='cgame':return lf(cbase/k)
    assert side=='engine' and k==common
    return lf(ebase/k)
if __name__!='verify':
    worker=Path(sys.argv[1]).resolve()
    work=worker/'build/worker'
    old=work/'a30/overlay01';new=work/'a34/overlay01'
    def git(*args):return subprocess.check_output(['git','-C',worker,*args])
    assert git('merge-base','--is-ancestor',sha,'HEAD')==git('merge-base','--is-ancestor',transfer['commit'],sha)==b''
    assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
    (w/'audio-a34').mkdir(exist_ok=True)
    for k in carried:
        row=git('show',sha+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
        assert row==lf(worker/'docs/coordination/work'/k)
        if k.endswith('.py'):compile(row,k,'exec')
        put(w/k,row)
    dst=runpy.run_path(str(w/'audio-a34/stage.py'))['apply'](old/'game',new,False)
    assert dst==grab(work/'a34/logs/stage.log')==grab(w/'audio-a34/RESULT.json')['source']
    put(w/'training34.pyz',(work/'a34/training34.pyz').read_bytes())
    allsteps={s:{}for s in ('game','cgame','engine','extra')}
    for name,value in obs.items():
        side,k=name.split('/',1)
        b=(old/name).read_bytes()
        assert pin(b)==value and b'\r' not in b,k
        allsteps[side][k]=patch(origin(side,k),b)
        if side=='game' and k in dst:allsteps['extra'][k]=patch(b,(new/k).read_bytes())
    e=origin('engine',common)
    allsteps['engine'][common]=patch(e,change(e))
    put(w/'DELTA.json',canon(allsteps))
meta34=grab(where/'audio-a34/RESULT.json')
assert pin((w/'training34.pyz').read_bytes())==meta34['reader'] and meta34['reader']['sha256']=='98195cafa453e947426141c51adb96c538eae4d72564046a198a5bc69568d4f0'
pins=grab(where/'audio-a32/sources.json')
with zipfile.ZipFile(w/'training34.pyz') as ar:
    assert len(ar.namelist())==7 and len(pins)==6
    for k,sha256 in pins.items():
        b=ar.read(Path(k).name)
        assert b==lf(where/k) and pin(b)['sha256']==sha256
    assert ar.read('__main__.py')==lf(where/'audio-a34/read34.py')
allsteps=grab(where/'DELTA.json')
assert {k:len(v)for k,v in allsteps.items()}==dict(game=17,cgame=4,engine=1,extra=4)
assert set(obs)=={s+'/'+k for s in ('game','cgame') for k in allsteps[s]}
assert set(allsteps['extra'])==set(meta34['source'])<=set(allsteps['game'])
assert set(allsteps['game'])==set().union(*bindings['game'].values())
assert {n:sorted(set(v)&set(allsteps['extra']))for n,v in bindings['game'].items()}==meta34['base_consumers']
computed={}
for side in ('game','cgame','engine','extra'):
    result=computed[side]={}
    for k,d in allsteps[side].items():
        raw=computed['game'][k]if side=='extra' else origin(side,k)
        b=apply(d,raw)
        assert b!=raw and apply(d,b,True)==raw and d==patch(raw,b),k
        if side=='extra':assert pin(b)==meta34['source'][k]
        elif side=='engine':assert pin(raw)==engine['original'] and b==change(raw)
        else:assert pin(b)==obs[side+'/'+k]
        result[k]=b
assert len(engine['inputs'])==16
for k,t in engine['inputs'].items():
    assert pin(computed['engine'][k] if k==common else lf(ebase/k))==t,k
client=bindings['cgame']
assert len(client)==100 and {k for k,t in client.items()if t['origin']=='overlay'}==set(computed['cgame'])
assert len([k for k,t in client.items() if t['origin'].startswith('tools/source-revisions/541a/')])==2
for k,t in client.items():
    path=t['origin']
    assert pin(computed['cgame'][k]if path=='overlay' else lf(cbase/path))==t['effective'],k
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
put(root/key,(control/key).read_bytes())
for k,b in {**computed['game'],**computed['extra']}.items():put(root/k,b)
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert changes=={k:pin(b)for k,b in {**computed['game'],**computed['extra']}.items()} and set(before)==set(after)
revision_headers=source['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
meta=dict(before=source['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers,
    reverse=len(changes),edits={s:sum(len(d['edits'])for d in m.values())for s,m in allsteps.items()},
    additional=dict(commit=sha,git_lf={k:pin(lf(where/k))for k in carried},reader=meta34['reader']))
put(w/'source.json',canon(meta))
print('reversible',len(changes),meta['edits'],aggregate(after))

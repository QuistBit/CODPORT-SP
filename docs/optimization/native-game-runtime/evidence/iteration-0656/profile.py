"""Confirm A40 with the preserved A38 receipts and apply only the diagnostic changes. No game or build in this step."""
from pathlib import Path
import json,sys,hashlib,subprocess,zipfile,runpy,shutil
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0656')
where=Path(__file__).parent
base=w/'candidate-src'
dest=w/'profile-src'
def grab(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def sha(p):return pin(p.read_bytes())['sha256']
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def norm(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
def provide(p,b):
    if not p.exists() and __name__!='verify':
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
carried=["audio-a40/stage.py","audio-a40/ledger.inc","audio-a40/pack.py","audio-a40/check.py","audio-a40/prepare.py","audio-a40/probe.c","audio-a40/probe.cmd","audio-a40/verify40.py","audio-a40/SOURCE.json","audio-a40/RESULT.json"]
commit='3ebf4100538b965ca09c087d9132814f01ef89a2'
if __name__!='verify':
    root=Path(sys.argv[1]).resolve();remote=root/'docs/coordination/work'
    worker=root/'build/worker';case=worker/'a40'
    def git(*args):return subprocess.check_output(['git','-C',root,*args])
    assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
    assert git('merge-base','--is-ancestor',commit,'HEAD')==git('merge-base','--is-ancestor',grab(w/'TRANSFER.json')['commits']['A39'],commit)==b''
    for k in carried:
        b=git('show',commit+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
        assert b==lf(remote/k)
        provide(w/k,b)
    cp=case/'CHECKPOINT.json'
    assert sha(cp)=='eb3b84c181e6bb5e0d94860b167544027fd17a0642c7f0df292ddfb1fb0b1fcb' and grab(cp)['head_sha']==commit
    provide(w/'profile40.pyz',(case/'profile40.pyz').read_bytes())
    logs=case/'logs'
    result=grab(w/'audio-a40/RESULT.json')
    assert result['metrics']==grab(logs/'check2.log') and result['overlay']==grab(logs/'stage.log')
    assert result['modes']==grab(logs/'codes.json') and all(x==0 for x in result['modes'].values())
    assert result['local_executable']['sha256']==sha(case/'set01/driver.exe')
    checks=[w/'profile39-v2.pyz',worker/'a38/synthetic.txt',worker/'a38/logs/accept.log',base/'src/qcommon/cod1_anim_profile31.h']
    assert [dict(name=p.name,sha256=sha(p))for p in checks]==result['inputs']
    for row in result['overlay']:assert sha(case/'overlay01'/row['path'])==row['output']
    provide(w/'ACCOUNT.json',norm(dict(commit=commit,checkpoint=pin(cp.read_bytes()),drivers={k:pin(lf(w/k))for k in carried})))
account=grab(where/'ACCOUNT.json')
assert account['commit']==commit and account['drivers']=={k:pin(lf(where/k))for k in carried}
result=grab(where/'audio-a40/RESULT.json')
assert not result['live'] and result['metrics']['negative']==212 and result['metrics']['synthetic']
assert result['commands']==dict(stage=0,prepare=0,pack=0,check2=0,gate=0,noledger=2)
assert sha(w/'profile40.pyz')==result['archive']['sha256']=='0a693e5632c14724ec9072e5fba43d7bfde92c13de82f6925004d5ef82baa929'
with zipfile.ZipFile(w/'profile39-v2.pyz') as raw,zipfile.ZipFile(w/'profile40.pyz') as z:
    expected={k:raw.read(k) for k in raw.namelist()}
    expected['profile39.py']=expected.pop('__main__.py')
    expected['__main__.py']=lf(where/'audio-a40/verify40.py')
    assert z.namelist()==sorted(expected) and all(z.read(k)==b for k,b in expected.items())
v=runpy.run_path(str(where/'prepare.py'),run_name='verify')
assert v['meta']['after']['sha256']=='2638313ddd30b3c00ec50930bbf3b9ad8e4618a8c76a30dd50b1becf56a5ec23'
before=v['before'];aggregate=v['aggregate']
stage=runpy.run_path(str(where/'audio-a40/stage.py'),run_name='verify')
pins=grab(where/'audio-a40/SOURCE.json')
if not dest.exists() and __name__!='verify':shutil.copytree(base,dest)
deltas={}
assert len(result['overlay'])==5
for row,f in zip(result['overlay'],('main','frame','anim','phase','entity')):
    k=row['path'];data=(base/k).read_bytes()
    assert pin(data)['sha256']==row['input']==pins[Path(k).name]
    eol=b'\r\n' if b'\r\n'in data else b'\n'
    value=stage[f](lf(base/k).decode()).encode().replace(b'\n',eol)
    assert pin(value)['sha256']==row['output']
    assert (dest/k).read_bytes() in (data,value)
    if __name__!='verify' and (dest/k).read_bytes()==data:(dest/k).write_bytes(value)
    assert (dest/k).read_bytes()==value
    original=(w.parent/'iteration-0655/candidate-src'/k).read_bytes()
    assert pin(original)==before[k]
    d=v['patch'](original,value)
    assert v['apply'](d,original)==value and v['apply'](d,value,True)==original
    deltas[k]=d
after=v['scan'](dest)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert len(after)==1999 and set(before)==set(after) and set(changes)==set(deltas)
assert all((dest/k).read_bytes()==(base/k).read_bytes() for k in v['meta']['revision_headers'])
meta=dict(v['meta'],after=aggregate(after),changes=changes,reverse=5,profile=commit,
  edits={k:len(d['edits'])for k,d in deltas.items()},intermediate=v['meta']['after'])
provide(w/'PROFILE_DELTA.json',norm(deltas))
provide(w/'profile-source.json',norm(meta))
print('profile + words',meta['after'],len(deltas),result['metrics']['negative'])

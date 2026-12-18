from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair
check_base()
meta,before=confirmed()
abi=w.parent/'iteration-0624'
earlier=previous(624,'REBUILT.json')
assert earlier==read(abi/'REBUILT.json')
game=read(w/'GAME.json')
src=read(w/'source.json')
assert game['source']==src and game['experiment']=='E0664'
assert game['local_inputs']==1116 and game['linked_old_objects']==50 and len(game['compiled'])==10
assert src['before']==meta['after'] and game['revision_aware_inputs']==aggregate(read(w/'game-inputs.json'))
assert game['revision_aware_inputs']==read(w/'motion-m84/receipt.json')['expected_game_if_only_inline_removed']
assert game['exports']==['dllEntry','vmMain']
assert game['reused']==aggregate(read(w/'reused.json'))
record=read(w/'TRANSFER.json')
assert record['production_src_tree']==active and record['parent']==parent
assert record['question']==pin(lf((w/'QUESTION.txt').read_bytes()))
peer=w.parent/'iteration-0647'
files={'qagamex86.dll':w/'game-fields/bin/qagamex86.dll','WolfSP.exe':base/'audio/bin/WolfSP.exe'}
for k in ('cgamex86.dll','uix86.dll'):files[k]=peer/'audio/bin'/k
artifacts={k:seal(f)for k,f in files.items()}
assert {k for k,h in before['artifacts'].items()if artifacts[k]!=h}=={'qagamex86.dll'}
assert artifacts['qagamex86.dll']==game['dll']
assert artifacts['cgamex86.dll']['sha256']=='3c03ef43ee9bd627fcde9b460265e5ac9eae3d32be2020f28af3ef120a6939a0'
assert artifacts['WolfSP.exe']==before['engine']['engine']
original=base/'game-fields/bin/cgamex86.dll'
assert seal(original)==before['game']['artifacts'][original.name]
tests={}
for label,driver,extra in [('GAME','abi.exe',[]),('PAIR','pair.exe',[original]),('OBSERVER','pair.exe',[files['cgamex86.dll']])]:
    key='PAIR' if label=='OBSERVER'else label
    report=earlier['tests'][key]
    assert seal(abi/driver)==report['driver']
    target=w/f'ABI_{label}.txt'
    args=[abi/driver,files['qagamex86.dll'],*extra]
    task=dict(driver=seal(abi/driver),modules=[seal(k) for k in args[1:]],result=report['stdout'])
    leaf=w/f'probe-{label}.json'
    if leaf.exists():
        r=read(leaf)
        assert r['inputs']==task and r['exit_code']==0 and r['output']==seal(target)
    else:
        p=subprocess.run(args,cwd=w,capture_output=True,timeout=60)
        assert p.returncode==0 and not p.stderr,(p.stdout[-140:],p.stderr[-140:])
        put(target,p.stdout)
        r=dict(inputs=task,exit_code=p.returncode,output=pin(p.stdout))
        write(leaf,r)
    text=target.read_bytes().strip()
    assert text==report['stdout'].encode()==(base/target.name).read_bytes().strip()
    print(label,text,flush=True)
    tests[label]=r
assert tests['OBSERVER']['output']==tests['PAIR']['output']==before['observer_abi']
r=dict(experiment='E0664',trial='e0664-first-contact',parent=parent,production_src_tree=active,source=meta,observed_source=src,
    candidate=src['after']['sha256'],previous=src['before']['sha256'],game_iteration=w.name,observer_iteration=peer.name,
    artifacts=artifacts,game=game,engine=before['engine'],engine_iteration=base.name,abi=[86,61],protocol=61,tests=tests,
    observer_abi=tests['OBSERVER']['output'],plain_game_loops=before['plain_game_loops'],
    transfer=seal(w/'TRANSFER.json'),live_question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())))
for k,h in r['plain_game_loops'].items():assert seal(pristine/k)==h==read(w/'game-inputs.json')[k]
assert r['candidate'] in (w/'LIVE_QUESTION.txt').read_text() and game['dll']['sha256']in (w/'LIVE_QUESTION.txt').read_text()
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
runpy.run_path(str(w/'live.py'),run_name='review')
print('E0664 ABI and source pins',r['candidate'],game['dll'])

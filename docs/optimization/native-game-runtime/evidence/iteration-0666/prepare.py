from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0666'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='6f6fb90292e7eacb4079e243cd036807c41bdff9'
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


active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
branch='optimization/native-game-runtime'
d=ev.parent
opt=d.parent
team=root/'docs/coordination'
def check_base():
    assert rev('HEAD')==rev('origin/'+branch)==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==branch.encode()
    assert not git('status','--porcelain')
def save(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)

prev=w.parent/'iteration-0664'
accepted=w.parent/'iteration-0665'
prior_ev=ev/'iteration-0664'
retained=w.parent/'iteration-0659'
previous14=w.parent/'iteration-0661'
paths=["src/game/gsc_host/g_cod1_actor_named_notify.inc","src/game/gsc_host/g_cod1_actor_scripted_record.inc"]
worker='d39b4e3f63994ce9f53b203e0d6c0e4e2913d982'
expected_src='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
prior=previous(664,'BUILD_INPUTS.json')
assert active==prior['src_tree'] and tools==prior['tools_tree']
assert prior['game']==previous(665,'BUILD_INPUTS.json')['game']
where=Path(__file__).resolve().parent
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')

def tree_for(path,changes):
    """Replace only the selected leaf identifiers, preserving parent tree mode and order."""
    tree=git('cat-file','tree',parent+':'+path)
    parent_files={k:v for k,v in changes.items()if k.startswith(path+'/')}
    assert parent_files
    children=sorted({path+'/'+k[len(path)+1:].split('/',1)[0]for k in parent_files})
    for k in children:
        new=changes[k]['new_blob']if k in changes else tree_for(k,changes)
        old=rev(parent+':'+k)
        tail=('/'+k).split('/')[-1].encode()+b'\0'
        target=tail+bytes.fromhex(old)
        assert tree.count(target)==1,k
        tree=tree.replace(target,tail+bytes.fromhex(new))
    return hashlib.sha1(b'tree '+str(len(tree)).encode()+b'\0'+tree).hexdigest()


import runpy
check_base()
proofs={}
for k in ['make.py','clear.patch']:
    name='docs/coordination/work/x86/'+k
    raw=git('show',worker+':'+name)
    assert b'\r'not in raw and rev(worker+':'+name)==blob(raw)
    proofs[k]=pin(raw)
    put(w/'x86'/k,raw)
x=runpy.run_path(str(w/'x86/make.py'))
before,new,delta=x['build']()
assert delta==(w/'x86/clear.patch').read_bytes() and pin(delta)['sha256']=='ca38d8d21e32fd768c9578411be099e8a0ffa11515c0bcc3f2f82a3bddf40318'
assert set(before)==set(new)==set(paths)
old={k:v.encode() for k,v in before.items()}
contents={k:v.encode() for k,v in new.items()}
for k,v in old.items():
    assert v==git('show',parent+':'+k)==lf((root/k).read_bytes())
    assert v.replace(b'\n',b'\r\n')==(root/k).read_bytes()
for k in [x['EVIDENCE']+'clear.inc','tools/tests/run_xanim_closure_test.py']:
    assert git('show',parent+':'+k)==git('show',x['BASE']+':'+k)
    proofs[k]=pin(git('show',parent+':'+k))
out=subprocess.run(['git','apply','--cached','--check','--whitespace=error','-'],input=delta,capture_output=True)
print('apply check',out.returncode,out.stderr[:140])
assert out.returncode==0
files={}
after={}
for k in paths:
    b=contents[k]
    assert b!=old[k] and lf(b)==b and b'\0' not in b
    after[k]=b
    put(w/'ordinary-src'/k,b)
    files[k]=dict(input=seal(root/k),canonical_before=pin(old[k]),result=pin(b),origin='ordinary-src/'+k,
                  old_blob=blob(old[k]),new_blob=blob(b))
source_tree=tree_for('src',files)
next_tools=tools
assert source_tree==expected_src!=active
inventory={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
assert aggregate(inventory)==prior['source_sha256'] and len(inventory)==1870
before=read(prev/'ordinary-inputs.json')['game']
assert aggregate(before)==prior['game_inputs'] and all(seal(root/k)==h for k,h in before.items())
game=dict(before)
for k in paths:
    assert inventory[k]==game[k]==files[k]['input']
    game[k]=inventory[k]=files[k]['result']
held=read(retained/'retained.json')
ledger=read(retained/'PRIOR.json')
target=read(root/'tools/windows-x86.json')['game']
aliases=read(root/'tools/windows-headers.json')
for k in ('objects','inputs','dependencies','external'):assert aggregate(held[k])==ledger[k]
assert len(game)==1011 and set(game)==set(held['inputs'])
changed={k for k in game if game[k]!=held['inputs'][k]}
cumulative=previous(664,'CHANGE.json')['cumulative_game']
assert changed==set(cumulative)|set(paths) and len(changed)==12
def consumers(delta):
    return {k for k,d in held['dependencies'].items()if delta.intersection(d['inputs'].values())}
assert sorted(consumers(changed))==previous(661,'BUILD_INPUTS.json')['consumers']
affected=sorted(consumers(set(paths)))
assert affected==['src/game/gsc_host/g_cod1_entity_host.c']
groups=[]
for n,g in enumerate(target['compile']):
    fileset={}
    sources=[k for k in g['sources']if k in affected]
    revs=aliases.get(g.get('headers'),{})
    for k in sources:
        d=held['dependencies'][k]
        assert d['group']==n and k in d['inputs']
        for original,which in d['inputs'].items():
            assert which==revs.get(original,original),(n,original,which)
            assert fileset.setdefault(original,which)==which
    stage={}
    for name,origin in fileset.items():
        b=after[origin]if origin in after else (root/origin).read_bytes()
        assert pin(b)==game[origin]
        stage[name]=pin(b)
        put(w/f'compile-{n}'/name,b)
    groups.append(dict(number=n,headers=g.get('headers'),sources=sources,origins=fileset,stage=stage))
assert [len(g['sources'])for g in groups]==[0,1,0]
assert [g['headers']for g in groups]==['609A',None,'713A']
assert sorted(k for g in groups for k in g['sources'])==affected
assert len(target['objects'])==60 and set(affected)<set(target['objects'])
record=dict(parent=parent,before=active,before_tools=tools,src_tree=source_tree,tools_tree=next_tools,
    source_sha256=aggregate(inventory),source_count=len(inventory),files=files,reviews=proofs,
    previous_game=prior['game'],game=aggregate(game),patch=pin(delta),groups=aggregate(groups),
    cumulative_game=sorted(changed),consumers=affected,reused=sorted(set(target['objects'])-set(affected)))
write(w/'ordinary-inputs.json',dict(groups=groups,game=game))
write(w/'CHANGE.json',record)
print('proposed src',source_tree,'source',record['source_sha256']['sha256'])
print('consumers',[(g['headers'],len(g['sources']),len(g['stage']))for g in groups],'reusable',len(record['reused']))

print('proposed tools',next_tools)

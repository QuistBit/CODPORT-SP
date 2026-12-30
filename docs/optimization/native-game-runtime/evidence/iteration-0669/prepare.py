from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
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


active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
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

prev=w.parent/'iteration-0666'
accepted=w.parent/'iteration-0668'
prior_ev=ev/'iteration-0666'
retained=w.parent/'iteration-0659'
previous14=w.parent/'iteration-0661'
paths=["src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_registry.inc"]
tests=["tools/tests/actor_retirement_links_test.c","tools/tests/run_actor_retirement_links_test.py"]
worker='a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2'
prior=previous(668,'BUILD_INPUTS.json')
assert active==prior['src_tree'] and tools==prior['tools_tree']
assert prior['game']==previous(666,'GAME.json')['dll']
where=Path(__file__).resolve().parent
if where==w:assert prior==read(accepted/'BUILD_INPUTS.json')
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


def tools_for(changes):
    tree=git('cat-file','tree',parent+':tools')
    prefix=b'40000 tests\0'
    sub=git('ls-tree','-z',parent+':tools/tests').split(b'\0')
    before={}
    for v in sub:
        if not v: continue
        header,name=v.split(b'\t',1)
        mode,kind,oid=header.split()
        assert name not in before
        before[name]=(mode.lstrip(b'0'),bytes.fromhex(oid.decode()))
    def serialize(data):
        order=sorted(data,key=lambda n:n+(b'/' if data[n][0]==b'40000' else b''))
        return b''.join(data[k][0]+b' '+k+b'\0'+data[k][1] for k in order)
    def tree_id(data):
        return hashlib.sha1(b'tree '+str(len(data)).encode()+b'\0'+data).digest()
    p=serialize(before)
    assert p==git('cat-file','tree',parent+':tools/tests')
    assert prefix+tree_id(p) in tree and tree_id(tree).hex()==tools
    after=dict(before)
    for k,item in changes.items():
        name=Path(k).name.encode()
        assert name not in before and k=='tools/tests/'+Path(k).name
        after[name]=(b'100644',bytes.fromhex(item['new_blob']))
    return tree_id(tree.replace(prefix+tree_id(p),prefix+tree_id(serialize(after)))).hex()

import difflib
check_base()
link=read(w/'D04.json')
assert link['base']==active and link['parent']==parent and link['M75']==worker
assert set(link['current'])==set(link['paired'])==set(paths)
proofs={k:seal(w/k)for k in ('D04.json','GAME_LINKED.json','candidate/ENTRY.json','DIRECT_ENTRY.json')}
proof=read(w/'candidate/ENTRY.json')
assert proof['clean_handover'] and proof['whole_training'] and proof['pathfinder_gsc']
assert proof['subject']==read(w/'GAME_LINKED.json')['result']
assert proof['pathfinder']['snapshots']==384 and proof['pathfinder']['natural_transition']
for name in ['m75-plain','m75-asan']:
    p=w/'ordinary-src/build'/name/'verified.json'
    result=read(p)
    assert bool(result['asan'])==(name=='m75-asan')
    proofs[name]=seal(p)
files,added,after={},{},{}
delta=b''
for k in paths+tests:
    b=(w/'ordinary-src'/k).read_bytes()
    assert b and lf(b)==b and b'\0' not in b
    item=dict(origin='ordinary-src/'+k,result=pin(b),new_blob=blob(b))
    if k in paths:
        old=git('show',parent+':'+k)
        assert old==lf((root/k).read_bytes()) and b!=old and pin(b)==link['current'][k]
        files[k]=dict(**item,input=seal(root/k),canonical_before=pin(old),old_blob=blob(old))
        after[k]=b
        start='a/'+k
    else:
        assert not (root/k).exists() and not git('ls-files','--',k)
        old=b''
        added[k]=item
        start='/dev/null'
    delta+=('diff --git a/'+k+' b/'+k+'\n').encode()
    if not old:delta+=b'new file mode 100644\n'
    delta+=b''.join(difflib.diff_bytes(difflib.unified_diff,old.splitlines(True),b.splitlines(True),fromfile=start.encode(),tofile=('b/'+k).encode()))
out=subprocess.run(['git','apply','--cached','--check','--whitespace=error','-'],input=delta,capture_output=True)
print('apply check',out.returncode,out.stderr[:350])
assert out.returncode==0
put(w/'D04.patch',delta)
source_tree=tree_for('src',files)
next_tools=tools_for(added)
assert source_tree!=active and next_tools!=tools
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
cumulative=previous(666,'CHANGE.json')['cumulative_game']
assert changed==set(cumulative)|set(paths) and len(changed)==14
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
    source_sha256=aggregate(inventory),source_count=len(inventory),files=files,added=added,reviews=proofs,
    previous_game=prior['game'],game=aggregate(game),patch=pin(delta),groups=aggregate(groups),
    cumulative_game=sorted(changed),consumers=affected,reused=sorted(set(target['objects'])-set(affected)))
write(w/'ordinary-inputs.json',dict(groups=groups,game=game))
write(w/'CHANGE.json',record)
print('proposed src',source_tree,'source',record['source_sha256']['sha256'])
print('consumers',[(g['headers'],len(g['sources']),len(g['stage']))for g in groups],'reusable',len(record['reused']))

print('proposed tools',next_tools)

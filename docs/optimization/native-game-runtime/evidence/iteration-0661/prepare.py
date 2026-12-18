"""E0663. Project E0336 once over the approved ordinary command tree."""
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

def patch(text,contents,offsets):
    lines=text.splitlines(keepends=True)
    ops=[]
    i=0
    while i<len(lines):
        assert lines[i].startswith('--- a/'),lines[i]
        key=lines[i][6:].rstrip()
        assert key in contents and lines[i+1].rstrip()=='+++ b/'+key
        i+=2
        old=contents[key].decode('utf-8').splitlines(keepends=True)
        result=[]
        prior=0
        while i<len(lines)and lines[i].startswith('@@'):
            m=re.fullmatch(r'@@ -(\d+),(\d+) \+(\d+),(\d+) @@.*',lines[i].rstrip())
            assert m
            before,nb,after,na=map(int,m.groups())
            i+=1
            prev=[];post=[]
            while i<len(lines)and not lines[i].startswith(('@@','--- a/')):
                q=lines[i]
                assert q[0]in ' +-',repr(q)
                if q[0]in ' -':prev.append(q[1:])
                if q[0]in ' +':post.append(q[1:])
                i+=1
            assert len(prev)==nb and len(post)==na
            offset=offsets.get(key,0)
            first=before+offset-1
            assert first>=prior and old[first:first+nb]==prev,(key,before)
            result.extend(old[prior:first])
            assert len(result)==after+offset-1
            result.extend(post)
            prior=first+nb
            ops.append(dict(file=key,original=before,effective=first+1,before=nb,after=na))
        result.extend(old[prior:])
        contents[key]=''.join(result).encode()
    return ops

check_base()
import runpy
assert prior['experiment']=='E0662' and prior['src_tree']==active and prior['tools_tree']==tools
assert prior['failure']['tick']==199950 and prior['failure']['phase']==6 and not prior['whole_training']
assert prior['game']==seal(prev/'ordinary/bin/qagamex86.dll')
assert pin(lf((prior_ev/'BUILD_INPUTS.json').read_bytes()))==read(prior_ev/'MANIFEST.json')['files']['BUILD_INPUTS.json']
old=json.loads(historical_bytes('COURSE_RETIREMENT.json'))
delta=historical_bytes('course-retirement.patch')
assert pin(delta)['sha256']==old['unapplied_patch_sha256']=='bcbb9a81b0a0dfc698b00e9a33965dcd8a86ff8fd14e3bcd6d193a0c18be9810'
paths=["src/game/g_cod1_entity_host.h","src/game/gsc_host/g_cod1_actor_delete_receipts.inc","src/game/gsc_host/g_cod1_native_thread_frame.inc","src/game/gsc_host/g_cod1_training_turret_host.inc","src/game/gsc_host/g_cod1_turret_host.inc"]
contents={k:lf((root/k).read_bytes())for k in paths}
assert all(blob(v)==rev(parent+':'+k)for k,v in contents.items())
steps=patch(delta.decode(),contents,{})
assert len(steps)==9 and set(s['file']for s in steps)==set(paths)
historical_bytes('build_course_retirement.py')
builder=runpy.run_path(str(historical/'build_course_retirement.py'))
assert {k:v.encode() for k,v in builder['all_sources']().items()}==contents
files={}
after={}
for k in paths:
    original_bytes=(root/k).read_bytes()
    b=contents[k]
    if b'\r\n' in original_bytes:
        assert original_bytes==lf(original_bytes).replace(b'\n',b'\r\n')
        b=b.replace(b'\n',b'\r\n')
    assert b!=original_bytes and lf(b)==contents[k]
    after[k]=b
    put(w/'ordinary-src'/k,b)
    files[k]=dict(input=pin(original_bytes),result=pin(b),origin='ordinary-src/'+k,
                  old_blob=blob(lf(original_bytes)),new_blob=blob(contents[k]))
assert tree_for('src',files)==source_tree
inventory={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
assert aggregate(inventory)==prior['source_sha256'] and len(inventory)==1870
before=read(prev/'ordinary-inputs.json')['game']
assert aggregate(before)==prior['game_inputs'] and all(seal(root/k)==h for k,h in before.items())
game=dict(before)
for k,v in files.items():
    assert inventory[k]==game[k]==v['input']
    game[k]=inventory[k]=v['result']
held=read(retained/'retained.json')
ledger=read(retained/'PRIOR.json')
target=read(root/'tools/windows-x86.json')['game']
aliases=read(root/'tools/windows-headers.json')
for k in ('objects','inputs','dependencies','external'):assert aggregate(held[k])==ledger[k]
assert len(game)==1011 and set(game)==set(held['inputs'])
changed={k for k in game if game[k]!=held['inputs'][k]}
cumulative=read(prior_ev/'CHANGE.json')['cumulative_game']
assert changed==set(paths)|set(cumulative) and len(changed)==10
def consumers(delta):
    return {k for k,d in held['dependencies'].items()if delta.intersection(d['inputs'].values())}
assert consumers(set(paths))==consumers(changed)
affected=sorted(consumers(changed))
assert len(affected)==14 and host in affected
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
assert [len(g['sources'])for g in groups]==[10,3,1]
assert [g['headers']for g in groups]==['609A',None,'713A']
assert sorted(k for g in groups for k in g['sources'])==affected
assert len(target['objects'])==60 and set(affected)<set(target['objects'])
record=dict(parent=parent,before=active,before_tools=tools,src_tree=source_tree,tools_tree=tools,
    source_sha256=aggregate(inventory),source_count=len(inventory),files=files,hunks=steps,
    previous_game=prior['game'],game=aggregate(game),patch=pin(delta),groups=aggregate(groups),
    cumulative_game=sorted(changed),consumers=affected,reused=sorted(set(target['objects'])-set(affected)))
write(w/'ordinary-inputs.json',dict(groups=groups,game=game))
write(w/'CHANGE.json',record)
print('proposed src',source_tree,'source',record['source_sha256']['sha256'])
print('consumers',[(g['headers'],len(g['sources']),len(g['stage']))for g in groups],'reusable',len(record['reused']))

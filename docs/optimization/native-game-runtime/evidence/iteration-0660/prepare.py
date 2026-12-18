from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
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

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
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
                if q=='\n':
                    assert key=='tools/tests/run_actor_setanim_transaction_test.py' and before==19 and i in (19,20)
                    q=' '+q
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
raw=read(w/'PATCHES.json')
workers=read(w/'WORKERS.json')
adapt=read(w/'x61/receipt.json')
previous=read(prev/'BUILD_INPUTS.json')
assert previous['src_tree']==active and previous['tools_tree']==tools
assert read(prior_ev/'BUILD_INPUTS.json')==previous
assert seal(prev/'ordinary/bin/qagamex86.dll')==previous['game']
def norm(loaded):return {k:pin(v)['sha256']for k,v in loaded.items()}
paths=sorted(set(adapt['ordinary'])|set(workers['x63']['changed']))
assert len(paths)==7 and len(adapt['ordinary'])==4
old={k:git('show',parent+':'+k)for k in paths}
assert all(lf((root/k).read_bytes())==old[k] for k in old)
edits=dict(old)
steps={}
for key,count,ref in [('E0333',6,adapt['ordinary']),('x61',3,adapt['result']),('x63',5,workers['x63']['changed'])]:
    steps[key]=patch(raw[key],edits,{aim:6} if key=='E0333' else {})
    assert len(steps[key])==count
    assert ref.items()<=norm(edits).items(),key
assert all(old[k]!=edits[k]for k in paths)
assert set(k for k in paths if k.startswith('src/'))==set(adapt['ordinary'])
assert weight not in paths
assert rev(parent+':'+weight)=='ae11250f01b391b60a9d87a8cf9215049349947e'
assert rev(parent+':'+aim)=='19598dd307e6a9b1d67d7be3c736a50992704749'
core='src/game/gsc_host/g_cod1_actor_generic_host.inc'
prone='src/game/gsc_host/g_cod1_actor_active_prone.inc'
imm='src/game/gsc_host/g_cod1_actor_immediate_host.inc'
assert edits[aim].startswith(old[aim].split(b'typedef struct')[0])
assert b'ActorAimFence,m,ActorAimApply,m,0)' in edits[aim]
assert b'ActorProneFence,m,ActorProneApply,&v,!frame)' in edits[prone]
assert b'ActorProneRun(input,NULL,' in edits[prone] and b'ActorProneRun(NULL,input,' in edits[prone]
assert b'ActorGenericMutate,&q,1)' in edits[imm]
assert b'kind=mutate==ActorGenericMutate?1:mutate==ActorFaceMutate?2:mutate==ActorScriptedMutate?3:0;' in edits[core]
assert b'mutate,user,user&&kind!=0)' in edits[core]
for token in [b'ActorPhaseCommandBegin(old,now,&phaseOwner)',b'ActorFaceClockSelected(lease.actorIndex)&&stage.tick!=now',b'ActorFaceFrameCanMutate(&stage,0,0)',b'ActorLookCommandPreservesNamed(old,&stage)',b'ActorXAnimCommitCommand(&command)']:
    assert edits[core].count(token)==old[core].count(token)>0,token
assert git('grep','-n','ActorGenericTransactionCore(','--','src').count(b'\n')==5
calls=[dict(path=k,lines=[n for n,line in enumerate(edits[k].splitlines(),1) if b'ActorGenericTransactionCore(' in line]) for k in sorted(adapt['ordinary'])]
assert sum(len(c['lines'])for c in calls)==5
concrete={}
for k in paths:
    b=(root/k).read_bytes()
    if b'\r\n' in b:
        assert b==old[k].replace(b'\n',b'\r\n'),k
        concrete[k]=edits[k].replace(b'\n',b'\r\n')
    else:
        assert b==old[k]
        concrete[k]=edits[k]
files={k:dict(origin='ordinary-src/'+k,input=seal(root/k),result=pin(concrete[k]),old_blob=blob(old[k]),new_blob=blob(edits[k]))for k in paths}
src_after=tree_for('src',files)
tools_after=tree_for('tools',files)
retained=read(prev/'retained.json')
before=read(prev/'ordinary-inputs.json')['game']
assert aggregate(before)==previous['game_inputs']
assert all(seal(root/k)==v for k,v in before.items())
game=dict(before)
for k in adapt['ordinary']:
    assert k in game
    game[k]=files[k]['result']
deps=retained['dependencies']
changed={k for k in game if game[k]!=retained['inputs'][k]}
assert changed==set(adapt['ordinary'])|{weight}
assert {k for k,v in deps.items()if changed.intersection(v['inputs'].values())}=={host}
assert changed<=set(deps[host]['inputs'].values())
assert len(game)==1011 and len(deps)==60
verified=read(w/'recovery/worker-receipts/inputs.json')
names=sorted(k.split('/x63/tree/',1)[1]for k in verified if '/x63/tree/'in k)
assert len(names)==workers['x63']['source_count']==495
assert set(paths)<=set(names)
assert all('..' not in Path(k).parts and (root/k).resolve(strict=True).is_relative_to(root) for k in names)
checkpoint={}
overlay={}
for k in names:
    b=concrete[k] if k in concrete else (root/k).read_bytes()
    checkpoint[k]=pin(lf(b))['sha256']
    overlay[k]=pin(b)
    put(w/'ordinary-src'/k,b)
assert pin(json.dumps(checkpoint,sort_keys=True).encode())['sha256']==workers['x63']['sources']
assert set(deps[host]['inputs'].values())<=set(names)
assert all(game[k]==overlay[k]for k in deps[host]['inputs'].values())
inventory={k:files[k]['result']if k in files else seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
assert len(inventory)==1870
before_src={k:files[k]['input']if k in files else h for k,h in inventory.items()}
assert aggregate(before_src)==previous['source_sha256']
write(w/'ordinary-inputs.json',dict(overlay=overlay,game=game))
write(w/'CHANGE.json',dict(parent=parent,before=active,before_tools=tools,src_tree=src_after,tools_tree=tools_after,
    source_sha256=aggregate(inventory),source_count=len(inventory),calls=calls,files=files,hunks=steps,
    stage=aggregate(overlay),previous_game=previous['game'],game=aggregate(game),staged_files=len(overlay),
    cumulative_game=sorted(changed),test_fixture=workers['x63']['sources'],consumer=host))
print('src',src_after,'tools',tools_after,'source',aggregate(inventory)['sha256'])
print('14 hunks, 7 paths, 495 canonical fixture inputs, 1011 GAME inputs, changed consumer',host)

from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0664'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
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


prev=w.parent/'iteration-0661'
retained=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0661'
cadence=w.parent/'iteration-0663'
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
paths=["src/game/gsc_host/g_cod1_native_thread_frame.inc","tools/tests/actor_read_phase_test.c","tools/tests/run_actor_pose_read_test.py"]
frame,ctest,ptest=paths
where=Path(__file__).resolve().parent
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
prior=previous(661,'BUILD_INPUTS.json')
assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools
import runpy,difflib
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


check_base()
metadata=read(w/'CENSUS.json')
paired=read(w/'PAIRED.json')
assert all(v['compiled']['exit_code']==v['ran']['exit_code']==0 for v in paired['comparisons'].values())
assert paired['original_runner']['available']
assert paired['base']==metadata['base']==active
for name,stamp in metadata['files'].items():assert seal(w/name)==stamp
m=runpy.run_path(str(w/'motion-m90/stage.py'))
old={k:git('show',parent+':'+k) for k in paths}
assert all((root/k).read_bytes()==v for k,v in old.items())
contents=m['m89']['candidate'](old[frame],old[ctest])
assert metadata['m89']==pin(contents[frame]) and metadata['test']==pin(contents[ctest])
contents[frame]=m['candidate'](contents[frame])
assert metadata['m90']==pin(contents[frame])
def once(src,a,b):
    assert src.count(a)==1,a
    return src.replace(a,b)
s=contents[ctest].decode()
s=once(s,'Session snapshot/view','Session timing/view')
s=once(s,'for(i=0;i<25;i++){','''CHECK(first.nativeStage==NATIVE_TRIGGERS&&first.epoch==epoch&&first.session==gscTestId);
 CHECK(!G_Cod1GscActorReadPhase(NULL));
 for(i=NATIVE_GOALS;i<=NATIVE_EXCLUSIVE;i++){
  reset();gscFrameCursor.nativeStage=(int)i;
  CHECK(G_Cod1GscActorReadPhase(&out));
  CHECK(out.nativeStage==(int)i&&out.generation==first.generation&&out.gameFrame==level.framenum);
  CHECK(out.instance==first.instance&&out.session==first.session&&out.epoch==first.epoch);
  CHECK(out.origin==first.origin&&out.now==first.now&&out.logical==first.logical&&out.previousTime==first.previousTime);
 }
 for(i=0;i<26;i++){''')
s=once(s,'case 24:gscFrameCursor.generation++;break;}','''case 24:gscFrameCursor.generation++;break;
   case 25:gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE+1;break;
  }''')
s=once(s,'puts("ACTOR_READ_PHASE_RESULT cases=27 rejected_output_unchanged=1 instance_identity=1");',r'''printf("ACTOR_READ_PHASE_RESULT cases=%d stages=%d rejected_output_unchanged=1 instance_identity=1\n",
  28+(NATIVE_EXCLUSIVE-NATIVE_TRIGGERS+1),NATIVE_EXCLUSIVE-NATIVE_TRIGGERS+1);''')
contents[ctest]=s.encode()
contents[ptest]=once(old[ptest],b'ACTOR_READ_PHASE_RESULT cases=27',b'ACTOR_READ_PHASE_RESULT cases=38 stages=10')
assert set(contents)==set(paths)

files={}
after={}
delta=b''.join(b''.join(difflib.diff_bytes(difflib.unified_diff,old[k].splitlines(True),contents[k].splitlines(True),
                 fromfile=('a/'+k).encode(),tofile=('b/'+k).encode()))for k in paths)
# Keep the patch private. The three Git files are the public source of truth.
put(w/'change.patch',delta)
for k in paths:
    b=contents[k]
    assert b!=old[k] and lf(b)==b and b'\0' not in b
    after[k]=b
    put(w/'ordinary-src'/k,b)
    files[k]=dict(input=pin(old[k]),result=pin(b),origin='ordinary-src/'+k,
                  old_blob=blob(old[k]),new_blob=blob(b))
source_tree=tree_for('src',files)
next_tools=tree_for('tools',files)
assert source_tree!=active and next_tools!=tools
inventory={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
assert aggregate(inventory)==prior['source_sha256'] and len(inventory)==1870
before=read(prev/'ordinary-inputs.json')['game']
assert aggregate(before)==prior['game_inputs'] and all(seal(root/k)==h for k,h in before.items())
game=dict(before)
assert inventory[frame]==game[frame]==files[frame]['input'] and {ctest,ptest}.isdisjoint(game)
game[frame]=inventory[frame]=files[frame]['result']
held=read(retained/'retained.json')
ledger=read(retained/'PRIOR.json')
target=read(root/'tools/windows-x86.json')['game']
aliases=read(root/'tools/windows-headers.json')
for k in ('objects','inputs','dependencies','external'):assert aggregate(held[k])==ledger[k]
assert len(game)==1011 and set(game)==set(held['inputs'])
changed={k for k in game if game[k]!=held['inputs'][k]}
cumulative=previous(661,'CHANGE.json')['cumulative_game']
assert changed==set(cumulative) and frame in changed and len(changed)==10
def consumers(delta):
    return {k for k,d in held['dependencies'].items()if delta.intersection(d['inputs'].values())}
assert sorted(consumers(changed))==prior['consumers']
affected=sorted(consumers(set(paths)))
assert affected==['src/game/gsc_host/g_cod1_gsc_test.c']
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
    source_sha256=aggregate(inventory),source_count=len(inventory),files=files,reviews=[seal(w/"CENSUS.json"),seal(w/"PAIRED.json")],
    previous_game=prior['game'],game=aggregate(game),patch=pin(delta),groups=aggregate(groups),
    cumulative_game=sorted(changed),consumers=affected,reused=sorted(set(target['objects'])-set(affected)))
write(w/'ordinary-inputs.json',dict(groups=groups,game=game))
write(w/'CHANGE.json',record)
print('proposed src',source_tree,'source',record['source_sha256']['sha256'])
print('consumers',[(g['headers'],len(g['sources']),len(g['stage']))for g in groups],'reusable',len(record['reused']))

print('proposed tools',next_tools)

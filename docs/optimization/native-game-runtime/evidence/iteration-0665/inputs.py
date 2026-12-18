from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0665'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='fec10e0ab8d566401efcc79c91af0cceeef19648'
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


prev=w.parent/'iteration-0664'
prior_ev=ev/'iteration-0664'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
game_hash='7917dfa1c225fb0d071ccf9ce3a00e03967b2b71fa69ad75e85907ff55399060'
where=Path(__file__).resolve().parent
trial='e0667-training-bound'
cg=w.parent/'iteration-0335/weapon-observer-cgame'
cgo=cg/'obj/cgame'
cgs=cg/'obj/inputs'
inc='src/cgame/cg_e0330_route.inc'
unit='src/cgame/cg_view.c'
definition='src/cgame/cgame.def'
old593=w.parent/'iteration-0593/observer/obj/inputs'
baseline=w.parent/'iteration-0596'
out=w/'guard'
source=out/'inputs'
folder=out/'obj'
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
prior=previous(664,'BUILD_INPUTS.json')
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools and prior['game']['sha256']==game_hash
assert prior['whole_training'] and not prior['clean_handover'] and prior['brief_replayed']==143

import runpy

assert __debug__
verified={}
files=read(where/'REVIEW_INPUTS.json')
assert {k:v['commit'] for k,v in files.items()}=={"motion-m95/check.py":"5b2e8b19c31d03d04385ef38e79972632411987b","motion-m95/README.md":"5b2e8b19c31d03d04385ef38e79972632411987b","motion-m96/prepare.py":"6e557b5a5a2ec47db268f75baaf59ca0bcf0a0c3","motion-m96/test.c":"6e557b5a5a2ec47db268f75baaf59ca0bcf0a0c3","motion-m96/README.md":"6e557b5a5a2ec47db268f75baaf59ca0bcf0a0c3","audio-a86/briefing.py":"c0651d3ae40f5f9e6ec969061237e95c8d357c9d","audio-a86/pins.json":"c0651d3ae40f5f9e6ec969061237e95c8d357c9d","audio-a86/test.py":"c0651d3ae40f5f9e6ec969061237e95c8d357c9d","audio-a86/README.md":"c0651d3ae40f5f9e6ec969061237e95c8d357c9d","motion-m83/audit.py":"d8e5dc564a1dae8ad12e57c86d6fcc5ffbe48fdd","motion-m91/progress.py":"8437bddd0d6bb1e189e7ec256a5782fd4bd5bae8","motion-m92/boundary.py":"c4e27c64a440cd0430403ee083886ebbec15f67b","audio-a83/reply.py":"972fd5d8e321056a7535145711ffb7d4731ff164","audio-a74/map.py":"595a9f9e51dfeaf1fb1e0b1e4f4a21c47d927309","audio-a67/audio.py":"b1d775b349833f890ed64ae9071652e1bf2fc20b","audio-a74/pins.json":"595a9f9e51dfeaf1fb1e0b1e4f4a21c47d927309","audio-a67/pins.json":"b1d775b349833f890ed64ae9071652e1bf2fc20b"}
if where==w:
    check_base()
for name,info in files.items():
    if where==w:
        key=info['commit']+':docs/coordination/work/'+name
        data=git('show',key)
        assert info['blob']==blob(data)==rev(key) and pin(data)==dict(bytes=info['bytes'],sha256=info['sha256'])
        put(w/name,data)
    data=lf((where/name).read_bytes())
    assert info==dict(blob=blob(data),commit=info['commit'],**pin(data))
    verified[name]=pin(data)
print("Review",len(verified),aggregate(verified))
def rsp(p,a):
    assert p.read_text('utf-16').strip()==subprocess.list2cmdline(a),p
def local(p,tree):
    d=read(p)['Data']
    names=set()
    sdk={}
    for path in [d['Source']]+d['Includes']:
        f=Path(path).resolve(strict=True)
        if f.is_relative_to(tree):names.add(f.relative_to(tree).as_posix().lower())
        else:
            assert 'microsoft visual studio' in path.lower() or 'windows kits' in path.lower(),path
            sdk[f.as_posix().lower()]=seal(f)
    return Path(d['Source']).relative_to(tree).as_posix().lower(),names,sdk
def recipe(group,tree,deps,names):
    flags=['/I'+str(tree/f[2:]) if f.startswith('/I') else f for f in group['flags']]
    return flags+['/MP2','/sourceDependencies',str(deps)]+[str(tree/k) for k in names]
target=read(root/'tools/windows-x86.json')['cgame']
aliases=read(root/'tools/windows-headers.json')
def link(objects,out):
    a=[]
    for val in target['link']:
        if val=='@objects':a.extend(str(objects[k]) for k in target['objects'])
        elif val.startswith('/DEF:'):a.append('/DEF:'+str(root/val[5:]))
        else:
            assert not val.startswith('@')
            a.append(val)
    return a+['/OUT:'+str(out)]

direct={k:cgo/(Path(k).stem+'.obj')for k in target['objects']}
old_dll=cg/'bin'/target['output']

assert len(direct)==len(set(direct.values()))==33
assert len(target['compile'])==3 and target['compile'][0]['headers']=='453A'
old=previous(335,'NATURAL_TRAINING_RECEIPT.json')
cur=previous(664,'candidate/PAIR.json')
entry=previous(664,'candidate/ENTRY.json')
assert cur['artifacts']==entry['inputs'] and cur['settings']['cg_e0330Route']=='1'
assert entry['replay']['count']==143 and entry['training']['done']==11
assert seal(old_dll)==old['arms']['e0330-full-route']['raw_modules'][target['output']]==cur['artifacts'][target['output']]
assert pin(git('show',old['source']+':cgame/cgame.def'))==pin(lf((root/definition).read_bytes()))
for f in ('windows-x86.json','windows-headers.json'):
    data=lf((root/'tools'/f).read_bytes())
    assert data==git('show',old['tools']+':'+f)
assert seal(root/definition)==seal(cgs/definition)
m95=runpy.run_path(str(where/'motion-m95/check.py'))
check=m95['check'](w.parent)
before=(cgs/inc).read_bytes()
docs=ev/'iteration-0335'
assert pin(before)==read(docs/'MANIFEST.json')['files']['cg_e0330_route.inc']
assert before==lf((docs/'cg_e0330_route.inc').read_bytes())
after=m95['guarded'](before)
assert after==(old593/inc).read_bytes()
assert check['before']==pin(before)['sha256'] and check['after']==pin(after)['sha256']
assert check['unit']==['cg_view.c.json'] and check['setting']=='maps/training.bsp'
rsp(cgo/'link.rsp',link(direct,old_dll))
uses={};external={};universe={};compile_keys={}
for i,g in enumerate(target['compile']):
    args=recipe(g,cgs,cgo/'dependencies',g['sources'])
    rsp(cgo/f'compile-{i}.rsp',args)
    for k in g['sources']:
        f=cgo/'dependencies'/(Path(k).name+'.json')
        name,localfiles,sdk=local(f,cgs)
        assert k.lower()==name and name not in uses and k in direct
        assert name in localfiles
        uses[name]=dict(group=i,dependency=seal(f),inputs=sorted(localfiles),external=aggregate(sdk))
        for path,h in sdk.items():assert external.setdefault(path,h)==h
        for path in localfiles:
            fp=cgs/path
            assert fp.resolve().is_relative_to(cgs)
            if path not in universe:universe[path]=seal(fp)
    compile_keys[str(i)]=seal(cgo/f'compile-{i}.rsp')
assert len(uses)==len(list((cgo/'dependencies').glob('*.json')))==len(direct)
assert [k for k,d in uses.items()if inc in d['inputs']]==[unit] and uses[unit]['group']==0
staged={k:(cgs/k).read_bytes() for k in uses[unit]['inputs']}
def table(sha):
    ret={}
    for l in git('ls-tree','-r',sha).decode('utf8').splitlines():
        tags,k=l.split('\t',1)
        if tags.startswith('100'):ret.setdefault(k.lower(),set()).add(tags.split()[-1])
    return ret
src_git,tools_git=table(old['source']),table(old['tools'])
views=[]
for k,b in staged.items():
    if k==inc:continue
    q=lf(b)
    if k==unit:
        a=b'#include "cg_e0330_route.inc"\n\n'
        c=b'    CG_E0330RouteFrame(serverTime, demoPlayback);\n'
        assert q.count(a)==q.count(c)==1
        q=q.replace(a,b'').replace(c,b'')
    if k.startswith('src/'):
        refs=src_git.get(k[4:],set()).copy()
    else:refs={rev(parent+':'+k)}
    if k in aliases['453A']:refs.update(tools_git[aliases['453A'][k][6:].lower()])
    if blob(q)not in refs:views.append(k)
print('unit',len(staged),len(external),len(universe),'outliers',views,flush=True)
assert not views
staged[inc]=after
for k,b in staged.items():put(source/k,b)
origins={k:pin(v)for k,v in staged.items()}
assert {k for k in origins if origins[k]!=universe[k]}=={inc}
objects={k:seal(f)for k,f in direct.items()}
record=dict(experiment='E0667',parent=parent,active_src=active,active_tools=tools,
    guard=check,source=old['source'],tools=old['tools'],prior_game=prior['game'],prior_client=seal(old_dll),
    input_files=len(universe),input_digest=aggregate(universe),previous_view=aggregate({k:universe[k]for k in origins}),
    changed_view=aggregate(origins),staged_count=len(staged),objects=objects,
    units=aggregate(uses),external=aggregate(external),compiles=compile_keys,link=seal(cgo/'link.rsp'),
    exports_def=seal(root/definition),prior_console=entry['artifacts']['console.log'],workers=aggregate(verified))
write(w/'inputs-local.json',dict(units=uses,inputs=universe,staged=origins,external=external))
write(w/'BASE.json',record)
print('guard',check['after'],len(staged),'inputs',len(objects)-1,'reusable objects')

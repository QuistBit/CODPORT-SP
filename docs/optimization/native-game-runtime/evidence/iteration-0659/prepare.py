"""E0661. A private opt-in at the GAME include site. Prove both projections."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0659'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='3783b4f67fa11f67f9269726a6442b6203378b70'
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
def gitfiles():
    files={}
    for row in git('ls-tree','-r',parent,'--','src','tools','main/ui/menudef.h').decode().splitlines():
        tags,k=row.split('\t',1)
        if tags.startswith('100'):files[k]=tags.split()[-1]
    return files

import runpy
assert rev('HEAD')==parent
retained=read(w/'retained.json')
prior=read(w/'PRIOR.json')
assert aggregate(retained['inputs'])==prior['inputs']
assert read(w/'CONTROL.json')['retained']==prior['objects']
files=gitfiles()
def sha(b):return pin(b)['sha256']
def readparent(k):
    b=lf((root/k).read_bytes())
    assert (files[k] if k in files else rev(parent+':'+k))==blob(b),k
    return b
v=runpy.run_path(str(w/'audio-a48/prepare.py'))
q=runpy.run_path(str(w/'audio-a53/prepare.py'))
a45=ev/'iteration-0658/audio-a45'
inputs=read(w/'audio-a48/PINS.json')
for k,h in inputs['helpers'].items():assert sha(lf((a45/k).read_bytes()))==h
result=read(w/'audio-a48/RESULT.json')
inputs['blobs'].update(read(w/'audio-a53/owner-pins.json'))
raw={k:readparent(k)for k in inputs['blobs']}
assert all(sha(raw[k])==h for k,h in inputs['blobs'].items())
refs=git('grep','-n','-I','-i','-E','C1AAW14|COD1_ACTOR_AIM_WEIGHT14|actor_aim_weight14',
         v['REV'],'--','src','tools','main','packaging','Build-Windows.cmd')
assert sha(refs)==inputs['references']
assert rev(parent+':src')==rev(v['REV']+':src') and rev(parent+':tools')==rev(v['REV']+':tools')
old=raw[weight]
private=lf(runpy.run_path(str(a45/'prepare.py'))['patch']((root/weight).read_bytes()))
assert sha(private)==result['a45_lf']
a48=v['select'](old,private)
assert sha(a48)==result['target']
guard=b'#ifdef C1AAW14_PRIVATE_TREE\n'
source=a48.replace(v['GUARD'],guard)
assert source.count(guard)==2 and v['GUARD'] not in source
def select(is_private):
    b=source
    while guard in b:
        left,rest=b.split(guard,1)
        yes,rest=rest.split(b'#else\n',1)
        no,right=rest.split(b'#endif\n',1)
        b=left+(yes if is_private else no)+right
    return b
assert select(False)==old and select(True)==private
inc=b'#include "../../qcommon/cod1_actor_aim_weight14.h"\n'
assert raw[aim].count(inc)==1
opt=(b'/* Aim and prone mutate an unpublished ActorGeneric clone. SetWeight may\n'
     b' * update that clone in place after its last fallible operation. */\n'
     +v['GUARD']+b'#define C1AAW14_PRIVATE_TREE 1\n#endif\n'+inc+b'#undef C1AAW14_PRIVATE_TREE\n')
changes={aim:raw[aim].replace(inc,opt),weight:source}
assert changes[aim].replace(opt,inc)==raw[aim]
other=git('grep','-l','-F','C1AAW14_SetWeight(',parent,'--','src','tools').decode().splitlines()
assert {s.split(':',1)[1]for s in other}=={aim,weight,q['H']+'active_prone.inc',test}
assert all(b'C1AAW14_PRIVATE_TREE' not in b for b in raw.values())
def treehash(m):
    folders={}
    entries={}
    for k,vv in m.items():
        name,slash,rest=k.partition('/')
        if slash:folders.setdefault(name,{})[rest]=vv
        else:entries[name]=b'100644 '+name.encode()+b'\0'+bytes.fromhex(vv)
    for k,sub in folders.items():
        entries[k+'/']=b'40000 '+k.encode()+b'\0'+bytes.fromhex(treehash(sub))
    b=b''.join(entries[k] for k in sorted(entries))
    return hashlib.sha1(b'tree '+str(len(b)).encode()+b'\0'+b).hexdigest()
prior_blobs={k[4:]:v for k,v in files.items()if k.startswith('src/')}
assert treehash(prior_blobs)==prior['src']
future=dict(prior_blobs)
future.update({k[4:]:blob(b)for k,b in changes.items()})
src=w/'ordinary-src'
keys=set(retained['dependencies'][host]['inputs'])
assert all(k.startswith('src/')for k in keys)
keys.update(k for k in files if k.startswith('src/qcommon/'))
keys.update([test,'tools/tests/run_xanim_commands_test.py','tools/tests/xanim_game_command_test.c'])
keys.update(k for k in raw if k.startswith('src/'))
new={}
for k in sorted(keys):
    b=(root/k).read_bytes()
    assert files[k] in (blob(b),blob(lf(b)))
    if k in changes:
        assert b==raw[k].replace(b'\n',b'\r\n')
        b=changes[k].replace(b'\n',b'\r\n')
    if k in retained['inputs'] and k not in changes:assert pin(b)==retained['inputs'][k]
    new[k]=pin(b)
    put(src/k,b)
assert {f.relative_to(src).as_posix() for f in src.rglob('*')if f.is_file()}==keys
updated=dict(retained['inputs'])
updated.update({k:new[k]for k in changes})
assert {k for k in updated if updated[k]!=retained['inputs'][k]}==set(changes)
assert seal(src/test)==prior['excluded_test']
fixtures=w/'fixtures'
parts=q['extract'](raw)
assert b''.join(raw[aim].splitlines(True)[15:40]) in changes[aim]
for k,b in parts.items():put(fixtures/k,b)
dispatch=opt.replace(b'../../qcommon/',b'src/qcommon/')
for name,source_file,match in [('owner.c',w/'audio-a53/owner.c','src/game/gsc_host/g_cod1_actor_private_weight.inc'),
                               ('kernel.c',a45/'probe.c','proposal.h')]:
    b=lf(source_file.read_bytes())
    match=('#include "'+match+'"\n').encode()
    assert b.count(match)==1
    put(fixtures/name,b.replace(match,dispatch))
put(fixtures/'select.inc',dispatch)
files_changed={k:dict(before=pin(raw[k]),after=pin(b),checkout_before=retained['inputs'][k],checkout_after=new[k],git_blob=blob(b))for k,b in changes.items()}
write(w/'ordinary-inputs.json',dict(overlay=new,game=updated))
record=dict(parent=parent,before=prior['src'],src_tree=treehash(future),tools_tree=prior['tools'],files=files_changed,staged_files=len(keys),
            stage=aggregate(new),game=aggregate(updated),private_lf=pin(private),oracle_lf=pin(old),owner=host,test=prior['excluded_test'],
            fixtures={p.name:seal(p)for p in fixtures.iterdir()})
write(w/'CHANGE.json',record)
print(record['src_tree'],len(keys),record['game'],record['private_lf'])

"""E0661. Bind the precise release delta to both preimages before changing tracked inputs."""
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

assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
assert not git('status','--porcelain')
assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
change=read(w/'CHANGE.json')
prior=read(w/'PRIOR.json')
candidate=read(w/'GAME.json')
owners=read(w/'OWNERS.json')
testdriver='tools/tests/xanim_game_command_test.c'
fix=read(w/'DISPATCH.json')
assert fix['proposal_checks']==5
assert change['before']==prior['src']==rev('HEAD:src')
assert change['tools_tree']==prior['tools']==rev('HEAD:tools')
assert set(change['files'])=={aim,weight}
assert change['src_tree']==candidate['src_tree']=='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
assert candidate['reused_count']==59 and candidate['files']==387
assert candidate['dll']==seal(w/'ordinary/bin/qagamex86.dll')==read(w/'ABI.json')['inputs']['qagamex86.dll']
assert read(w/'CONTROL.json')['original']==prior['old_dll']
assert read(w/'CONTROL.json')['retained']==prior['objects']
assert read(w/'SELECTOR.json')['observed']['host']['private']
assert read(w/'PRIVATE.json')['transaction']==read(w/'ASAN.json')['transaction']
assert owners['aim']['runs']==24 and owners['prone']['runs']==20
assert all(x['identical_results'] for x in owners.values())
assert all(x['private_lower_wall_count']==8 for x in read(w/'COST.json')['rows'])
assert seal(root/test)==fix['reference']==prior['excluded_test']
def project(c):
    return {k:c[k]for k in ('generation','phase','ordinal','method','core_line','script_line','issuer','core_sha256','core_reason')}
seen=[]
for which in ('baseline','candidate'):
    r=read(w/which/'ENTRY.json')
    assert all(r['checks'].values()) and r['gate_completed'] and not r['successful_update_observed']
    assert r['sv_fps']==20 and r['final']==[3,3,3,4] and r['reports_398']==0
    assert r['subject']==(prior['old_dll'] if which=='baseline' else candidate['dll'])
    seen.append(project(r['refusal']))
assert seen[0]==seen[1]
def subtree(path,old,after):
    b=git('cat-file','tree',parent+':'+path)
    f=bytes.fromhex(old)
    assert b.count(f)==1
    data=b.replace(f,bytes.fromhex(after))
    return hashlib.sha1(b'tree '+str(len(data)).encode()+b'\0'+data).hexdigest()
dest={k:w/'ordinary-src'/k for k in change['files']}
dest[testdriver]=w/Path(testdriver).name
changes={}
for path,f in dest.items():
    inp=git('show',parent+':'+path)
    assert lf((root/path).read_bytes())==inp and inp!=lf(f.read_bytes())
    spec=change['files'].get(path)
    assert seal(root/path)==(spec['checkout_before'] if spec else fix['before'])
    assert seal(f)==(spec['checkout_after'] if spec else fix['after'])
    assert pin(lf(f.read_bytes()))==(spec['after'] if spec else fix['after_lf'])
    assert f.read_bytes()==lf(f.read_bytes()).replace(b'\n',b'\r\n')
    changes[path]=dict(origin=f.relative_to(w).as_posix(),input=seal(root/path),result=seal(f),
                      old_blob=blob(inp),new_blob=blob(lf(f.read_bytes())))
test_record=changes[testdriver]
tests=subtree('tools/tests',test_record['old_blob'],test_record['new_blob'])
tools=subtree('tools',rev(parent+':tools/tests'),tests)
game=read(w/'ordinary-inputs.json')['game']
assert aggregate(game)==change['game']==candidate['command_inputs']
for k,h in game.items():assert seal(dest.get(k,root/k))==h,k
current={}
for k in git('ls-tree','-r','--name-only',parent,'--','src').decode().splitlines():
    current[k]=seal(dest.get(k,root/k))
assert len(current)==1870
before=read(w/'retained.json')['frozen']
assert {k for k,v in current.items() if before[k]!=v}=={aim,weight,'src/game/bg_cod1_ammo_registry.h'}
record=dict(experiment='E0661',parent=parent,parent_src=prior['src'],parent_tools=prior['tools'],src_tree=change['src_tree'],
            tools_tree=tools,source_sha256=aggregate(current),src_paths=len(current),files=changes,game_inputs=aggregate(game),
            driver=fix['reference'],shared_boundary=seen[0],game=candidate['dll'],toolchain=candidate['toolchain'])
write(w/'INTEGRATION.json',record)
print(record['src_tree'],tools,record['source_sha256'])

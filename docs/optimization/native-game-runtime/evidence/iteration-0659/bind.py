"""E0661. Hold the E0337 input, stock button and PCM participants fixed."""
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
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    assert pin(lf(p.read_bytes()))==read(p.parent.parent/'MANIFEST.json' if '/' in f else p.parent/'MANIFEST.json')['files'][f]
    return read(p)
seen=prior(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules']
before=read(w/'PRIOR.json')
after=read(w/'GAME.json')
assert before['src']==rev('HEAD:src') and before['tools']==rev('HEAD:tools')
assert before['old_dll']==read(w/'CONTROL.json')['original']
assert after['dll']==read(w/'ABI.json')['inputs']['qagamex86.dll']
assert read(w/'OWNERS.json')['aim']['runs']==24 and read(w/'OWNERS.json')['prone']['runs']==20
assert read(w/'SELECTOR.json')['observed']['host']['private']
assert read(w/'DISPATCH.json')['proposal_checks']==5
assert read(w/'PRIVATE.json')['src_tree']==after['src_tree']==read(w/'ASAN.json')['src_tree']
assert len(read(w/'COST.json')['rows'])==3
meta=prior(658,'baseline/PAIR.json')['controls']
assert meta['trial']=='e0660-training-baseline'
common=dict((k,root/Path(v))for k,v in {"WolfSP.exe":"build/native-game-runtime/iteration-0329/engine-pcm/bin/WolfSP.exe","cgamex86.dll":"build/native-game-runtime/iteration-0335/weapon-observer-cgame/bin/cgamex86.dll","uix86.dll":"build/native-game-runtime/iteration-0335/pregame-ui/bin/uix86.dll"}.items())
for k,v in common.items():assert seal(v)==seen[k]
driver=companion/'abi/abi.exe'
oal=companion/'windows-x86/bin/soft_oal.dll'
for p in (driver,oal):assert seal(p)==before['abi'][p.name]
for which in ('baseline','candidate'):
    side=w/which
    trial='e0661-ordinary-'+which
    gen={}
    for name in ('walk_to_gate.py','send_route_step.py','range_driver.py'):
        p=w.parent/meta['trial']/'controls'/name
        b=p.read_bytes()
        assert pin(b)['sha256']==meta['generated'][name]
        assert b.count(meta['trial'].encode())==int(name!='walk_to_gate.py')
        data=b.replace(meta['trial'].encode(),trial.encode())
        put(side/'controls'/name,data)
        gen[name]=pin(data)['sha256']
    control=which=='baseline'
    game=(base if control else w/'ordinary')/'bin/qagamex86.dll'
    assert seal(game)==(before['old_dll'] if control else after['dll'])
    args=[driver,game,common['cgamex86.dll'],common['uix86.dll'],oal]
    result=subprocess.run(args,cwd=side,capture_output=True,timeout=30)
    print(which,result.returncode,result.stdout[:165],result.stderr[:165],flush=True)
    assert result.returncode==0 and not result.stderr and lf(result.stdout).decode()==before['prior_check']
    put(side/'observer-abi.log',result.stdout)
    controls=dict(generated=gen,trial=trial,source=meta['trial'])
    put(side/'controls/inputs.json',(json.dumps(controls,indent=2,sort_keys=True)+'\n').encode())
    modules=dict(common)
    modules[game.name]=game
    pair=dict(side=which,trial=trial,experiment='E0661',parent=parent,production_src_tree=before['src'],
            candidate=before['src'] if control else after['src_tree'],controls=controls,
            artifacts={k:seal(v)for k,v in modules.items()},files={k:(root/v).relative_to(root).as_posix() for k,v in modules.items()},
            settings=dict(cg_e0330Route='1',s_e0331Pcm='1',ui_e0337ClickPregame='1',cl_anglespeedkey='0.1',g_debugMove='2'),
            observer_abi=dict(result=result.stdout.decode().strip(),status=result.returncode,output=pin(result.stdout)),
            question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())))
    write(side/'PAIR.json',pair)
    print(which,game.name,seal(game)['sha256'],pair['observer_abi']['result'])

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

check_base()
before=read(w/'ABI.json')
assert before['result']==prior['abi'].strip()
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    assert pin(lf(p.read_bytes()))==read(p.parent.parent/'MANIFEST.json' if '/' in f else p.parent/'MANIFEST.json')['files'][f]
    return read(p)
seen=prior(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules']
after=read(w/'GAME.json')
change=read(w/'CHANGE.json')
assert after['src_tree']==change['src_tree']==source_tree and after['tools_tree']==change['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693'
assert after['dll']==read(w/'ABI.json')['inputs']['qagamex86.dll']
control=prior(660,'candidate/PAIR.json')
baseline=prior(660,'candidate/ENTRY.json')
assert baseline['subject']==change['previous_game']==control['artifacts']['qagamex86.dll']
assert control['candidate']==active==baseline['src']
assert baseline['sv_fps']==20 and baseline['failure']['tick']==199950 and baseline['failure']['phase']==6 and baseline['course_completed'] and baseline['updates']==28
assert baseline['artifacts']['console.log']==seal(root/'build/native-campaign-runtime'/control['trial']/'profile/main/console.log')
assert read(w/'COMPONENT.json')['src']==source_tree
meta=control['controls']
assert meta['trial']=='e0662-ordinary-candidate'
common=dict((k,root/Path(v))for k,v in {"WolfSP.exe":"build/native-game-runtime/iteration-0329/engine-pcm/bin/WolfSP.exe","cgamex86.dll":"build/native-game-runtime/iteration-0335/weapon-observer-cgame/bin/cgamex86.dll","uix86.dll":"build/native-game-runtime/iteration-0335/pregame-ui/bin/uix86.dll"}.items())
for k,v in common.items():assert seal(v)==seen[k]
driver=companion/'abi/abi.exe'
oal=companion/'windows-x86/bin/soft_oal.dll'
for p in (driver,oal):assert seal(p)==before['inputs'][p.name]
for which in ('candidate',):
    side=w/which
    trial='e0663-ordinary-'+which
    gen={}
    for name in ('walk_to_gate.py','send_route_step.py','range_driver.py'):
        p=prev/'candidate/controls'/name
        b=p.read_bytes()
        assert pin(b)['sha256']==meta['generated'][name]
        assert b.count(meta['trial'].encode())==int(name!='walk_to_gate.py')
        data=b.replace(meta['trial'].encode(),trial.encode())
        put(side/'controls'/name,data)
        gen[name]=pin(data)['sha256']
    path=w.parent/'iteration-0335/advance_range.py'
    raw=path.read_bytes()
    assert pin(raw)['sha256']=='5a19a07e7507e7563041cd41b63111f5a08256ae8055b5008f581ecad4677d0f'
    data=lf(raw).decode('utf-8-sig')
    start=data.index('            snapshot=driver.pulse("X",110)')
    end=data.index('    driver.aim(5990',start)
    data=data[:start]+'            raise RuntimeError("No selected M1")\n'+data[end:]
    data=data.replace('    driver.walk(5307', '''    if snapshot.weapon!=36 or snapshot.clip!=15 or snapshot.reserve!=75 or first.get("owned")!=1:
        raise RuntimeError("Missing server confirmation for the first M1")
    driver.walk(5307''')
    data=data.replace('    driver.walk(5427', '''    for _ in range(10):
        if snapshot.weapon==36 and snapshot.clip==15 and snapshot.reserve==165 and second.get("owned")==1:
            break
        snapshot=driver.sample()
        second=inventory(snapshot)
    else:
        raise RuntimeError("No server confirmation for second pickup")
    driver.walk(5427''')
    assert data.count('driver.pulse("X",110)')==1 and data.count('driver.pulse("V",160)')==1
    put(side/'controls/advance_range.py',data.encode())
    gen['advance_range.py']=pin(data.encode())['sha256']
    game=w/'ordinary/bin/qagamex86.dll'
    assert seal(game)==after['dll']
    args=[driver,game,common['cgamex86.dll'],common['uix86.dll'],oal]
    result=subprocess.run(args,cwd=side,capture_output=True,timeout=30)
    print(which,result.returncode,result.stdout[:165],result.stderr[:165],flush=True)
    assert result.returncode==0 and not result.stderr and lf(result.stdout).decode().strip()==before['result']
    put(side/'observer-abi.log',result.stdout)
    controls=dict(generated=gen,trial=trial,source=meta['trial'],advance_source=pin(raw))
    put(side/'controls/inputs.json',(json.dumps(controls,indent=2,sort_keys=True)+'\n').encode())
    modules=dict(common)
    modules[game.name]=game
    pair=dict(side=which,trial=trial,experiment='E0663',parent=parent,production_src_tree=active,
            candidate=after['src_tree'],controls=controls,
            artifacts={k:seal(v)for k,v in modules.items()},files={k:(root/v).relative_to(root).as_posix() for k,v in modules.items()},
            settings=dict(cg_e0330Route='1',s_e0331Pcm='1',ui_e0337ClickPregame='1',cl_anglespeedkey='0.1',g_debugMove='2'),
            observer_abi=dict(result=result.stdout.decode().strip(),status=result.returncode,output=pin(result.stdout)),
            question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())))
    assert pair['settings']==control['settings']
    assert [k for k in pair['artifacts']if pair['artifacts'][k]!=control['artifacts'][k]]==['qagamex86.dll']
    route=lf((side/'controls/range_driver.py').read_bytes())
    start=b'        if action in "PCNTWYH":'
    assert route.count(start)==1 and pin(route[route.index(start):])['sha256']=='fe88c15bc803b1e33b896f69739e42514bbe0a63c695bd2c5494678f3c24129d'
    write(side/'PAIR.json',pair)
    print(which,game.name,seal(game)['sha256'],pair['observer_abi']['result'])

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
import runpy
source_tree='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
check_base()
before=read(w/'ABI.json')
assert before['result']==prior['abi'].strip()
assert read(w/'GUARDS.json')['current_valid']
assert read(w/'GUARDS.json')['stage_count']==10
seen=previous(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules']
after=read(w/'GAME.json')
change=read(w/'CHANGE.json')
assert after['src_tree']==change['src_tree']==source_tree and after['tools_tree']==change['tools_tree']=='64114127239f95ea5791c6d63b043c0b4ff78b53'
assert after['dll']==before['inputs']['qagamex86.dll']
control=previous(661,'candidate/PAIR.json')
baseline=previous(661,'candidate/ENTRY.json')
assert baseline['subject']==change['previous_game']==control['artifacts']['qagamex86.dll']
assert control['candidate']==active==baseline['src']
assert baseline['sv_fps']==20 and baseline['range_passed'] and baseline['course_completed'] and baseline['updates']==28
assert baseline['artifacts']['console.log']==seal(root/'build/native-campaign-runtime'/control['trial']/'profile/main/console.log')
meta=control['controls']
assert meta['trial']=='e0663-ordinary-candidate'
common=dict((k,root/Path(v))for k,v in {"WolfSP.exe":"build/native-game-runtime/iteration-0329/engine-pcm/bin/WolfSP.exe","cgamex86.dll":"build/native-game-runtime/iteration-0335/weapon-observer-cgame/bin/cgamex86.dll","uix86.dll":"build/native-game-runtime/iteration-0335/pregame-ui/bin/uix86.dll"}.items())
for k,v in common.items():assert seal(v)==seen[k]
driver=companion/'abi/abi.exe'
oal=companion/'windows-x86/bin/soft_oal.dll'
for p in (driver,oal):assert seal(p)==before['inputs'][p.name]
for which in ('candidate',):
    side=w/which
    trial='e0666-ordinary-'+which
    gen={}
    for name in ('walk_to_gate.py','send_route_step.py','range_driver.py','advance_range.py'):
        p=prev/'candidate/controls'/name
        b=p.read_bytes()
        assert pin(b)['sha256']==meta['generated'][name]
        assert b.count(meta['trial'].encode())==int(name in ('send_route_step.py','range_driver.py'))
        data=b.replace(meta['trial'].encode(),trial.encode())
        put(side/'controls'/name,data)
        gen[name]=pin(data)['sha256']
    records=ev/'iteration-0596'
    script=records/'controls.py'
    assert pin(lf(script.read_bytes()))==read(records/'MANIFEST.json')['files']['controls.py']
    late=runpy.run_path(str(script))
    original=w.parent/'iteration-0596/controls'
    old=read(original/'inputs.json')
    assert old['locked']==late['inputs'] and old['trial']=='e0598-natural-pcm'
    projected=late['compose'](trial)
    for k in ('range_driver.py','send_route_step.py','walk_to_gate.py'):
        assert pin(projected[k])['sha256']==gen[k],k
    for k in ('advance_sniper.py','advance_smg.py','advance_grenade_entry.py','collect_stock_grenades.py',
              'throw_stock_grenades.py','advance_charge.py','advance_training_end.py'):
        data=projected[k]
        assert pin(data)['sha256']==old['generated'][k] and data==(original/k).read_bytes()
        put(side/'controls'/k,data)
        gen[k]=pin(data)['sha256']
    assist={'throw_precisely.py':'5607cd1e197297c1ba0cbef816e6c5b1f6b5839516dbfb5b1b35f2b20531276d',
            'exit_tower.py':'c6a1826dac14cab8bbfd0fb8cdd143da564b7b22a80a1e17b846c839038950bf'}
    for k,h in assist.items():
        b=(original/k).read_bytes()
        assert pin(b)['sha256']==h and b.count(old['trial'].encode())==int(k=='exit_tower.py')
        data=lf(b).replace(old['trial'].encode(),trial.encode())
        put(side/'controls'/k,data)
        gen[k]=pin(data)['sha256']
    assert len(gen)==13
    raw=(w.parent/'iteration-0335/advance_range.py').read_bytes()
    assert pin(raw)==meta['advance_source']
    game=w/'ordinary/bin/qagamex86.dll'
    assert seal(game)==after['dll']
    args=[driver,game,common['cgamex86.dll'],common['uix86.dll'],oal]
    result=subprocess.run(args,cwd=side,capture_output=True,timeout=30)
    print(which,result.returncode,result.stdout[:165],result.stderr[:165],flush=True)
    assert result.returncode==0 and not result.stderr and lf(result.stdout).decode().strip()==before['result']
    put(side/'observer-abi.log',result.stdout)
    controls=dict(generated=gen,trial=trial,source=meta['trial'],advance_source=pin(raw),later_source=old['trial'],later_script=pin(lf(script.read_bytes())),assist=assist)
    put(side/'controls/inputs.json',(json.dumps(controls,indent=2,sort_keys=True)+'\n').encode())
    modules=dict(common)
    modules[game.name]=game
    pair=dict(side=which,trial=trial,experiment='E0666',parent=parent,production_src_tree=active,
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

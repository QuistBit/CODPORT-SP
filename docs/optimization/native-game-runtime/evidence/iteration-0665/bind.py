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

check_base()
info=read(w/'BASE.json')
client=read(w/'CGAME.json')
anchor=read(w/'CONTROL.json')
test=read(w/'GUARD_ASAN.json')
assert client['base']==seal(w/'BASE.json') and client['control']==seal(w/'CONTROL.json')
assert client['guard']==test['guard']==seal(source/inc)==seal(old593/inc)
assert client['unit']==unit and client['source_files']==36 and len(client['reused'])==32
assert client['toolchain']==prior['toolchain']==anchor['toolchain']
assert client['dll']['sha256']=='d98d4dcc753ca74e80778797aefb7590e2a7c82d3a837dda857b3c305f6e9178'
assert not test['run']['exit_code'] and not client['warnings'] and test['simulated_filesystem']
control=previous(664,'candidate/PAIR.json')
assert control==read(prev/'candidate/PAIR.json')
assert previous(664,'candidate/ENTRY.json')['subject']==control['artifacts']['qagamex86.dll']==prior['game']
assert control['candidate']==active and control['artifacts']['cgamex86.dll']==anchor['held']
assert control['observer_abi']['result']==prior['abi']
side=w/'candidate'
base_abi=previous(664,'ABI.json')
driver=companion/'abi/abi.exe'
oal=companion/'windows-x86/bin/soft_oal.dll'
assert seal(oal)==base_abi['inputs'][oal.name] and seal(driver)==base_abi['inputs'][driver.name]
gen={}
for name,hashcode in control['controls']['generated'].items():
    assert name.endswith('.py') and Path(name).name==name
    data=(prev/'candidate/controls'/name).read_bytes()
    assert pin(data)['sha256']==hashcode
    key=control['trial'].encode()
    assert data.count(key)==int(name in ('exit_tower.py','range_driver.py','send_route_step.py'))
    b=data.replace(key,trial.encode())
    put(side/'controls'/name,b)
    gen[name]=pin(b)['sha256']
assert len(gen)==13
ctl=dict(trial=trial,source=control['trial'],generated=gen,previous=pin(lf((prev/'candidate/PAIR.json').read_bytes())))
write(side/'controls/inputs.json',ctl)
mods={k:root/f for k,f in control['files'].items()}
mods['cgamex86.dll']=out/'bin/cgamex86.dll'
assert seal(mods['cgamex86.dll'])==client['dll'] and seal(mods['qagamex86.dll'])==prior['game']
pins={k:seal(f)for k,f in mods.items()}
assert [k for k in pins if pins[k]!=control['artifacts'][k]]==['cgamex86.dll']
cfg=control['settings'].copy()
assert cfg['cg_e0330Route']=='1'
cfg['cg_e0330Route']=info['guard']['setting']
assert cfg['cg_e0330Route']=='maps/training.bsp'
args=[driver,mods['qagamex86.dll'],mods['cgamex86.dll'],mods['uix86.dll'],oal]
p=subprocess.run(args,cwd=side,capture_output=True,timeout=45)
put(side/'observer-abi.log',p.stdout)
put(side/'observer-abi.err',p.stderr)
result=lf(p.stdout).strip().decode()
print('ABI',p.returncode,result,p.stderr[:80])
assert p.returncode==0 and not p.stderr and result==prior['abi']
assert {k:seal(f)for k,f in mods.items()}==pins
pair=dict(side='candidate',trial=trial,experiment='E0667',parent=parent,production_src_tree=active,
    candidate=active,controls=ctl,artifacts=pins,files={k:f.relative_to(root).as_posix()for k,f in mods.items()},
    settings=cfg,observer_abi=dict(result=result,status=p.returncode,output=pin(p.stdout)),
    observer_receipt=seal(w/'CGAME.json'),question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())))
write(side/'PAIR.json',pair)
print('GAME',pins['qagamex86.dll'],'CGAME',pins['cgamex86.dll'])

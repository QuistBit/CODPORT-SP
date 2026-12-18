from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0667'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='9ac023f63f760d4de3f3733bccf8baa3caafea53'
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


prev=w.parent/'iteration-0665'
prior_ev=ev/'iteration-0665'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
game_hash='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
where=Path(__file__).resolve().parent
trial='e0669-clear'
cg=w.parent/'iteration-0335/weapon-observer-cgame'
cgo=cg/'obj/cgame'
cgs=cg/'obj/inputs'
inc='src/cgame/cg_e0330_route.inc'
unit='src/cgame/cg_view.c'
definition='src/cgame/cgame.def'
old593=w.parent/'iteration-0593/observer/obj/inputs'
baseline=w.parent/'iteration-0596'
out=prev/'guard'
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
candidate=w.parent/'iteration-0666'
prior=previous(665,'BUILD_INPUTS.json')
proposed=previous(666,'BUILD_INPUTS.json')
if where==w:
    assert prior==read(prev/'BUILD_INPUTS.json') and proposed==read(candidate/'BUILD_INPUTS.json')
assert prior['src_tree']==active==proposed['src_tree'] and prior['tools_tree']==tools==proposed['tools_tree']
assert prior['game']==proposed['control'] and proposed['game']['sha256']==game_hash
assert proposed['parent']=='6f6fb90292e7eacb4079e243cd036807c41bdff9'
assert proposed['proposed_src']=='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
assert proposed['proposed_source_sha256']['sha256']=='eecb2ae1f1249d16be9d57521af7bb1547fb05c5c9b1b6cbff1b3eeb0d039d41'
assert not proposed['integrated'] and not proposed['gameplay_accepted']
assert prior['toolchain']==proposed['toolchain'] and prior['guarded_client']==proposed['observer']
assert prior['whole_training'] and prior['clean_handover'] and prior['brief_replayed']==0

check_base()
def checked_receipt(n,f,base,info):
    item=previous(n,f)
    assert item==read(base/f) and pin(lf((base/f).read_bytes()))==info['receipts'][f],f
    return item
client=checked_receipt(665,'CGAME.json',prev,prior)
assert client['guard']==seal(source/inc) and client['unit']==unit
assert client['dll']==prior['guarded_client'] and not client['warnings']
control=checked_receipt(665,'candidate/PAIR.json',prev,prior)
assert checked_receipt(665,'candidate/ENTRY.json',prev,prior)['subject']==control['artifacts']['qagamex86.dll']==prior['game']
assert control['candidate']==active and control['artifacts']['cgamex86.dll']==client['dll']
assert control['observer_abi']['result']==prior['abi']==proposed['abi']
assert control['observer_receipt']==seal(prev/'CGAME.json')
side=w/'candidate'
base_abi=checked_receipt(666,'ABI.json',candidate,proposed)
assert base_abi['exit_code']==0 and base_abi['inputs']['qagamex86.dll']==proposed['game']
assert base_abi['inputs']['cgamex86.dll']!=client['dll']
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
assert {k:seal(f)for k,f in mods.items()}==control['artifacts']
assert seal(side/'controls/inputs.json')=={'bytes':1433,'sha256':'8deb123c9c51de2ee490fc111b8eaea1f4cb511a7be854e35374f16f2240d151'}
mods['qagamex86.dll']=candidate/'ordinary/bin/qagamex86.dll'
assert seal(mods['qagamex86.dll'])==proposed['game']
pins={k:seal(f)for k,f in mods.items()}
assert [k for k in pins if pins[k]!=control['artifacts'][k]]==['qagamex86.dll']
cfg=control['settings'].copy()
assert cfg['cg_e0330Route']=='maps/training.bsp'
args=[driver,mods['qagamex86.dll'],mods['cgamex86.dll'],mods['uix86.dll'],oal]
p=subprocess.run(args,cwd=side,capture_output=True,timeout=45)
put(side/'observer-abi.log',p.stdout)
put(side/'observer-abi.err',p.stderr)
result=lf(p.stdout).strip().decode()
print('ABI',p.returncode,result,p.stderr[:80])
assert p.returncode==0 and not p.stderr and result==prior['abi']
assert {k:seal(f)for k,f in mods.items()}==pins
pair=dict(side='candidate',trial=trial,experiment='E0669',parent=parent,production_src_tree=active,
    candidate=proposed['proposed_src'],controls=ctl,artifacts=pins,files={k:f.relative_to(root).as_posix()for k,f in mods.items()},
    settings=cfg,observer_abi=dict(result=result,status=p.returncode,output=pin(p.stdout)),
    observer_receipt=seal(prev/'CGAME.json'),question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())))
write(side/'PAIR.json',pair)
print('GAME',pins['qagamex86.dll'],'CGAME',pins['cgamex86.dll'])

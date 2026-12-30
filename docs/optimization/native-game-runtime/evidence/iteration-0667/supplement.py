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

import runpy
check_base()
verified=read(w/'SUPPORT.json')
for name,v in verified.items():
    data=(w/name).read_bytes()
    assert blob(data)==v['blob'] and pin(data)=={k:v[k]for k in ('bytes','sha256')}
record=read(w/'candidate/ENTRY.json')
assert record['experiment']=='E0669' and record['whole_training'] and record['clean_handover']
assert not record['failure'] and record['process']['exit_code']==0
r=root/'build/native-campaign-runtime'/trial
log=r/'profile/main/console.log'
report=r/'report.json'
assert seal(log)==record['artifacts']['console.log'] and seal(report)==record['artifacts']['report.json']
closed=read(w/'recovery/training/outputs.json')
m=runpy.run_path(str(w/'live_ninth.py'))['observe'](log,report,closed)
n=record['grenade_observation']
assert m['first9completeLine']==n['completed']+12
assert [v[:-1]for v in m['blast_line_slot_gen_damage_wake_before']]==n['reports']
assert [v[-1]for v in m['blast_line_slot_gen_damage_wake_before']]==[True]*3
a=runpy.run_path(str(w/'audio-a89/elder.py'))['analyze'](log,seal(log)['sha256'],report,seal(report)['sha256'])
assert [v['S']for v in a['voices']]==[v['tick']for v in record['voices']]
assert [v['W']for v in a['voices']]==[50650,53050]
assert [v['ms'] for v in a['voices']]==[4412,1997]
assert all(len(v)<=7 for v in a['before_W'])
print('A89',a['before_W'],m['first9completeLine'],m['voice05_line_tick'])
write(w/'SUPPLEMENT.json',dict(inputs=verified,trial=trial,sha=seal(log),a89=a,m100=m,reader=pin(lf((w/'live_ninth.py').read_bytes()))))

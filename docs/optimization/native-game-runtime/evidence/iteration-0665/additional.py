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
check_base()
verified={}
for name,sha in {"audio-a89/elder.py":"9a4d6dcda02c10a1732311a84275a917d024f6e8","audio-a89/test.py":"9a4d6dcda02c10a1732311a84275a917d024f6e8","audio-a89/README.md":"9a4d6dcda02c10a1732311a84275a917d024f6e8","audio-a70/voice.py":"e9bd01b320055213579fdfb36670b26845b52f13","audio-a70/pins.json":"e9bd01b320055213579fdfb36670b26845b52f13","motion-m100/check.py":"61eb0f84a47f702c187ab3adf6f521840c706885","motion-m100/receipt.json":"61eb0f84a47f702c187ab3adf6f521840c706885","motion-m100/README.md":"61eb0f84a47f702c187ab3adf6f521840c706885"}.items():
    path='docs/coordination/work/'+name
    data=git('show',sha+':'+path)
    assert b'\r'not in data and rev(sha+':'+path)==blob(data)
    put(w/name,data)
    verified[name]=dict(commit=sha,**pin(data))
record=read(w/'candidate/ENTRY.json')
proof=read(w/'BUILD_INPUTS.json')
assert proof['receipts']['candidate/ENTRY.json']==seal(w/'candidate/ENTRY.json')
r=root/'build/native-campaign-runtime'/trial
log=r/'profile/main/console.log'
report=r/'report.json'
assert seal(log)==record['artifacts']['console.log'] and seal(report)==record['artifacts']['report.json']
m=runpy.run_path(str(w/'motion-m100/check.py'))['observe'](log,report)
assert m==read(w/'motion-m100/receipt.json')
n=record['grenade_observation']
assert m['first9completeLine']==n['completed']+12
assert [v[:-1]for v in m['blast_line_slot_gen_damage_wake_before']]==n['reports']
assert [v[-1]for v in m['blast_line_slot_gen_damage_wake_before']]==[True,True,False]
a=runpy.run_path(str(w/'audio-a89/elder.py'))['analyze'](log,seal(log)['sha256'],report,seal(report)['sha256'])
assert [v['S']for v in a['voices']]==[v['tick']for v in record['voices']]
assert [v['W']for v in a['voices']]==[52000,54350]
assert list(map(len,a['before_W']))==[0,7]
p=subprocess.run([sys.executable,'-I','-B',w/'audio-a89/test.py',log],capture_output=True,timeout=60)
print(p.returncode,p.stdout,p.stderr[-300:])
assert not p.returncode and not p.stderr and b'47 mutations rejected' in p.stdout
write(w/'SUPPLEMENT.json',dict(inputs=verified,trial=trial,sha=proof['console'],a89=a,m100=m,negative=dict(exit_code=p.returncode,out=pin(p.stdout),err=pin(p.stderr))))
print('A89 and M100 agree with the receipt',list(a),m['first9completeLine'])

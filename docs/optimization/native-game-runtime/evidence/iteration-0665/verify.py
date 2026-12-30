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

def exports(b):
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    pe=u(0x3c)
    assert b[pe:pe+4]==b'PE\0\0' and h(pe+4)==0x14c and h(pe+24)==0x10b
    start=pe+24+h(pe+20)
    def off(v):
        q,=[p for p in range(start,start+h(pe+6)*40,40)if u(p+12)<=v<u(p+12)+u(p+16)]
        return v-u(q+12)+u(q+20)
    d=off(u(pe+24+96))
    n=u(d+24)
    assert n==u(d+20)==2
    table=off(u(d+32))
    return sorted(b[off(u(table+i*4)):].split(b'\0',1)[0].decode()for i in range(n))

def normalized(b):
    assert exports(b)==['dllEntry','vmMain']
    coff=struct.unpack_from('<I',b,0x3c)[0]+8
    stamp=struct.unpack_from('<I',b,coff)[0]
    return b[:coff]+bytes(4)+b[coff+4:],stamp,coff
def image(b):
    # PE32 DataDirectory[6] addresses a single IMAGE_DEBUG_DIRECTORY.
    a,t,c=normalized(b)
    pe=struct.unpack_from('<I',b,0x3c)[0]
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    assert u(pe+24+92)>=7
    r=pe+24+96+6*8
    assert u(r+4)==28 and u(r)
    first=pe+24+h(pe+20)
    s,=[p for p in range(first,first+40*h(pe+6),40)if u(p+12)<=u(r) and u(r)+28<=u(p+12)+u(p+16)]
    off=u(r)-u(s+12)+u(s+20)+4
    assert off>c+4 and u(off)==t
    return a[:off]+bytes(4)+a[off+4:],t,dict(coff=c,debug=off)

docs=Path(__file__).resolve().parent
proofs=["BASE.json","CONTROL.json","CGAME.json","GUARD_ASAN.json","candidate/PAIR.json","candidate/ENTRY.json","REVIEW_INPUTS.json"]
from argparse import ArgumentParser
parser=ArgumentParser()
m=parser.add_mutually_exclusive_group(required=True)
m.add_argument('--record-local',action='store_true')
m.add_argument('--check',action='store_true')
parser.add_argument('--dll',type=Path)
opts=parser.parse_args()
def load(k):return read(docs/(k+'.json'))
assert rev(parent+':src')==active and rev(parent+':tools')==tools
assert not git('diff','--name-only','--','src','tools')
idx=git('write-tree').decode().strip()
assert rev(idx+':src')==active and rev(idx+':tools')==tools
base=load('BASE')
cg0=load('CONTROL')
client=load('CGAME')
guard=load('GUARD_ASAN')
pair=load('candidate/PAIR')
record=load('candidate/ENTRY')
before=previous(664,'candidate/PAIR.json')
prev_record=previous(664,'candidate/ENTRY.json')
assert base['prior_client']==cg0['held']==before['artifacts']['cgamex86.dll']
assert base['prior_console']==prev_record['artifacts']['console.log']
assert base['prior_game']==before['artifacts']['qagamex86.dll']==prior['game']
assert base['active_src']==active and base['active_tools']==tools
assert base['parent']==client['parent']==pair['parent']==parent
assert base['input_files']==260 and len(base['objects'])==33
assert base['guard']['unit']==['cg_view.c.json'] and unit==client['unit']
assert client['base']==pin(lf((docs/'BASE.json').read_bytes())) and client['control']==pin(lf((docs/'CONTROL.json').read_bytes()))
assert client['toolchain']==cg0['toolchain']==prior['toolchain']
assert cg0['normalized']['sha256']=='953a9e149a312c946cbedb654065bfa25cec0365f9c8ff0560ba83145a510d0f'
assert not any(v['exit_code']for v in [cg0['link'],client['link'],client['compiled'],guard['build'],guard['run']])
assert len(client['reused'])==32 and client['source_files']==36 and not client['warnings']
assert client['exports']==['dllEntry','vmMain'] and client['machine']=='x86'
assert guard['engine_release_not_observed'] and guard['simulated_filesystem'] and len(guard['observations'])==3
assert guard['guard']==client['guard'] and base['guard']['after']==client['guard']['sha256']==load('audio-a86/pins')['guard']
assert client['dll']==pair['artifacts']['cgamex86.dll'] and client['dll']['sha256']=='d98d4dcc753ca74e80778797aefb7590e2a7c82d3a837dda857b3c305f6e9178'
assert pair['artifacts']==before['artifacts']|{'cgamex86.dll':client['dll']}
assert pair['settings']==before['settings']|dict(cg_e0330Route='maps/training.bsp')
assert pair['candidate']==record['src']==pair['production_src_tree']==active
assert pair['question']==pin(lf((docs/'LIVE_QUESTION.txt').read_bytes()))
assert pair['observer_receipt']==pin(lf((docs/'CGAME.json').read_bytes()))
assert pair['observer_abi']['result']==prior['abi'] and not pair['observer_abi']['status']
for name,v in load('REVIEW_INPUTS').items():assert pin(lf((docs/name).read_bytes()))=={k:v[k]for k in ('bytes','sha256')}
assert pair['artifacts']==record['inputs'] and record['subject']==prior['game']
assert record['whole_training'] and record['clean_handover'] and all(record['checks'].values())
assert record['sv_fps']==20 and record['origin']==950 and record['range_passed']
assert record['controller_interruptions'] is not None and record['course_driver_exit']==1 and record['range_driver_exit']==0
assert record['maps']==['training','us_intro','pathfinder'] and not record['pathfinder_gsc']
assert len(record['server_starts'])==2 and len(record['ui_clicks'])==3
assert record['training']['done']==11 and record['transfer']['status']=='first_wake' and not record['failure']
assert record['updates']==28 and len(record['owners'])==len(record['ended_presentations'])==7
assert len(record['retired'])==9 and record['instructor']['transaction']==2
assert record['prior_replay']==prev_record['replay']['count']==143 and record['replay']['count']==0
assert record['guard']['training']['steps']==record['training']['last_seq']==sum(record['consumed'].values())
assert record['guard']['matched_prefix']==0 and record['guard']['completions']==20
assert record['guard']['intro']['steps']==0 and record['voice_delivery']['briefing']==20
assert record['guard']['times']['queue']==record['queue_pathfinder']
summary=dict(experiment='E0667',iteration=665,parent=parent,src_tree=active,tools_tree=tools,source_sha256=prior['source_sha256'],
    files=[],game=prior['game'],game_inputs=prior['game_inputs'],toolchain=prior['toolchain'],flags=prior['flags'],abi=prior['abi'],
    previous_client=cg0['held'],guarded_client=client['dll'],client_normalized=client['normalized'],unit=unit,reused=32,
    guard=base['guard'],control=cg0['normalized'],component=guard['observations'],live=record['guard'],console=record['artifacts']['console.log'],
    first=record['transfer'],parent_game_evidence=pin(lf((prior_ev/'BUILD_INPUTS.json').read_bytes())),
    trial=pair['trial'],modules=pair['artifacts'],brief_replayed=0,whole_training=True,clean_handover=True,
    course=record['route']['course_complete'],transition=record['training']['completed']['11'],
    instructor=record['instructor'],save_refusals=record['save_refusals'],observed_only=True,
    range_passed=True,pathfinder_gsc=False,gameplay_performance_accepted=False,
    receipts={name:pin(lf((docs/name).read_bytes()).rstrip()+b'\n')for name in proofs})
if opts.record_local:
    assert docs==w and rev('HEAD')==parent
    check_base()
    for name,p in pair['files'].items():assert seal(root/p)==pair['artifacts'][name]
    assert seal(root/'build/native-campaign-runtime'/trial/'profile/main/console.log')==summary['console']
    assert seal(source/inc)==client['guard']==seal(old593/inc)
    group={p.relative_to(source).as_posix():seal(p)for p in source.rglob('*')if p.is_file()}
    before={k:seal(cgs/k) for k in group}
    assert group==read(w/'inputs-local.json')['staged'] and len(group)==36
    assert group[unit]==before[unit] and [k for k in group if group[k]!=before[k]]==[inc]
    assert aggregate(before)==base['previous_view']
    assert aggregate(group)==client['local']==base['changed_view']
    current={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
    assert len(current)==1870 and aggregate(current)==prior['source_sha256']
    old=read(prev/'ordinary-inputs.json')['game']
    assert aggregate(old)==prior['game_inputs'] and all(seal(root/p)==v for p,v in old.items())
    assert opts.dll and seal(opts.dll)==client['dll']
if opts.dll:
    raw=opts.dll.read_bytes()
    norm,stamp,offsets=image(raw)
    assert stamp and pin(raw)==client['dll'] and pin(norm)==client['normalized']
    print('CGAME',pin(raw),offsets,'normalized',pin(norm))
if opts.record_local:write(docs/'BUILD_INPUTS.json',summary)
else:assert summary==load('BUILD_INPUTS')
print('E0667 PASS',active,tools,len(proofs),'reports. Guarded Training, 20 replies, no observed replay or Pathfinder GSC.')

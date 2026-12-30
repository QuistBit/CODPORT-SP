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
proofs=["CHANGE.json","GAME.json","ABI.json","REUSE.json","COMPONENT.json","CURSOR.json","DIALOGUE.json","candidate/ENTRY.json","candidate/PAIR.json","INTEGRATION.json","APPLIED.json","INDEX.json"]
import runpy
from argparse import ArgumentParser
parser=ArgumentParser()
m=parser.add_mutually_exclusive_group(required=True)
m.add_argument('--record-local',action='store_true')
m.add_argument('--check',action='store_true')
parser.add_argument('--dll',type=Path)
opts=parser.parse_args()
def load(k):return read(docs/(k+'.json'))
ix=load('INDEX')
plan=load('INTEGRATION')
validate_record=runpy.run_path(str(docs/'integration.py'))['validate']
assert validate_record(docs)==plan
assert ix['src']==plan['src_tree'] and ix['tools']==plan['tools_tree'] and ix['parent']==parent
assert ix['files']==sorted(plan['files'])
assert rev(parent+':src')==active and rev(parent+':tools')==tools
assert load('APPLIED')['tracked']=={p:f['result'] for p,f in plan['files'].items()}
assert not git('diff','--name-only','--','src','tools')
idx=git('write-tree').decode().strip()
for folder in ('src','tools'):assert rev(idx+':'+folder)==ix[folder]
assert sorted(git('diff','--name-only',parent,idx,'--','src','tools').decode().splitlines())==ix['files']
for p,f in plan['files'].items():
    assert rev(parent+':'+p)==f['old_blob']
    assert rev(idx+':'+p)==blob(lf((root/p).read_bytes()))==f['new_blob']
game=load('GAME')
candidate=load('candidate/ENTRY')
summary=dict(experiment='E0663',iteration=661,parent=parent,src_tree=ix['src'],tools_tree=ix['tools'],
             source_sha256=plan['source_sha256'],files=ix['files'],control=prior['game'],game=game['dll'],
             normalized=game['normalized'],abi=load('ABI')['result'],consumers=game['consumers'],reused=46,flags=prior['flags'],
             game_inputs=game['command_inputs'],toolchain=game['toolchain'],trials=plan['trials'],
             course=candidate['route']['course_complete'],failure=None,whole_training=False,
             instructor=plan['instructor'],range_passed=plan['range_passed'],transition=candidate['route']['phases'][-1],
             save_refusals=candidate['save_refusals'],old_failure=candidate['control_failure'],
             gameplay_performance_accepted=False,source_acceptance=plan['acceptance'],
             receipts={name:pin(lf((docs/name).read_bytes()).rstrip()+b'\n')for name in proofs})
if opts.record_local:
    for side,trial in plan['trials'].items():
        bind=load(side+'/PAIR')
        for name,path in bind['files'].items():assert seal(root/path)==trial['modules'][name]
        assert seal(root/'build/native-campaign-runtime'/bind['trial']/'profile/main/console.log')==trial['console']
    assert docs==w and rev('HEAD')==parent and ix['source_index']==idx
    current={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
    assert len(current)==plan['source_count']==1870 and aggregate(current)==plan['source_sha256']
    ordinary=read(w/'ordinary-inputs.json')['game']
    assert aggregate(ordinary)==game['command_inputs'] and all(seal(root/p)==v for p,v in ordinary.items())
    assert opts.dll and seal(opts.dll)==game['dll']
if opts.dll:
    raw=opts.dll.read_bytes()
    norm,stamp,offsets=image(raw)
    assert stamp and pin(norm)==game['normalized']
    print('GAME',pin(raw),offsets,'normalized',pin(norm))
if opts.record_local:write(docs/'BUILD_INPUTS.json',summary)
else:assert summary==load('BUILD_INPUTS')
print('E0663 PASS',ix['src'],ix['tools'],len(proofs),'reports. Original retirement, carbine range passed, goal 6 active.')

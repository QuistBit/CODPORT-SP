"""Cross-check E0662. Run from repository root with --check [--dll PATH]."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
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

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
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
proofs=["CHANGE.json","GAME.json","ABI.json","REUSE.json","WORKERS.json","SUPPLEMENT.json","PATCHES.json","REVIEW.json","candidate/ENTRY.json","candidate/PAIR.json","TRACE_GAME.json","TRACE_ABI.json","OBSERVER.json","observer/ENTRY.json","observer/PAIR.json","BOUNDARY.json","INTEGRATION.json","APPLIED.json","INDEX.json","STOCK.json"]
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
stock=load('STOCK')
assert stock['exit_code']==0 and stock['index']==ix
assert stock['results']==read(prior_ev/'STOCK.json')['results'] and len(stock['results'])==7
boundary=load('BOUNDARY')
assert boundary['source_index']==ix['source_index']
assert boundary['A65']['cases']==336 and boundary['A65']['choices']==[0,56,56,56,56,0]
assert boundary['A65']['replay']==plan['trials']['observer']['console']['sha256']
assert boundary['X68']['nodes']==2078 and not boundary['weight_resets'] and boundary['set_anim_reset_count'] is None
for owner,folder in [('X68','x68'),('A65','audio-a65')]:
    for k,h in boundary[owner]['files'].items():assert pin(lf((docs/folder/k).read_bytes()).rstrip()+b'\n')==h,k
prior=read(prior_ev/'BUILD_INPUTS.json')
game=load('GAME')
candidate=load('candidate/ENTRY')
trace=load('observer/ENTRY')
summary=dict(experiment='E0662',iteration=660,parent=parent,src_tree=ix['src'],tools_tree=ix['tools'],
             source_sha256=plan['source_sha256'],files=ix['files'],control=prior['game'],game=game['dll'],
             normalized=game['normalized'],abi=load('ABI')['result'],consumer=host,reused=59,flags=prior['flags'],
             game_inputs=game['command_inputs'],toolchain=game['toolchain'],trials=plan['trials'],old_gate=plan['gate'],
             course=candidate['route']['course_complete'],failure=plan['next_failure'],whole_training=False,
             observer_audit=trace['audit'],observer_only=True,reset_limit=boundary['unobserved'],
             explicit_copy_accounting=dict(per_private_set_weight=64,per_staged_set_weight=132992,
             private=84*64,former=84*132992,unchanged_set_anim=56*132992,allocation_each=66496),
             gameplay_performance_accepted=False,source_acceptance='Scoped ordinary early animation VM admission. Course completed. Phase 6 remains open.',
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
    assert load('STOCK')['output']==seal(w/'stock.log')
    assert opts.dll and seal(opts.dll)==game['dll']
if opts.dll:
    raw=opts.dll.read_bytes()
    norm,stamp,offsets=image(raw)
    assert stamp and pin(norm)==game['normalized']
    print('GAME',pin(raw),offsets,'normalized',pin(norm))
if opts.record_local:write(docs/'BUILD_INPUTS.json',summary)
else:assert summary==load('BUILD_INPUTS')
print('E0662 PASS',ix['src'],ix['tools'],len(proofs),'reports. Old phase 1 gate passed, phase 6 at 199950 ms remains open.')

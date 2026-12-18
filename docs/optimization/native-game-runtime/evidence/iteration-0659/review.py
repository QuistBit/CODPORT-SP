"""Cross-check E0661. Run from repository root with --check [--dll PATH]."""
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
proofs=["REVIEW.json","PRIOR.json","CONTROL.json","CHANGE.json","GAME.json","REUSE.json","ABI.json","PRIVATE.json","ASAN.json","SELECTOR.json","DISPATCH.json","COST_BUILD.json","COST.json","OWNER_REVIEW.json","OWNERS.json","INTEGRATION.json","APPLIED.json","INDEX.json","STOCK.json","baseline/PAIR.json","baseline/ENTRY.json","candidate/PAIR.json","candidate/ENTRY.json"]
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
prior=load('PRIOR')
game=load('GAME')
control=load('CONTROL')
assert plan['parent']==ix['parent']==game['parent']==parent
assert plan['src_tree']==ix['src']==game['src_tree']=='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
assert plan['tools_tree']==ix['tools']=='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
assert plan['source_sha256']['sha256']=='b4bcce0d1f4ccb50d2e5851fdd8d450a482b3a14015f5b7d8474bc5e4e7b669a'

assert rev(parent+':src')==plan['parent_src']==prior['src']
assert rev(parent+':tools')==plan['parent_tools']==prior['tools']
assert sorted(plan['files'])==ix['files']==sorted([aim,weight,'tools/tests/xanim_game_command_test.c'])
assert load('APPLIED')['tracked']=={p:f['result'] for p,f in plan['files'].items()}
assert not git('diff','--name-only','--','src','tools')
idx=git('write-tree').decode().strip()
for folder in ('src','tools'):assert rev(idx+':'+folder)==ix[folder]
assert sorted(git('diff','--name-only',parent,idx,'--','src','tools').decode().splitlines())==ix['files']
for p,f in plan['files'].items():
    assert rev(parent+':'+p)==f['old_blob']
    assert rev(idx+':'+p)==blob(lf((root/p).read_bytes()))==f['new_blob']
assert prior['translation_units']==60 and prior['local_inputs']==1011
assert prior['changed_consumers']=={aim:[host],weight:[host]}
assert prior['old_dll']==control['original'] and game['consumer']==host
assert game['command_inputs']==plan['game_inputs']
assert game['toolchain']==aggregate(control['toolchain'])==control['receipt']['inputs']['toolchain']==plan['toolchain']
assert game['reused_count']==len(load('REUSE'))==59
assert game['reused']==aggregate(load('REUSE')) and game['files']==387
assert not game['changed_headers_warnings'] and game['warning_sites_subset_of_prior_group']
assert game['dll']==plan['game']==load('ABI')['inputs']['qagamex86.dll']
assert load('ABI')['exit_code']==game['compile']['exit_code']==game['link']['exit_code']==0
assert game['machine']=='x86' and game['exports']==['dllEntry','vmMain']
assert sum(game['warnings'].values())==2077
assert load('STOCK')['index']==ix and load('STOCK')['exit_code']==0 and load('STOCK')['retail']==False
assert '12960 paired-clock' in load('STOCK')['results'][1]
assert load('DISPATCH')['reference']==plan['driver']==prior['excluded_test']
assert load('DISPATCH')['proposal_checks']==5
assert load('DISPATCH')['result'].strip()=='\n'.join(load('STOCK')['results'][-3:])
assert {k:r['private'] for k,r in load('SELECTOR')['observed'].items()}=={'host':True,'reference':False,'reference-game-flags':False}
assert load('PRIVATE')['transaction']==load('ASAN')['transaction']=='cases=532 commits=24 refusals=484 synthetic_epoch_only=24 block=266008'
assert load('PRIVATE')['kernel'].startswith('pairs=682 passes=286 denials=396 batches=12 ')
for name,num in [('aim',24),('prone',20)]:
    o=load('OWNERS')[name]
    assert o['runs']==num and o['identical_results'] and len(o['cases'])*2==num
    assert [a['side']for a in o['results']]==['stock','private']
    assert all(a['compile']==a['run']==0 for a in o['results'])
cost=[]
for row in load('COST')['rows']:
    count=row['calls_per_side']
    assert row['bytes_per_side']==[132992*count,64*count]
    assert row['allocation_request_each']==66496
    assert len(row['pairs'])==row['private_lower_wall_count']==8
    cost.append(dict(calls=count,actors=row['actors'],sync=row['sync'],median_ms=[q['median']for q in row['qpc_ms']]))
assert len(cost)==3
live={}
for side,src,module in [('baseline',prior['src'],prior['old_dll']),('candidate',ix['src'],game['dll'])]:
    bind=load(side+'/PAIR')
    r=load(side+'/ENTRY')
    assert bind['side']==side==r['arm'] and r['src']==src
    assert r['subject']==module==bind['artifacts']['qagamex86.dll']
    assert bind['observer_abi']['status']==0 and bind['observer_abi']['result']==load('ABI')['result']
    assert r['origin']==950 and r['sv_fps']==20 and r['final']==[3,3,3,4]
    assert all(r['checks'].values()) and r['gate_completed'] and not r['successful_update_observed']
    assert not r['reports_397'] and not r['reports_398'] and not r['whole_training']
    assert not r['wall_performance_accepted'] and r['save_refusals']==3
    assert not r['process']['terminated'] and r['process']['exit_code']==0 and r['process']['owned_child_reaped']
    f=r['refusal']
    assert {k:f[k]for k in plan['shared_boundary']}==plan['shared_boundary']
    assert [c['method']for c in f['earlier_same_tick']]==[3,4]
    assert all(c['owner']==f['slot'] and c['tick']==f['tick']for c in f['earlier_same_tick'])
    live[side]=dict(src=src,modules=bind['artifacts'],console=r['artifacts']['console.log'],owner=f['slot'],tick=f['tick'],logical=f['logical'],exit_code=r['process']['exit_code'])
    if opts.record_local:
        for name,path in bind['files'].items():assert seal(root/path)==bind['artifacts'][name]
        assert seal(root/'build/native-campaign-runtime'/bind['trial']/'profile/main/console.log')==live[side]['console']
assert [k for k,m in live['baseline']['modules'].items()if m!=live['candidate']['modules'][k]]==['qagamex86.dll']
assert [v['owner']for v in live.values()]==[222,141]
summary=dict(experiment='E0661',iteration=659,parent=parent,src_tree=ix['src'],tools_tree=ix['tools'],
             source_sha256=plan['source_sha256'],files=ix['files'],control=control['original'],game=game['dll'],
             normalized=game['normalized'],abi=load('ABI')['result'],consumer=host,reused=59,flags=prior['groups'],
             game_inputs=game['command_inputs'],toolchain=game['toolchain'],trials=live,shared_boundary=plan['shared_boundary'],
             transaction=load('PRIVATE')['transaction'],cost_fixture=cost,private_in_live_verified=False,
             gameplay_performance_accepted=False,source_acceptance='Scoped private clone only. Live update denied in both ordinary GAME builds.',
             receipts={name:pin(lf((docs/name).read_bytes()).rstrip()+b'\n')for name in proofs})
if opts.record_local:
    assert docs==w and rev('HEAD')==parent and ix['source_index']==idx
    current={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
    assert len(current)==plan['src_paths']==1870 and aggregate(current)==plan['source_sha256']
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
print('E0661 PASS',ix['src'],ix['tools'],len(proofs),'receipts, live update blocked on slot 222 / 141')

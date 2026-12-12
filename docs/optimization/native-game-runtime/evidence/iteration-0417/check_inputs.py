from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0417').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1910
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==15 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='078a0313f9d23def3d00c8617e5a82e6e97f287b7b3bbc3e206df9c7f3ec70d0'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0419','parent':'1d0452509e32322a860260c64dfc7253c98fc0d9','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game','botlib','renderer','splines','wolf']:
    dest=w/('game-final' if name=='game' else 'engine-paired')
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
for k in ['plain','asan']:
    inputs={}
    deps=list((w/('paired-'+k)/'deps').glob('*.json'))
    assert len(deps)==6
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    for name in ['host.c','engine.c','candidate-src/src/game/bg_cod1_vehicle_resources14.h','candidate-src/src/game/bg_cod1_vehicle14.h','candidate-src/src/game/cod1_gsc/gsc_fixture.c','candidate-src/src/game/cod1_gsc/gsc_vm_animation_namespace.inc','extracted.inc','frame.inc','life.inc','session_fixture.inc','model_fixture.inc','dispatch.inc',
                 'candidate-src/src/game/g_syscalls.c','candidate-src/src/game/cod1_gsc/gsc_session.c',
                 'candidate-src/src/server/sv_cod1_dobj.inc']:
        assert name in inputs,name
    assert 'driver.inc' in inputs
    for path in source['changed']:
        if 'candidate-src/'+path in inputs:assert inputs['candidate-src/'+path]==source['changed'][path]
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert inputs['candidate-src/src/server/sv_cod1_script_playback.inc']==source['changed']['src/server/sv_cod1_script_playback.inc']
    assert {'candidate-src/src/server/sv_cod1_play_api.inc','candidate-src/src/game/gsc_host/g_cod1_entity_playback.inc','candidate-src/src/qcommon/cod1_actor_generic_clock14.h'}<=inputs.keys()
    assert b'C4013' not in log and b'error C' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==160 and lines[-2].endswith('alloc=192 free=192')
for b in (0,1):
    for k in range(8):
        assert sum(t.startswith(f'backend={b} case={k} ') for t in lines)==1
for key,count in [('woken=1',18),('woken=0',8),('payload=end',8),('payload=detach player',18),('current tick=',22),
                  ('slice stage=2 next=145',8),('slice stage=3 next=144',8),('late=1',2),
                  ('clock prepare=134 step=136',4),('clock prepare=99 step=99',2),('clock prepare=99 step=100',6),
                  ('clock prepare=198 step=198',2),('clock prepare=198 step=199',2),('wire 288 2304 144 266240',16)]:
    assert sum(key in t for t in lines)==count,key
baseline=(w.parent/'iteration-0412/uninterrupted.bin').read_bytes()
old=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0412/uninterrupted.json').read_bytes())
swap=json.loads((w.parent/'iteration-0415'/'swap.json').read_bytes())
assert pin(baseline)['sha256']==swap['trace_sha256']==old['trace_sha256']
assert swap['events']==old['events'] and swap['steps']==136
assert swap['swap']==[2,3,12,19,36107]
assert len(baseline[168:])==136*88
for k in ('plain','asan'):
    for j in range(4):
        p=w/('paired-'+k)/f'trajectory{j}.bin'
        assert p.read_bytes()==baseline[168:]
r['projection']={'ticks':134,'steps':136,'traces_per_mode':4,'original_with_initial':pin(baseline),'steps_only':pin(baseline[168:])}
scheduler=json.loads((w/'scheduler.json').read_bytes())
assert scheduler['trace_sha256']==old['trace_sha256'] and scheduler['events']==old['events']
assert scheduler['wrappers']=={'0x449d50':571,'0x449d20':439}
assert scheduler['returns']==[[99,2,145],[99,3,144]]
extract=(w/'extracted.inc').read_text()
h=s/'src/game/gsc_host'
for key,begin,end in [('g_cod1_gsc_test.c','/* The sealed request','#include "g_cod1_actor_methods_game.inc"'),
                      ('../g_cod1_entity_host.h','} GscTreeModel;','#include "g_cod1_actor.h"'),
                      ('g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'),
                      ('g_cod1_entity_host.c','static int ScriptSetModelReady','const GscEntityAccessHost *G_Cod1EntityAccessHost')]:
    raw=(h/key).read_text(encoding="utf-8")
    start=raw.index(begin)
    assert extract.count(raw[start:raw.index(end,start)].rstrip())==1
raw=(s/'src/server/sv_game.c').read_text(encoding="utf-8")
pos=raw.index('\tcase G_COD1_DOBJ_PLAYBACK:')
assert (w/'dispatch.inc').read_text().count(raw[pos:raw.index('\tcase G_COD1_DOBJ_SCRIPT_MODEL:',pos)].rstrip())==1
for file,left,right,dest in [
        ('g_cod1_native_thread_frame.inc','typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;','#include "g_cod1_trigger_queue_host.inc"','driver.inc'),
        ('g_cod1_map_animation_namespace.inc','/* Only a certified map','static int GscMapAnimationNamespace(','host.c')]:
    raw=(h/file).read_text(encoding="utf-8")
    n=raw.index(left)
    assert (w/dest).read_text().count(raw[n:raw.index(right,n)].rstrip())==1
for name in ['frame.inc','session_fixture.inc']:
    assert (w/name).read_bytes()==(w.parent/'iteration-0411'/name).read_bytes()
life=(w/'life.inc').read_text(encoding="utf-8")
for name,patterns in {
    'g_utils.c':['void G_FreeEntity( gentity_t *ed ) {','gentity_t *G_Spawn( void ) {','void G_InitGentity( gentity_t *e ) {'],
    'g_spawn.c':['qboolean G_CallSpawn( gentity_t *ent ) {'],
    'g_cod1_mapspawn.h':['static void SP_cod1_script_model( '],
    'gsc_host/g_cod1_entity_host.c':['int G_Cod1ScriptTreeBeforeClear(','void G_Cod1EntityBorn( gentity_t *ent ) {','int G_Cod1EntityFree( const GscEntityRef *input ) {','static int ActorEngineSceneCleanup( void ) {','void G_Cod1EntityMapEnd( void ) {','void G_Cod1EntityMapBegin( void ) {','static int EntitySpawnWithFlags( void *user,'],
    'gsc_host/g_cod1_entity_delete.inc':['static int EntityDeleteInvoke(']
}.items():
    raw=(s/'src/game'/name).read_text(encoding='utf-8')
    for item in patterns:
        pos=raw.index(item)
        assert life.count(raw[pos:raw.index('\n}',pos)+2])==1,item
assert '#define COD1_GSC_TEST_WIP 1' in life and '/DCHECK_COMMIT' in (w/'probe.cmd').read_text()
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
assets=sorted(p.relative_to(w).as_posix() for p in (w/'vfs').rglob('*') if p.is_file())
assert len(assets)==6
for path in ['first.atr','second.atr',*assets]:
    raw=(w/path).read_bytes()
    if path.startswith('vfs/xanim/'):
        assert raw==(w.parent/'iteration-0415'/Path(path).name).read_bytes()
    else:assert raw==(w.parent/('iteration-0404' if path.endswith('.atr') else 'iteration-0405')/path).read_bytes()
    r['inputs'][path]=pin(raw)
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['../iteration-0386/build_proposal_engine.py','paired-plain.txt','paired-asan.txt','../iteration-0386/location_abi_probe.c','check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','check_abi82.exe','abi.exe','engine-paired/bin/WolfSP.exe','paired-plain/test.exe','paired-asan/test.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['engine-paired/bin/WolfSP.exe'])
write(w/'BUILD_INPUTS.json',r)

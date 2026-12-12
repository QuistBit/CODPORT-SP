from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0415').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1908
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==2 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='ca407e892095a07193853aa6f9e3873411e22d51b22caf1e6fa8b1c104006c46'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0417','parent':'82f5f4b31f9271a10718ac368146fd4cae83ae33','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['botlib','renderer','splines','wolf']:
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
    assert inputs['candidate-src/src/server/sv_cod1_dobj.inc']==source['changed']['src/server/sv_cod1_dobj.inc']
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert inputs['candidate-src/src/server/sv_cod1_script_playback.inc']==source['changed']['src/server/sv_cod1_script_playback.inc']
    assert {'bridge.h','normal.h','candidate-src/src/qcommon/cod1_actor_generic_clock14.h'}<=inputs.keys()
    retry=w/('paired-'+k)/'retry.log'
    if retry.exists():
        data=retry.read_bytes()
        assert data.count(b'warning C4090')==data.count(b'warning C')==2
        assert b'error' not in data
        for name in ['g_syscalls','gsc_fixture','gsc_session','gsc_native_imports']:
            obj=retry.parent/(name+'.obj')
            r['inputs'][obj.relative_to(w).as_posix()]=pin(obj.read_bytes())
    assert b'C4013' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==96 and lines[-2].endswith('alloc=120 free=120')
assert sum(t.startswith('clock prepare=134 step=136') for t in lines)==8
assert sum(t.startswith('clock prepare=99 step=99') for t in lines)==4
assert sum(t.startswith('clock prepare=99 step=100') for t in lines)==4
for b in (0,1):
    for k in range(8):
        assert sum(t.startswith(f'backend={b} case={k} ') for t in lines)==1
for key,count in [('woken=1',20),('woken=0',12),('payload=end',16),('payload=detach player',16)]:
    assert sum(key in t for t in lines)==count
baseline=(w.parent/'iteration-0412/uninterrupted.bin').read_bytes()
old=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0412/uninterrupted.json').read_bytes())
swap=json.loads((w/'swap.json').read_bytes())
assert pin(baseline)['sha256']==swap['trace_sha256']==old['trace_sha256']
assert swap['events']==old['events'] and swap['steps']==136
assert swap['swap']==[2,3,12,19,36107]
assert len(baseline[168:])==136*88
for k in ('plain','asan'):
    for j in range(8):
        p=w/('paired-'+k)/f'trajectory{j}.bin'
        assert p.read_bytes()==baseline[168:]
r['projection']={'ticks':134,'steps':136,'traces_per_mode':8,'original_with_initial':pin(baseline),'steps_only':pin(baseline[168:])}
for case in ['replace','empty','detach','reuse','held']:
    data=json.loads((w/(case+'.json')).read_bytes())
    assert data['owner']==36107 and data['slot']==144
    assert data['trace'][-1]['reclaimed']==1 and not data['trace'][-1]['token']
    if case in ('reuse','held'):
        assert data['trace'][-2]['server'][2]==(36107 if case=='reuse' else 10902)
    assert data['trace'][-1]['record']==(case=='detach')
extract=(w/'extracted.inc').read_text()
h=s/'src/game/gsc_host'
for key,begin,end in [('g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'),
                      ('g_cod1_entity_host.c','static int ScriptSetModelReady','const GscEntityAccessHost *G_Cod1EntityAccessHost')]:
    raw=(h/key).read_text(encoding="utf-8")
    start=raw.index(begin)
    assert extract.count(raw[start:raw.index(end,start)].rstrip())==1
for name in ['life.inc','dispatch.inc','frame.inc','session_fixture.inc']:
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
prior=w.parent/'iteration-0414'
saved=json.loads((prior/'BUILD_INPUTS.json').read_bytes())
for name in ['extracted.inc','normal.h','player_landing_roll','parachute_idleA']:
    raw=(w/name).read_bytes()
    assert raw==(prior/name).read_bytes()
    r['inputs'][name]=pin(raw)
for name in ['game-final/bin/qagamex86.dll','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll']:
    assert pin((prior/name).read_bytes())==saved['artifacts'][name]
r['reuse_E0416']={'game':saved['artifacts']['game-final/bin/qagamex86.dll'],'cgame':saved['artifacts']['../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll'],'abi':[80,59]}
assets=sorted(p.relative_to(w).as_posix() for p in (w/'vfs').rglob('*') if p.is_file())
assert len(assets)==4
for path in ['first.atr','second.atr',*assets]:
    raw=(w/path).read_bytes()
    assert raw==(w.parent/('iteration-0404' if path.endswith('.atr') else 'iteration-0405')/path).read_bytes()
    r['inputs'][path]=pin(raw)
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['../iteration-0386/build_proposal_engine.py','paired-plain.txt','paired-asan.txt','replace.json','empty.json','detach.json','reuse.json','held.json','swap.json']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['engine-paired/bin/WolfSP.exe','paired-plain/test.exe','paired-asan/test.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['engine-paired/bin/WolfSP.exe'])
write(w/'BUILD_INPUTS.json',r)

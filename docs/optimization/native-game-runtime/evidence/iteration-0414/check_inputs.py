from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0414').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==3 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='f13b9f0d7ad22d3d97be2400d5920c3cadee160c75cfff1806a0172e3ba6b9e5'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0416','parent':'b64b2fb1b2bb57d45fe8c69416041e720a4149b7','source':source,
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
    assert inputs['candidate-src/src/server/sv_cod1_dobj.inc']==source['changed']['src/server/sv_cod1_dobj.inc']
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    if k=='plain' and (w/'paired-plain/retry.log').exists():
        retry=(w/'paired-plain/retry.log').read_bytes()
        assert b'warning C' not in retry and b'error' not in retry
    assert b'C4013' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==80 and lines[-2].endswith('alloc=80 free=80')
for b in (0,1):
    for k in range(11):
        assert sum(t.startswith(f'backend={b} case={k} ') for t in lines)==1
    for k in [4,5,8,10]:
        assert sum(f'refusal {b} {k} ' in t for t in lines)==1
assert sum('mode=0 model=' in t and 'tree=0 links=2 requests=1' in t for t in lines)==2
assert sum('trees=0/1 requests=1' in t for t in lines)==2
assert sum('trees=1/0 requests=2' in t for t in lines)==2
assert (w/'field-plain.txt').read_bytes()==(w/'field-asan.txt').read_bytes()
result=(w/'field-plain.txt').read_text().splitlines()
for b in (0,1):
    assert result[3*b]==f'tree={b+1} rows=12 entries=7 starts=4 stops=3 rejected=28 late=0'
    assert result[3*b+1].startswith('physical=6 links=4 unlinks=2 drops=2 resets=1 ')
for file in ['field.c','player_landing_roll','parachute_idleA','normal.h']:
    data=(w/file).read_bytes()
    assert data==(w.parent/'iteration-0413'/file).read_bytes()
    r['inputs'][file]=pin(data)
for mode in ('field-plain','field-asan'):
    root=w/mode
    deps=list(root.glob('*.json'))
    assert len(deps)==2
    items={}
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                items[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    for name in ['g_syscalls','gsc_fixture','gsc_session','gsc_native_imports']:
        obj=w/('paired-'+mode.split('-')[1])/(name+'.obj')
        items[obj.relative_to(w).as_posix()]=pin(obj.read_bytes())
    assert items['candidate-src/src/server/sv_cod1_dobj.inc']==source['changed']['src/server/sv_cod1_dobj.inc']
    assert items['extracted.inc']==pin((w/'extracted.inc').read_bytes())
    assert b'C4013' not in (root/'compile.log').read_bytes()
    r['components'][mode]={'tu':len(deps),'local_inputs_with_reused_objects':len(items),'inputs':aggregate(items)}
    write(w/(mode+'-inputs.json'),items)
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
assert 'GAME=80 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0' in (w/'ABI_PAIR.txt').read_text()
assert 'PASS configured GAME ABI=80' in (w/'ABI_CHECKED.txt').read_text()
assets=sorted(p.relative_to(w).as_posix() for p in (w/'vfs').rglob('*') if p.is_file())
assert len(assets)==4
for path in ['first.atr','second.atr',*assets]:
    raw=(w/path).read_bytes()
    assert raw==(w.parent/('iteration-0404' if path.endswith('.atr') else 'iteration-0405')/path).read_bytes()
    r['inputs'][path]=pin(raw)
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['../iteration-0386/build_proposal_engine.py','../iteration-0386/location_abi_probe.c','check_abi80.c','paired-plain.txt','paired-asan.txt','field-plain.txt','field-asan.txt','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','field-plain/field.exe','field-asan/field.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)

from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0411').resolve()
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
assert source['source_hash_set']['sha256']=='1c0c6d3eaf372d45c63af5d7a5b10fdcb74992cde3dd1ac8f977a9a706d64e33'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0413','parent':'d1253b380028d9a86c364bc6ac786f77fdc8b347','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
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
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert b'C4013' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
all_lines=(w/'paired-plain.txt').read_text().splitlines()
baseline=json.loads((w/'BASELINE.json').read_bytes())
original=json.loads((w/'ORIGINAL.json').read_bytes())
assert baseline['exe']==pin((w/'baseline/test.exe').read_bytes())
assert baseline['result']==pin((w/'baseline/paired-plain.txt').read_bytes())
old=(w/'baseline/paired-plain.txt').read_text().splitlines()
assert len(all_lines)==len(old)==20
assert sum('resets=2' in v for v in old)==7
assert sum('resets=2' in v for v in all_lines)==2
for b in (0,1):
    p=all_lines[b*10:b*10+10]
    assert p[0].startswith('physical=6 links=3 unlinks=2 drops=2 resets=1 ')
    assert p[1]==f'backend={b} case=0 calls=2 births=2 visits=4'
    assert p[2]==f'late backend={b} live=1 linked=0 retained=1'
    assert p[3]=='veto drops=0 server=1 client=1'
    assert old[10*b+3]=='veto drops=1 server=0 client=1' and old[10*b+2].endswith('retained=0')
    assert p[4].startswith('physical=5 links=2 unlinks=2 drops=1 resets=1 ')
    assert p[5]==f'backend={b} case=1 calls=1 births=1 visits=3'
    assert p[6].startswith('physical=5 links=3 unlinks=2 drops=1 resets=1 ')
    assert p[7]==f'backend={b} case=2 calls=1 births=2 visits=3'
    assert p[8].startswith('physical=3 links=2 unlinks=0 drops=0 resets=2 ')
    assert p[9]==f'backend={b} case=3 calls=1 births=1 visits=2'
    for line in p[::2]:
        if 'alloc=' in line:assert line.split('alloc=')[1].split(' ')[0]==line.split('free=')[1]
assert all_lines[-2].endswith('alloc=40 free=40')
rows=original['rows']
assert len(rows)==8 and [row['generation_after'] for row in rows if row['step']=='free']==[4,5]
for x in (3,6):
    assert rows[x]['events']==[67,94,'entity-release'] and rows[x]['held_client']
    assert rows[x+1 if x==6 else 5]['events']==[146,105,90]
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
for path in ['ORIGINAL.json','BASELINE.json','baseline/paired-plain.txt','check_abi80.c','../iteration-0386/location_abi_probe.c','paired-plain.txt','paired-asan.txt','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../iteration-0407/engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
assert r["artifacts"]["../iteration-0407/engine-paired/bin/WolfSP.exe"]["sha256"]=="e26c25171d009a23704d00e1c5d3230d88f84470cd42f701ee98b3b0eb529071"
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)

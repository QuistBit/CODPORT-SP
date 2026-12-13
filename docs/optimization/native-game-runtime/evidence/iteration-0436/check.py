from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0436').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==2 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='7d1bf97f349b83da749152eb892aaf6210a4b2dd06e4079651ff7200384324c2'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0438','parent':'4faef3f3dc60ec13af3fa86088b83a602caeda6a','source':source,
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
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
r['artifacts']['engine']=pin((w.parent/'iteration-0434/engine-paired/bin/WolfSP.exe').read_bytes())
engine=r

d=Path('docs/optimization/native-game-runtime/evidence')
prior=json.loads((d/'iteration-0434/BUILD_INPUTS.json').read_bytes())
assert engine['artifacts']['engine']==prior['artifacts']['engine']
records={}
for mode in ('plain','asan'):
    folder=w/('probe-'+mode)
    log=(folder/'compile.log').read_bytes()
    assert b'warning' not in log and b'error' not in log
    deps=json.loads((folder/'deps.json').read_text(encoding="utf-8-sig"))['Data']
    inputs={}
    for path in [deps['Source']]+deps['Includes']:
        p=Path(path).resolve()
        if p.is_relative_to(s):
            name=p.relative_to(s).as_posix().lower()
            assert pin(p.read_bytes())==files[name]
            inputs['candidate/'+name]=files[name]
        elif p.is_relative_to(w):
            assert p.name in ['probe.c','support.inc']
            inputs[p.name]=pin(p.read_bytes())
        else:
            assert 'microsoft visual studio' in p.as_posix().lower() or 'windows kits' in p.as_posix().lower(),p
    assert all(x in inputs for x in ['probe.c','support.inc']+['candidate/'+k for k in used if k!='src/game/g_client.c']+['candidate/src/game/bg_cod1_entity_link_math.h'])
    records[mode]=dict(inputs=aggregate(inputs),count=len(inputs),binary=pin((folder/'probe.exe').read_bytes()),result=pin((w/('probe-'+mode+'.txt')).read_bytes()))
    write(w/('deps-'+mode+'.json'),inputs)
assert records['plain']['inputs']==records['asan']['inputs']
assert records['plain']['result']==records['asan']['result']
engine['components']=records
engine['inputs']=dict(inputs)
orig=json.loads((w/'ORIGINAL.json').read_bytes())
cg=json.loads((w/'CLIENT.json').read_bytes())
assert pin((w/'samples.bin').read_bytes())==orig['private']
prev=json.loads((d/'iteration-0435/WORLD.json').read_bytes())
assert all(orig[k]==prev[k] for k in ('game','engine'))
assert orig['initialization']==[dict(flags=49152,height=60,calls=[70,66,66],endframe=1,updates=0,cleared=True)]*2
assert orig['vacant_endframe']==0 and orig['unlink_modes']==[[5,4],[1,0],[1,0]]
rows=orig['tail']
assert [r['tail_mode'] for r in rows]==[1,1,2,3,2,5,1,5,0,4,1,1]
assert [r['case'] for r in rows if r['accum_changed']]==['scaled','ordinary_rebind']
assert sum(r['updates'] for r in rows)==sum(r['calls'].count(66) for r in rows)==7
assert cg['cgame']=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
assert [r['case'] for r in cg['rows'] if r['trap251']]==['first','move','held','resume','next']
assert [r['case'] for r in cg['rows'] if r['yaw_pitch_changed']]==['move','next']
log=(w/'probe-plain.txt').read_text().splitlines()
assert log[0].startswith('tail=12 applied=7 unlinks=3 peak=')
assert log[1]=='constructor=guarded activity=expired frame=expired reuse=reset client=retired map=reset private_bytes=48'
peak=float(log[0].split('peak=')[1])
assert peak<.00025
engine['original']=dict(game=orig['game'],engine=orig['engine'],cgame=cg['cgame'],private=orig['private'])
engine['controlled']=dict(spawns=2,tail_modes=len(rows),applied=7,unlink=3,client_calls=len(cg['rows']),trap251=5,private_owner_bytes=48,peak=peak)
engine['helpers_lf']={k:pin((d/k).read_bytes().replace(b'\r\n',b'\n')) for k in ('iteration-0435/methods.py','iteration-0435/world.py','../../evidence/client-audit/prediction/verify.py')}
engine['abi']=[83,59]
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    engine['inputs'][k]=pin((s/k).read_bytes())
for k in ('../iteration-0386/location_abi_probe.c','../iteration-0434/check_abi83.c'):
    engine['inputs'][k]=pin((w/k).read_bytes())
engine['inputs']['build_proposal_game.py']=pin((d/'iteration-0101/build_proposal_game.py').read_bytes())
engine['artifacts']['game']=pin((w/'game-final/bin/qagamex86.dll').read_bytes())
engine['artifacts']['cgame']=pin((w.parent/'iteration-0335/weapon-observer-cgame/bin/cgamex86.dll').read_bytes())
assert engine['artifacts']['cgame']==prior['artifacts']['cgame']
assert b'GAME=83 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=83' in (w/'ABI_CHECKED.txt').read_bytes()
write(w/'BUILD_INPUTS.json',engine)
e=Path(__file__).parent.resolve()
if e!=w:
    for name in ['original.py','ORIGINAL.json','client.py','CLIENT.json','prepare.py','owner.inc','probe.c','probe.cmd','probe-plain.txt','extract.py','game.cmd','ABI_CHECKED.txt','ABI_PAIR.txt','BUILD_INPUTS.json','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(e/name).read_bytes().replace(b'\r\n',b'\n'),name
    import runpy
    runpy.run_path(str(e/'prepare.py'),run_name='verify')
    runpy.run_path(str(e/'extract.py'),run_name='verify')
print('PASS',len(inputs),engine['artifacts']['game'],engine['controlled'])

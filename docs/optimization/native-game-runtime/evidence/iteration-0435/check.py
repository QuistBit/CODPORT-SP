from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0435').resolve()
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
assert source['source_hash_set']['sha256']=='34b8ef233ce4bbdcfef4fc69674fc303ffc07128ed6476f68f9fcb34a7dc6613'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0437','parent':'b5474777853eec192e7e784a413221677467cb8f','source':source,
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
            assert p.name in ['probe.c','baseline.inc','support.inc']
            inputs[p.name]=pin(p.read_bytes())
        else:
            assert 'microsoft visual studio' in p.as_posix().lower() or 'windows kits' in p.as_posix().lower(),p
    assert all(x in inputs for x in ['probe.c','baseline.inc','support.inc']+['candidate/'+k for k in used])
    records[mode]=dict(inputs=aggregate(inputs),count=len(inputs),binary=pin((folder/'probe.exe').read_bytes()),result=pin((w/('probe-'+mode+'.txt')).read_bytes()))
    write(w/('deps-'+mode+'.json'),inputs)
assert records['plain']['inputs']==records['asan']['inputs']
assert records['plain']['result']==records['asan']['result']
engine['components']=records
engine['inputs']=dict(inputs)
world=json.loads((w/'WORLD.json').read_bytes())
assert pin((w/'samples.bin').read_bytes())=={'bytes':world['private_bytes'],'sha256':world['private_sha256']}
runs=world['runs']
assert len(runs)==12 and {(t['tag'],t['implicit'],t['record']) for t in runs}=={(a,b,c) for a in (0,2,7) for b in (0,1) for c in (0,1)}
for t in runs:
    assert t['rotation_only'] and t['detached']
    assert [o['stamp'] for o in t['observations']]==[12,12,13,13]
    assert [o['angle_accumulator_changed'] for o in t['observations']]==[True,True,False,True]
counts={k:sum(t[k] for t in runs) for k in ('parent_reads','pose_requests','compositions','published')}
assert list(counts.values())==[198,132,16,96],counts
engine['controlled_calls']=counts
methods=json.loads((w/'METHODS.json').read_bytes())
assert [r['scale'] for r in methods]==['retained']*3+['cleared','cleared','supplied']
assert [r['vector_parameters'] for r in methods]==[[],[],[2,3],[],[],[2]]
assert [r['relative'] for r in methods]==[True,True,False,True,True,True]
assert all(r['history_changed'] and r['accumulator_changed']==(r['scale']!='cleared') for r in methods)
assert methods[2]['attach_calls']==[93,131] and methods[2]['update_calls']==[120,124,125,126,132,66]
engine['player_methods_compared']=len(methods)
ref=json.loads((w/'REFERENCE.json').read_bytes())
assert max(ref['peak_absolute'].values())<0.00025 and ref['reversed_mismatches']==dict(child_parent=48,tag_parent=32)
rows=(w/'probe-plain.txt').read_text().splitlines()
assert rows[2]=='world comparisons=48 existing=16'
keys='parent inverse local delta position angles player_position previous accum existing vector'.split()
assert len(rows)==len(keys)+3
errors={}
for i,k in enumerate(keys):
    a,b=rows[i+3].split()
    assert int(a)==i and 0<=float(b)<0.00025
    errors[k]=float(b)
engine['peak_absolute']=errors
engine['original']={k:world[k] for k in ('game','engine','private_sha256','private_bytes')}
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
    for name in ['methods.py','METHODS.json','world.py','WORLD.json','math.py','REFERENCE.json','prepare.py','transform.inc','probe.c','probe.cmd','probe-plain.txt','extract.py','game.cmd','ABI_CHECKED.txt','ABI_PAIR.txt','BUILD_INPUTS.json','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(e/name).read_bytes().replace(b'\r\n',b'\n'),name
    import runpy
    runpy.run_path(str(e/'prepare.py'),run_name='verify')
    runpy.run_path(str(e/'extract.py'),run_name='verify')
print('PASS',len(inputs),engine['artifacts']['game'],counts)

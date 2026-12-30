from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0437').resolve()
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
assert len(source['changed'])==4 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='aebc23af7759070775e95ef766cbb1af81ca88a612d5fd232b5413efe8b5195b'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0439','parent':'24ad307d174adf6f8739e9bfa736b0482efa5e2d','source':source,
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
j=w/'joint'
prev=w.parent/'iteration-0434/joint'
def compare(name):
    folder=j/('paired-'+name)
    rows=(j/('paired-'+name+'.txt')).read_text().splitlines()
    baseline=(prev/('paired-'+name+'.txt')).read_text().splitlines()
    assert len(rows)==len(baseline)+1==162 and rows[-1]=='tag before=16 after=18'
    assert rows[-2]=='links pairs=16 visits=16 explicit=8 matched=16 early=64 late=80 tag_bytes=184'
    assert rows[:-2]+rows[-1:]==baseline
    tapes={}
    for path in folder.glob('trajectory*.bin'):
        assert path.read_bytes()==(prev/folder.name/path.name).read_bytes()
        tapes[path.name]=pin(path.read_bytes())
    assert len(tapes)==4
    local={}
    deps=list((folder/'deps').glob('*.json'))
    assert len(deps)==6
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for k in [data['Source']]+data['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w):
                local[entry.relative_to(w).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    assert all(any(k.endswith('/'+x) for k in local) for x in ('gsc_fixture.c','gsc_session.c','g_syscalls.c','g_cod1_entity_playback.inc','extracted.inc','frame.inc','g_cod1_entity_links.inc','bg_cod1_entity_link_math.h','sv_cod1_play_api.inc','dispatch.inc'))
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    return dict(binary=pin((folder/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),baseline=pin((prev/('paired-'+name+'.txt')).read_bytes()),log=pin((j/('paired-'+name+'.txt')).read_bytes()),tapes=tapes,warnings=log.count(b'warning C'))
joint={key:compare(key) for key in ('plain','asan')}
assert joint['plain']['inputs']==joint['asan']['inputs'] and joint['plain']['log']==joint['asan']['log']
joint['vfs']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
joint['observed']=dict(cases=16,entity_reads=16,tail_reads=16,implicit=8,explicit=8,matching=16,early_refusals=64,late_refusals=80,tag_bytes_per_slot=184,shared_baseline_lines=161,zone_baseline=234,zone_candidate=234)
assert (w/'mismatch.txt').read_text(encoding="utf-8-sig").strip()=='negative status=-4 bones=10 channels=30 missing=30 weight=0.001 mapping=0 index=0'
engine['joint']=joint
print('two VMs',joint['plain']['count'],joint['plain']['warnings'],joint['asan']['warnings'])
write(w/'BUILD_INPUTS.json',engine)
e=Path(__file__).parent.resolve()
if e!=w:
    for name in ['prepare.py','turn.inc','sample.inc','observe.inc','joint.py','joint.cmd','mismatch.txt','game.cmd','ABI_CHECKED.txt','ABI_PAIR.txt','BUILD_INPUTS.json','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(e/name).read_bytes().replace(b'\r\n',b'\n'),name
    assert (j/'paired-plain.txt').read_bytes().replace(b'\r\n',b'\n')==(e/'paired-plain.txt').read_bytes().replace(b'\r\n',b'\n')
    import runpy
    runpy.run_path(str(e/'prepare.py'),run_name='verify')
    runpy.run_path(str(e/'joint.py'),run_name='verify')
print('PASS',engine['artifacts']['game'],joint['observed'])

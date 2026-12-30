from pathlib import Path
import json,struct,hashlib,runpy
w=Path('build/native-game-runtime/iteration-0458').resolve()
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
prev=w.parent/'iteration-0456'
source=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
r=dict(experiment='E0460',parent='15755c338218bce3ace44cc59c112dc9e0a0a140',components={},tools={})
for f in ('iteration-0341/verify_retail_grenade_engine_paths.py','iteration-0402/audit.py',
          'iteration-0404/exchange.py','iteration-0407/original.py','iteration-0411/original.py',
          'iteration-0412/original.py','iteration-0435/math.py','iteration-0456/BUILD_INPUTS.json',
          'iteration-0412/clock.py','iteration-0412/uninterrupted.json','iteration-0457/original.py',
          'iteration-0449/build.py','iteration-0449/build.cmd','iteration-0449/makeabi.py',
          'iteration-0449/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    m=read(p.parent/'MANIFEST.json')
    assert entry==m.get('files',m)[p.name],f
    r['tools'][f]=entry
base=read(ev/'iteration-0456/BUILD_INPUTS.json')
files={p.relative_to(source).as_posix():pin(p.read_bytes()) for p in (source/'src').rglob('*') if p.is_file()}
assert len(files)==base['isolated']['count']==1915
assert aggregate(files)==base['isolated']['all']
r['source_set']=base['isolated']['all']

import sys
complete='--components' not in sys.argv
for name in ["QUESTION.txt","original.py","ORIGINAL.json","clock.py","CLOCK.json","prepare.py","sample.inc","visit.inc","replace.inc","prod.cmd","joint.py","paired.cmd","paired-plain.txt","bundle.py","ABI_GAME.txt","ABI_PAIR.txt","check.py"]:
    if name.startswith('ABI') and not complete:continue
    assert text(where/name)==text(w/name),name
for helper in ('prepare','joint','bundle','makeabi'):
    if helper=='makeabi' and not complete:continue
    runpy.run_path(str((w if helper=='makeabi' else where)/(helper+'.py')),run_name='verify')
j=w/'joint'
r['resources']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
assert all(r['resources'][k]==v for k,v in base['resources'].items())
assert set(r['resources'])-set(base['resources'])=={'vfs/xanim/c47_idleA','vfs/xanim/c47_idleB'}
s=w/'candidate-src'
compiled={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert set(files)<=set(compiled)
changes={k:v for k,v in compiled.items() if files.get(k)!=v}
assert len(compiled)==1918 and len(changes)==12,(len(compiled),list(changes))
r['isolated']=dict(count=len(compiled),changes=changes,all=aggregate(compiled))
print('candidate',r['isolated']['all'])
assert '#define COD1_PLAYBACK_VERSION 3u' in text(s/'src/game/cod1_dobj.h')
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local
prevdeps=deps((prev/'joint/paired-plain/deps').glob('*.json'))
assert aggregate({k.split('/',1)[1]:v for k,v in prevdeps.items()})==base['components']['plain']['inputs']
for name in ('prod','paired-plain','paired-asan'):
    paired=name!='prod'
    folder=j/name if paired else w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==(9 if paired else 6)
    local=deps(items)
    for k,v in local.items():
        if '/joint/' in k and not k.endswith(('/host.c','/engine.c','/extracted.inc')):
            assert v==prevdeps[k.replace('iteration-0458','iteration-0456')],k
        if '/candidate-src/' in k:
            assert compiled[k.split('/candidate-src/')[1]]==v,k
    for inc in ('sv_cod1_play_sample.inc','g_cod1_script_record_visit.inc','g_cod1_record_replace.inc'):
        assert any(p.endswith('/'+inc) for p in local)
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    if paired:
        output=(j/(name+'.txt')).read_bytes()
        assert output==(w/'paired-plain.txt').read_bytes() and output.endswith(b'PASS records\r\n')
        for line in (b'prepare=134 step=136 samples=135 blocked=136 stale=7',
                     b'notify tick=99 slot=144 payload=detach player woken=0',
                     b'notify tick=134 slot=144 payload=end woken=1',
                     b'notify tick=134 slot=144 payload=end woken=0',
                     b'replacement load=2 start=1 stop=1 prepare=2 step=2 samples=3 blocked=1 stale=9',
                     b'detach samples=2 blocked=1 stale=7',
                     b'pose=135 terminal=1 retire=1 publish=136',
                     b'pose=3 terminal=1 retire=1 publish=4',
                     b'pose=2 terminal=0 retire=1 publish=3'):
            assert output.count(line)==2,line
        result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),
                      records=pin((folder/'records.bin').read_bytes()))
    else:
        result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')})
        assert len(result['objects'])==6
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output','records'):
    assert r['components']['paired-plain'][k]==r['components']['paired-asan'][k]
orig=read(w/'ORIGINAL.json')
clock=read(w/'CLOCK.json')
for k,path in [('game',Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/gamex86.dll')),
               ('engine',Path('../2026-12-02/new-chat/work/native-automation/iteration-0078/ENGINE-memory-fixed-pe.bin'))]:
    v=pin(path.read_bytes())
    assert v['sha256']==orig[k]==clock[k]
    r.setdefault('original',{})[k]=v
saved=read(ev/'iteration-0412/uninterrupted.json')
assert saved['clip_sha256']==clock['clip']==r['resources']['vfs/xanim/player_landing_roll']['sha256']
assert saved['events']==clock['events'] and clock['steps']==saved['steps']==136
assert clock['rate']==0x44070000 and clock['operations']=={'111':135,'134':134,'109':1,'66':136,'free':1}
assert len(orig['cases'])==4
for case in orig['cases']:
    assert case['ops'][-1]==[109,(20<<16)+4]
    assert case['ticks'][-1]['events']==['free',66]
    assert case['ticks'][-2]['events']==[111,134,109,66]
    assert case['track']==([0,1,13,7,1] if case['active'] else [0,1,0,0,0])
    assert len(case['ticks'])==2+int(case['active'])+int(not case['warm'])
    assert case['terminal'][7]==1 and case['terminal'][9]==1 and case['slot']
data=(w/'game.bin').read_bytes()
assert pin(data)['sha256']==clock['private_sha256'] and len(data)==136*112
port=(j/'paired-plain/records.bin').read_bytes()
assert len(port)==143*128*2
r['original']['pose']=pin(data)
for backend in (0,1):
    for i in range(143):
        a=(backend*143+i)*128
        frame=port[a:a+128]
        if i<136:
            b=data[i*112:i*112+112]
            assert frame[:96]==b[:96] and frame[104:112]==b[104:]
            assert struct.unpack_from('<II',b,96)==((20<<16)+1 if i<134 else 0,20<<16 if i<135 else 0)
        tick=i if i<136 else i-136 if i<140 else i-140
        clear=i in (135,139,142)
        tree=(backend+1)<<16
        clip,root,first,mode=struct.unpack_from('<4I',frame,96)
        assert clip==(0 if clear or i in (134,138) else tree+2)
        assert root==(0 if clear else tree) and first==int(not clear) and mode==0
        if clear:assert frame[24:]==bytes(104) and frame[:24]==port[a-128:a-104]
        else:
            assert struct.unpack_from('<6f',frame)==(4,5,6,0,min(90,27*(tick+1)),0)
        if backend:
            prior=port[i*128:i*128+128]
            assert prior[:96]==frame[:96] and prior[104:]==frame[104:]
r['observed']=dict(backends=2,turns_each=143,full_clip_each=136,pose_samples_each=135,
    corrected_and_published_words_each=136*26,exact_public_pose_words_each=136*6,
    end_wakes_each=[1,0],replaced_before_end=True,explicit_tree_detach=True,playback_version=3)
if not complete:
    print('component checks complete')
    sys.exit(0)
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':read(ev/'iteration-0449/BUILD_INPUTS.json')['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
for name in targets:
    dest=w/'pair'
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
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    if name in ('game','cgame'):assert 'src/game/bg_cod1_prone_pitch.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
base=w.parent/'iteration-0443'
p=json.loads((d/'iteration-0443/BUILD_INPUTS.json').read_bytes())
r['artifacts']['qagamex86.dll']=pin((w/'pair/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w/'pair/bin/cgamex86.dll').read_bytes())
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((w/'pair/bin'/binary).read_bytes())
assert source['revision_headers']!=p['source']['revision_headers']
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
for k in ('abi.exe','pair.exe','abi_pair.c','layout.c','../iteration-0386/location_abi_probe.c','../iteration-0443/abi_pair.c','../iteration-0443/layout.c'):
    r['inputs'][k]=pin((w/k).read_bytes())
assert list(map(int,(w/'new.txt').read_text().split()))==[1568,2272,1568,1952,1828,1540,40]
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])

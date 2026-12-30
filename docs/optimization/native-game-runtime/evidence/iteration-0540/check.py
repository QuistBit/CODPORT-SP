from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0540').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scan.py","MAPS.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","world.c","trigger.c","probe.cmd","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0542',parent='1c3b91a86f95271931244cdf0ca9fd50cb0936c4',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='6a429b1b6d4d788724732fef5e79336b10d021f45982cd8fe4f76d5c9db2f96b'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
runpy.run_path(str(where/'fixture.py'),run_name='verify')
assert len(rows)==704 and len(original['touches'])==15
import struct
f32=lambda x:struct.unpack('<f',struct.pack('<f',float(x)))[0]
waits=[None,'-1','0.1','0','.1','0.05','4','5','8','2']
def mask(f):return (0 if f&8 else 0x40000000)|((f&7)<<18)|(8 if f&16 else 0)
expected={}
for a in rows:
    f=a['flags'];b0=a['link'];p=a['params']
    assert a['ops']==[49,66] and a['fields']==[['wait','0.5'],['random','0']]
    assert b0['flags']==a['pre'] and b0['contents']==mask(f)
    assert b0['state']==66 and b0['server']==1 and b0['touch']==b0['use']==9
    assert b0['think']==b0['next']==0 and b0['angles']==[0,0,0]
    v=f32(p.get('wait','.5'));u=f32(p.get('random','0'))
    assert b0['wait']==v and a['warnings']==int(u>=v>=0)
    assert b0['random']==(f32(v-100)if u>=v>=0 else u)
    if a['angles'][1]:
        assert abs(b0['dir'][0])<1e-6 and b0['dir'][1:]==[1,0]
    else:
        assert b0['dir']==[0,0,0]
        if not a['pre']:
            key=f,waits.index(p.get('wait'))
            assert key not in expected
            expected[key]=a
assert len(expected)==320
for a in original['touches']:
    assert a['contact']==[144,3,4,7]
    b0=a['after']
    assert b0['next']==(5500 if not a['params']else 5100)
    assert (b0['think'],b0['touch'])==((9,0)if b0['wait']==-1 else (15,9)) and b0['use']==9
maps=read(w/'MAPS.json')
assert pin((w/'MAPS.json').read_bytes())['sha256']=='24aea1892851bb2a2d356e46e53167da95948ae559dc6551e955ceffc4a34383'
assert not maps['explicit_model_exceptions'] and len(maps['rows'])==1883
assert all(v in waits for _,_,_,v,_,_ in maps['rows'])
assert maps['flags']['0']==1204 and maps['pf']=={'0':31,'2':5,'10':3,'24':1,'3':1}
live=json.loads(scope['prior'](538,'ENTRY.json'))
passive=[x for x in live['cohort'] if x['class']=='trigger_multiple']
assert {str(x['spawn']):x['n'] for x in passive}==maps['pf']
assert sum(x['n'] for x in passive if x['present'])==31
assert {x['spawn']for x in passive if x['linked']}=={0,24}

def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','world.c','trigger.c','g_trigger.c','g_spawn.c','g_cod1_entity_host.c','cod1_bsp.h'}|{Path(k).name for k in changes }
    log=(folder/'compile.log').read_bytes()
    parts={}
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    if parts:result.update(retained_compile_logs=parts)
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert lines[-1]=='PASS registered=320 guard=34',lines[-1]
    assert lines[320:-1]==['guard '+str(x) for x in range(1,35)]
    seen=set();totals=Counter()
    for line in lines[:320]:
        l=line.split();assert len(l)==10 and l[0]=='case'
        f,p,binds,links,contents,received=map(int,l[1:7])
        key=f,p
        assert key not in seen;seen.add(key)
        a=expected[key];link=a['link']
        assert binds==links==1 and link['contents']==contents
        assert received==int(bool(contents&0x40000000))
        assert list(map(f32,l[7:9]))==[link['wait'],link['random']]
        assert int(l[9])==a['warnings']
        totals.update(dict(links=links,zero_masks=int(contents==0),player=received,
            other=1-received,vehicle=int(bool(contents&8)),adjusted=int(l[9])))
    assert seen==set(expected)
    assert totals==dict(links=320,zero_masks=10,player=160,other=160,vehicle=160,adjusted=64)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],original_calls=len(rows),direct_touches=15,
    calls=320,adversarial=34,totals=totals,static=maps['flags'],pathfinder=maps['pf'],instrumented_tu=3,other_game_objects=57,
    risk='The native constructor consumes controlled brush and script services. Direct original touches do not prove eligibility. GAME exercises actual dispatch, registration and world transactions with supplied BSP header, brush, link and cvar responses. Stop at player callback. No claim for NPC collision, vehicle action, use scheduling, script completion or live map.',
    live_activation=False)
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':r['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
pair=w.parent/'iteration-0520'
approved=read(ev/'iteration-0520/BUILD_INPUTS.json')
r['reused_targets']={}
for name in set(targets)-{'game'}:
    recorded=read(pair/(name+'-inputs.json'))
    assert aggregate(recorded)==approved['targets'][name]['revision_aware_inputs']
    for k,seal in recorded.items():
        assert pin((s/k).read_bytes())==seal,(name,k)
    r['reused_targets'][name]=approved['targets'][name]['revision_aware_inputs']
for name in ['game']:
    dest=w/'game-fields'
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
assert set(source['changed'])==used,set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
for binary in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    src=w if binary=='qagamex86.dll' else pair
    r['artifacts'][binary]=pin((src/'game-fields/bin'/binary).read_bytes())
    if src==pair:assert r['artifacts'][binary]==approved['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])

from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0600').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","class.inc","register.inc","item_link.inc","acquire.inc","original.py","ORIGINAL.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","base-objects.json","context.c","item.c","probe.c","probe.cmd","plain.txt","base.txt","check.py"]:
    def local(p):
        t=text(p).rstrip()
        return '\n'.join(l.rstrip() for l in t.splitlines()) if name in ('base.txt','plain.txt') else t
    assert local(w/name)==local(where/name),name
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
r=dict(experiment='E0602',parent='74ee055525221752b4b3f6720cc64de0b2ddc039',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1942
from collections import Counter
import re
ordinary=scope['before']
prev_entry=json.loads(scope['prior'](599,'ENTRY.json'))
assert prev_entry['source_set']==b['source']['after'] and b['experiment']=='E0601'
assert prev_entry['starts'][0][1]==1150 and prev_entry['failed']['script_line']==570
assert set(changes)=={'src/game/'+t for t in ('g_items.c','g_cod1_item_lifecycle.h')}|{'src/game/gsc_host/'+t for t in ('g_cod1_entity_host.c','g_cod1_item_lifecycle.inc','g_cod1_entity_delete.inc','g_cod1_entity_links.inc','g_cod1_map_items.inc')}
assert prev_entry['failed']['helper']=='spawn' and prev_entry['experiment']=='E0601'
assert prev_entry['recorded_supervisor_label']=='E0600'
orig=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='7ab5cc01c085993baf1543878986d46b99c6ce481bae3465f1c6c846b2c39de8'
proven=json.loads(scope['prior'](541,'ORIGINAL.json'))
assert all(proven[k]==orig[k] for k in ('game','engine','api'))
assert orig['immediate']==len(orig['records'])==84
keys=[(t['ordinal'],t['argc']-2+t['flags']) for t in orig['records']]
assert len(set(keys))==84 and len(set(t['kind'] for t in orig['records']))==26
traces={}
for prefix,home in [('',w),('base-',prev)]:
    records=read(w/(prefix+'objects.json'))
    obj=home/'game-fields/obj/game'
    assert len(records)==57
    assert set(records)=={p.name for p in obj.glob('*.obj') if p.stem not in {'g_cod1_entity_host','g_spawn','g_items'}}
    for k,t in records.items():assert pin((obj/k).read_bytes())==t
r['generated']={k:pin((w/k).read_bytes()) for k in ('objects.rsp','base-objects.rsp','interaction.inc','DEFS.json','table.inc','read.inc','receive.py')}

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

for name in ('base','plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert (ordinary if name=='base' else compiled)[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','context.c','item.c','table.inc','read.inc','interaction.inc','g_spawn.c','g_items.c','g_cod1_entity_host.c','g_cod1_item_lifecycle.inc','g_cod1_entity_links.inc','g_cod1_entity_delete.inc'}
    assert {k.split('/')[0] for k in local if '/candidate-src/' in k}=={'iteration-0599' if name=='base' else 'iteration-0600'}
    assert ('register.inc' in {Path(p).name for p in local})==(name!='base')
    log=(folder/'units.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    current=name!='base'
    assert len(lines)==(88 if current else 85)
    if current:
        assert lines[84:87]==['guards=25','acquire=1 notify=1 reuse=0 retired=1','acquire=1 notify=1 reuse=1 retired=1']
    trials={}
    for l,key,original in zip(lines[:84],keys,orig['records']):
        fields=l.split()
        assert tuple(map(int,fields[1:3]))==key
        if fields[0]=='refused':
            assert list(map(int,fields[3:5]))==[0,0]
            if current:assert ' '.join(fields[5:])=='script class has no matching interaction slot' and key[0] in (1,15)
            trials[key]=None
            continue
        assert fields[0]=='birth' and len(fields)==16
        index,flag,traces_count,links,ground,game_idx,config=map(int,fields[3:10])
        pose=list(map(float,fields[10:]))
        assert index==original['kind']==original['result']['mode']
        assert links==original['links']==1 and config==1 and game_idx>0
        assert flag==original['flags'] and len(pose)==6
        match=(not traces_count and ground==original['result']['ground'] and
            pose==original['result']['pos']+original['result']['angles'])
        if current:assert match,key
        trials[key]=[index,ground,game_idx,traces_count,match]
    assert list(trials)==keys and len(trials)==84
    passed=sum(v is not None for v in trials.values())
    matches=sum(bool(v and v[-1]) for v in trials.values())
    traced=sum(v[3] for v in trials.values() if v)
    scenario,ordinary_count=(78,63) if current else (0,0)
    assert lines[-1]==f'PASS immediate={passed} refused={84-passed} precise={scenario} links={scenario} ordinary={ordinary_count}'
    if current:assert passed==matches==78 and not traced
    else:assert (passed,matches,traced)==(12,4,8)
    traces[name]=trials
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output),trials=84,passed=passed,initial_matches=matches,extra_traces=traced)
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'],passed,matches,traced)
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
assert traces['plain']==traces['asan']
assert not any(v and not traces['plain'][k] for k,v in traces['base'].items())
r['observed']=dict(base_created=12,base_matches=4,repaired=74,original_trials=84,original_rows=26,initial_matches=78,unsupported_rows=[1,15],
    registrations=78,transforms=78,parent_updates=156,detached=78,retired=78,
    other_game_objects=57,instrumented_tu=3,controlled_engine=True,ordinary=63,
    negative=25,acquisitions=2,notifications=2,protected_replacements=1,named_link_observed=False)
r['registry']={'original_count':48,'ordered_resources':pin((w/'DEFS.json').read_bytes()),'in_memory_feed':True}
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
pair=w.parent/'iteration-0589'
approved=read(ev/'iteration-0589/BUILD_INPUTS.json')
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
assert r['warnings']==b['warnings']==2084
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['initial_matches'])

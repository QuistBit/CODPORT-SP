"""Verify the paired x86 owner tests against the retained E0604 baseline."""
from pathlib import Path
import runpy,re,json,hashlib,sys
from collections import Counter
w=Path('build/native-game-runtime/iteration-0602').resolve()
s=w/'owner-study'
src=s/'readers-src'
base=w/'candidate-src'
e=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def write(p,b):p.write_bytes((json.dumps(b,indent=2,sort_keys=True)+'\n').encode())
study=runpy.run_path(str(w/'study.py'),run_name='verify')
original=read(w/'OWNER_STUDY.json')
assert original==json.loads(json.dumps(study['result']()))
source=read(s/'source.json')
assert source['before']==original['source_set']
assert source['after']['sha256']=='8d6a3519eddb20f65896597930ec7655765eb975a600c486ac7b6fe1f616dd6b'
assert len(source['changes'])==6
new=runpy.run_path(str(s/'draft.py'),run_name='verify')
assert new['changes']==source['changes']
changed={k.lower()for k in source['changes']}
header_names={Path(k).name for k in changed}
users={}
for d in (w/'game-fields/obj/game/dependencies').glob('*.json'):
    data=read(d)['Data']
    hits=header_names&{Path(k).name for k in data['Includes']}
    if hits:users[Path(data['Source']).name]=sorted(hits)
assert set(users)=={'g_spawn.c','gsc_fixture.c','gsc_session.c'} and set.union(*(set(a)for a in users.values()))==header_names
control,cin=study['assess'](s/'plain',s,base,False)
assert json.loads(json.dumps(control))==original['baseline']
results={}
for name in ['pilot','asan']:
    folder=s/name
    r,inputs=study['assess'](folder,folder,src,True)
    assert r['controlled']==control['controlled'] and set(inputs)==set(cin)
    assert {k for k in inputs if inputs[k]!=cin[k]}==changed
    assert {k:inputs[k]for k in changed}==source['changes']
    assert r['native_comparison']==control['native_comparison'] and r['foreign']==control['foreign']
    assert r['calls']==control['calls'] and r['logs']['correct']==control['logs']['correct']
    warnings=control['warnings'].copy()
    if name=='asan':warnings.update(C4731=2,C5073=2)
    assert r['warnings']==warnings
    assert r['input_count']==791 and all(row['full_checks']==4 for row in r['checks'])
    results[name]=r
assert results['pilot']['actual_inputs']==results['asan']['actual_inputs']
result=dict(source=source,paired=results,baseline=digest(w/'OWNER_STUDY.json'),affected_real_tus=users,
    original_game_observed=False,controlled_inputs=True,source_merged=False,production_speed_measured=False)
integ=s/'integration'
outputs={'headers':'headers traverse=171008 reference=2 PASS','profile_b':'R47B feature gateway: 161 live reads, 69 profile values PASS',
    'profile_d':'R47D map owner: 10368 cases PASS','profile_e':'R47E lane: 2853 cases PASS','profile_i':'R47I automatic campaign: 3584 cases PASS'}
for k,expected in outputs.items():
    assert text(integ/(k+'.txt')).strip()==expected and (integ/(k+'.exe')).is_file()
names=[p.stem for p in (src/'tools/tests').glob('*.c')]
assert len(names)==5
old=text(src/'tools/tests/opt_r47b_campaign_features_test.c')
updated=text(integ/'profile_b.c')
def flags(v):return [int(k)for k in v.split('pathfinder[]={')[1].split('}')[0].split(',')]
assert [(n,a,b)for n,(a,b) in enumerate(zip(flags(old),flags(updated)))if a!=b]==[(14,0,1),(15,0,1),(22,0,1)]
assert len(flags(updated))==len(flags(old))==23
items=text(integ/'items.txt').splitlines()
assert not (integ/'items.err').read_bytes() and len(items)==57 and items[-1]=='ITEM_RESULT cases=56 passed genuine_GAME=0'
for n,line in enumerate(items[:-1]):
    assert line.startswith('ITEM_CASE ')
    d=json.loads(line[10:])
    assert d['case']==n%28 and d['backend']==('control' if n<28 else 'stack')
answers=[json.loads(line[10:]) for line in items[:-1]]
assert all({k:v for k,v in a.items() if k!='backend'}=={k:v for k,v in b.items() if k!='backend'}for a,b in zip(answers,answers[28:]))
deps=list((integ/'deps').glob('*.json'))
assert len(deps)==9
local={}
for d in deps:
    v=read(d)['Data']
    for k in [v['Source']]+v['Includes']:
        f=Path(k).resolve()
        if f.is_relative_to(s):local[f.relative_to(s).as_posix().lower()]=digest(f)
        elif f.is_relative_to(Path('tools/tests').resolve()):local[f.relative_to(Path.cwd()).as_posix()]=digest(f)
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
assert {Path(k).name for k in local}>={'g_cod1_actor_animation.h','g_cod1_actor_traverse_core.h','g_cod1_actor_critical_core.h',
    'g_cod1_campaign_features47.h','g_cod1_campaign_owner47.h','g_cod1_campaign_lane47.h','gsc_declaration_items_test.c',
    'gsc_session.c','gsc_fixture.c','gsc_native_imports.c','gsc_declaration_namespace_test.c'}
logs=b'\n'.join(f.read_bytes()for f in integ.glob('*.log'))
assert b'error C' not in logs and b'error LNK' not in logs
warn=Counter(re.findall(r'warning (C\d+)',logs.decode('ascii','ignore')))
assert not set(warn)&{'C4013','C4098','C4047','C4133'}
result['integration_checks']=dict(input_count=len(local),inputs=aggregate(local),results=outputs,flags_corrected=[14,15,22],
    items=items[-1],outputs={f.name:digest(f) for f in integ.glob('*.txt')},warnings=warn,
    tests={k:digest(src/'tools/tests'/(k+'.c')) for k in names},
    headers_linked_control_game=True,script_test_real_game=False,actor_liveness_controlled=True)
result['private_study_sources']={p.name:digest(p)for p in s.iterdir() if p.suffix in ('.cmd','.py','.inc')}
dest=s/'PILOT.json'
if not dest.exists() and e.resolve()==s:write(dest,result)
assert read(dest)==json.loads(json.dumps(result))
print(result['source']['after'],len(users),result['integration_checks']['warnings'])

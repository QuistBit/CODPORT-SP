from pathlib import Path
import runpy,hashlib,json
w=Path('build/native-game-runtime/iteration-0461').resolve()
prev=w.parent/'iteration-0460'
s=prev/'candidate-src'
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding='utf-8-sig')
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def agg(files):return pin(json.dumps(files,sort_keys=True,separators=(',',':')).encode())
def write(p,x):p.write_bytes((json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
for name in ['QUESTION.txt','probe.c','probe.cmd','original.py','lex.py','REFERENCE.json','OUTPUT_ORDER.json','fixture.py','damage_plan.h','plain.txt','check.py']:
    assert text(w/name)==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=read(ev/'iteration-0460/BUILD_INPUTS.json')
assert build==read(prev/'BUILD_INPUTS.json')
inputs=read(prev/'game-inputs.json')
assert agg(inputs)==build['targets']['game']['revision_aware_inputs']
r=dict(experiment='E0463',parent='4c9f2d6c7c542db5ecf895b1be6ff181937c838e',base_source=build['source']['after'],prior={},components={})
for name in ['iteration-0402/audit.py','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json','iteration-0460/SITES.json','iteration-0460/BUILD_INPUTS.json']:
    p=ev/name
    r['prior'][name]=pin(p.read_bytes().replace(b'\r\n',b'\n'))
for mode in ('plain','asan'):
    d=w/mode
    deps=read(d/'deps.json')['Data']
    files={}
    for f in [deps['Source']]+deps['Includes']:
        path=Path(f).resolve()
        if path.is_relative_to(w):
            files['test/'+path.name]=pin(path.read_bytes())
        elif path.is_relative_to(s):
            k=path.relative_to(s).as_posix().lower()
            files[k]=pin(path.read_bytes())
            assert files[k]==inputs[k],k
        else:assert 'microsoft visual studio' in f.lower() or 'windows kits' in f.lower(),f
    assert {k[5:] for k in files if k.startswith('test/')}=={'probe.c','registry.inc','cases.inc','tail.inc','damage_plan.h'}
    for inc in ('g_cod1_actor_critical_core.h','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_actor_damage_direction.inc','g_cod1_damage_source.inc','cod1_actor_damage_yaw14.h'):
        assert any(k.endswith('/'+inc) for k in files)
    for k in ['src/game/g_combat.c','src/game/gsc_host/g_cod1_actor_registry.inc']:
        assert pin((s/k).read_bytes())==inputs[k]
    log=(d/'compile.log').read_bytes()
    assert b'warning C' not in log and b'error' not in log
    out=(w/(mode+'.txt')).read_bytes()
    assert out.count(b'port busy=')==5 and out.endswith(b'PASS damage plans=44 known_actor_vectors=31 indeterminate=7 queues=29 no_change=7 exit_required=2\r\n')
    assert b'direction=0 take=600 health=-500 before_notify=0 notify_attempts=0 stop=0 unavailable=1' in out
    assert b'direction=1 take=600 health=-500 before_notify=600 notify_attempts=2 stop=1' in out
    assert out==(w/'plain.txt').read_bytes()
    r['components'][mode]=dict(deps=len(files),inputs=agg(files),binary=pin((d/'test.exe').read_bytes()),
        output=pin(out),compile=pin(log),warnings=0,local={k:v for k,v in files.items() if k.startswith('test/')})
    write(w/(mode+'-inputs.json'),files)
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
ref=read(w/'REFERENCE.json')
vm=read(w/'OUTPUT_ORDER.json')
assert vm['game']==ref['game'] and vm['matching_E0290_spans']==10 and len(vm['cases'])==14
assert all(c['locals']['amount']==48 and c['locals']['attacker']=='object' for c in vm['cases'] if [x[0] for x in c['outputs']]==['amount','attacker'])
cases=ref['cases']
assert len(cases)==50 and sum(len(c['events']) for c in cases)==60
assert sum('pain' in c['flow'] for c in cases)==2
assert sum('release104' in c['flow'] for c in cases)==2
assert sum(c['input']['kind']=='actor' and c['request'][1] is None for c in cases if 'callback_direction' in c)==7
r['reference']=dict(game=ref['game'],engine=vm['fixed_engine'],table=ref['table'],cases=len(cases),events=60,compiler_cases=len(vm['cases']),matching_spans=10)
r['observed']=dict(plans=44,known_actor_vectors=31,indeterminate_actor_vectors=7,queue_changes=29,unchanged=7,exit_required=2,legacy_tail_cases=5)
write(w/'BUILD_INPUTS.json',r)
print('PASS',r['components']['plain']['deps'],r['observed'])

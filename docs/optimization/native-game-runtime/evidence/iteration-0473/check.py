from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0473').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","g_cod1_actor_motion_area.h","probe.c","probe.cmd","fixture.py","parts.json","plain.txt","check.py"]:
    actual=text(w/name)
    assert actual==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
prev=w.parent/'iteration-0469'
s=prev/'candidate-src'
compiled={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
b=read(ev/'iteration-0469/BUILD_INPUTS.json')
assert aggregate(compiled)==b['source']['after'] and len(compiled)==1936
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r=dict(experiment='E0475',parent='0e3b294565f692851b8d22315833fcc4b6d0c57c',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0472/original.py','iteration-0472/g_cod1_actor_ground6.h','iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    if f.startswith('iteration-0288/'):
        import subprocess
        assert entry==pin(subprocess.check_output(['git','show',r['parent']+':'+p.as_posix()]))
        continue
    m=read(p.parent/'MANIFEST.json')
    assert entry==m.get('files',m)[p.name]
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
for name in ('plain','asan'):
    expected=compiled
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==1
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','g_cod1_actor_ground6.h','bg_cod1_active_prone14.h','bg_cod1_actor_prone14.h','motion.inc','bg_cod1_actor_move_api.h','bg_cod1_actor_physics.h','g_cod1_actor_motion_area.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    assert log.count(b'warning C')==log.count(b'warning C4102')==2070
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output==b'PASS rows=27 capsules=357 links=8 ground=5 scratch_differences=1 areas=52\r\n'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
from collections import Counter
cases=ref['cases']
calls=Counter(k for c in cases for k in c['calls'])
assert len(cases)==27
assert [x['time'] for x in cases if x['label']=='walk']==list(range(0,851,50))
for k in ('dispatch','think6','motion','root','move','solve','publish','touch','team','other','tail'):assert calls[k]==27
assert calls['enter6']==calls['start']==calls['step']==9
assert calls['notify']==5 and calls['link']==8 and calls['group']==1 and calls['initial']==8 and calls['refresh']==26
counts={k:sum(len(c[k]) for c in cases) for k in ('initial','physics','refresh','areas')}
assert counts==dict(initial=74,physics=46,refresh=237,areas=52)
areas=Counter(hex(q[1]) for c in cases for q in c['areas'])
assert areas=={'0x800000':27,'0x80000':22,'0x100000':2,'0x40000':1}
for c in cases:
    t=c['time']
    team=c['team'] if t<800 else 4
    a,m,b=c['before'],c['motion'],c['after']
    assert c['result']==1 and c['dispatch_result']==c['use_goal']==0
    assert b['sent_team']==team and c['team_state'][0]==team
    order=['dispatch']
    if not t:
        order+=['enter6']
        if a['mode']!=8:
            order+=['initial']
            x=c['initial_visible']
            assert x['origin']==a['origin'] and x['cells']==[1,17000,500,a['cells'][3],0,0]
            assert x['clock']==[17000,0,0,0]
    order+=['think6']
    if t==800:
        order+=['finish','group','retire_team','retired_team']
        assert c['retire_team']['sent_team']==2 and c['retired_team']['sent_team']==4
    order+=['select']
    if not t:order+=['start','step']
    order+=['motion','turn','root','move','solve','solved','publish']
    if c['physics']:
        assert c['physics_visible']['origin']==a['origin']
        assert c['physics_visible']['flags']==a['flags']&~12
    if a['physical']!=b['ground']:
        order+=['notify']
        assert c['note']=='groundEntChanged' and c['notify']['ground']==b['physical']
        assert c['notify']['origin']==b['origin']
    order+=['touch','team']
    if team!=4:order+=['area']
    order+=['other','area','tail']
    assert c['output'][:3]==b['origin']==c['tail']['origin']
    assert all(x[-1]==b['origin'] for x in c['areas'])
    if c['tail']['cells'][0]:
        order+=['refresh']
        assert c['refresh_visible']==c['tail']
    if t>=500:
        order+=['link']
        assert c['link']==b and b['contents']==0x4000000
    assert order==c['calls'],(c['label'],t)
    assert c['input'][25]==0x2820011
    assert all(t['mask']==c['mask']&0xfdff3fff for t in c['initial']+c['refresh'])
    assert all(t['mask']==0x2820011 for t in c['physics'])
    if c['new_count']==c['old_count']:
        assert c['local']==c['old_local'] and not c['physics']
    else:assert c['new_count']==c['old_count']+1
assert [(c['label'],c['time']) for c in cases if c['new_count']==c['old_count'] and any(c['local'])]==[('steady',50)]
r['vectors']=pin((w/'vectors.txt').read_bytes())
r['observed']=dict(calls=calls,trace_count=357,queries=counts,area_masks=areas,walk_ticks=18,
                   team_change_ms=800,scratch_differences=1,controlled_empty_areas=True)
b=read(ev/'iteration-0469/BUILD_INPUTS.json')
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

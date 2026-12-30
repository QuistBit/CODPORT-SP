from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0474').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","phase.py","PHASE.json","g_cod1_actor_outer_transform.h","probe.c","probe.cmd","fixture.py","plain.txt","check.py"]:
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
r=dict(experiment='E0476',parent='4e475a6acb90058b2787daa188e49b266309a366',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0472/original.py','iteration-0473/original.py','iteration-0463/BUILD_INPUTS.json','iteration-0463/inspect.c','iteration-0463/probe.c','iteration-0463/session_probe.c','iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    assert len(items)==4
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','g_cod1_actor_outer_transform.h','gsc_fixture.c','gsc_session.c','gsc_session_r237_frame_buckets.inc','gsc_vm_r237_frame_buckets.inc','shared.inc','footer.inc','session_fixture.inc'}
    log=(folder/'compile.log').read_bytes()
    relink=(folder/'compilehost.log').read_bytes() if (folder/'compilehost.log').is_file() else b''
    if b'error LNK' in log:
        assert name=='plain' and b'G_Printf' in log and b'LNK2019' in log and relink and b'error' not in relink
    assert b'error C' not in log and b'warning C' not in relink
    assert log.count(b'warning C')==6 and log.count(b'warning C4101')==4 and log.count(b'warning C4244')==2
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),relink=pin(relink))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==20 and lines[0]=='outer=36 links=20' and lines[-1]=='PASS ground'
    assert output==(w/'plain.txt').read_bytes()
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
assert len(cases)==36 and calls['outer']==calls['think6']==36
assert calls['link:0x2004e68f']==20 and calls['link:0x200596bc']==4
assert calls['post:groundEntChanged']==calls['convert_entry']==4 and calls['post:noenemy']==32
def stores(flow):return ''.join(x.split(':')[2] for x in flow if x.startswith('store:') and x!='store:died:6')
observed={}
for c in cases:
    label,t=c['label'],c['time']
    a=c['calls']
    assert a[:2]==['outer','dispatch'] and not any(x.startswith('restore:') for x in a)
    assert c['published']==[1]+c['current'][3:]
    if 'notify' in a:
        assert a.index('notify')<a.index('offer:died')<a.index('touch')<a.index('refresh')<a.index('post:noenemy')
        assert c['at_notify']['origin']==c['after']['origin']
    if c['stop']=='before_convert':
        assert c['think_result']==2 and c['after']['sent_team']==4
        assert a[-1]=='convert_entry' and 'motion' not in a and 'continue' not in a
        assert t==(100 if label=='defer' else 50)
    else:
        assert c['next']==17050+t and c['think_result']==0
    if t>=500:
        assert a.index('link:0x200596bc')<a.index('result:0')
        assert ('link:0x2004e68f' in a)==(label=='walk')
    if label=='signed_zero' or label=='angle' and t:assert not c['links']
    observed[label]=observed.get(label,'')+stores(c['drain'])
assert observed==dict(wake='4123',cancel='413',defer='4123',still='4',angle='4',signed_zero='4',land='4123',walk='4')
phase=read(w/'PHASE.json')
assert all(ref[k]==phase[k] for k in ('game','prior_engine','fixed_engine'))
assert [c['label'] for c in phase['cases']]==['wake','cancel','partial','revisit']
for c in phase['cases']:
    a=c['calls'];label=c['label']
    assert a.count('think6')==a.count('dispatch')==a.count('due')==2
    assert a.count('slot')==2+int(label=='revisit')
    assert a.index('post:groundEntChanged')<a.index('touch')<a.index('refresh')<a.index('post:noenemy')<a.index('published')<a.index('advance')<a.index('scheduler')<a.index('prepare')
    assert stores(a)==observed['cancel' if label=='cancel' else 'wake']
    assert a.count('scheduler')==1+int(label=='partial') and a.count('step')==2+int(label=='partial')
    if label=='partial':
        assert a[a.index('prepare'):a.index('prepare')+6]==['prepare','step','partial','scheduler','step','slot']
    assert a[-1]=='convert_entry' and len(c['links'])==1 and c['stage7']['origin']==c['at_convert']['origin']
for name in ('plain','asan'):
    lines=text(w/(name+'.txt')).splitlines()[1:-1]
    expected=[]
    for mode in range(3):
        for sliced in (0,1):
            for cancel,change,label in [(0,1,'wake'),(1,1,'cancel'),(0,0,'still')]:
                order=observed[label]
                expected.append(f'mode={mode} cancel={cancel} change={change} sliced={sliced} parts={len(order)*sliced} order={order}')
    assert lines==expected
r['vectors']=pin((w/'outer.txt').read_bytes())
r['observed']=dict(outer=36,origin_or_angles_links=20,tail_links=4,paired_links=2,dispatch_stop_before_convert=4,
    phase_runs=4,session_runs_per_config=18,session_orders=['4123','413','4'],slice_returns_per_config=24,
    controlled_partial_122=True,phase7_trajectory=True,same_slot_guard=True)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0470').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","vectors.py","vectors.txt","drain.c","drain.cmd","plain-drain.txt","fixture.py","parts.json","controls.inc","filesystem.inc","probe.c","probe.cmd","plain.txt","check.py"]:
    actual=text(w/name)
    if name=='probe.c':actual='\n'.join(line.rstrip() for line in actual.split('\n'))
    assert actual==text(where/name)
scope=runpy.run_path(str(where/'fixture.py'),run_name='verify')
runpy.run_path(str(where/'vectors.py'),run_name='verify')
pin=scope['pin']
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
prev=scope['prev'].resolve()
s=prev/'candidate-src'
compiled={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
b=read(ev/'iteration-0469/BUILD_INPUTS.json')
assert aggregate(compiled)==b['source']['after'] and len(compiled)==1936
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
assert text(w/'session_probe.c')==text(prev/'session_probe.c')
assert text(w/'session_fixture.inc').count('map_observe();')==1
assert all(text(w/'enter.inc').strip().split('static void GscTestLeave')[k].strip() in text(s/'src/game/gsc_host/g_cod1_gsc_test.c') for k in (0,1))
r=dict(experiment='E0472',parent='b5f8297bd9b32163e70ed398ab5171d03e030d0b',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    for inc in ('g_cod1_damage_source.inc','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_world_event.inc','gsc_world_event.h','gsc_session_world_event.inc','gsc_vm_world_event.inc','enter.inc','session_fixture.inc'):
        assert any(p.endswith('/'+inc) for p in local),inc
    assert any(p.endswith('/registry.inc') for p in local)
    parts=read(w/'parts.json')
    parts={(s/'src/game/gsc_host'/k).resolve().relative_to(s).as_posix():v for k,v in parts.items()}
    for k,v in parts.items():assert compiled[k]==v,k
    log=(folder/'compile.log').read_bytes()
    final=(folder/'compilehost.log').read_bytes() if (folder/'compilehost.log').is_file() else b''
    assert b'error' not in final and final.count(b'warning C')==final.count(b'warning C4101') and final.count(b'warning C') in (0,14)
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),host_recompile=pin(final))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.endswith(b'PASS fields\r\n') and output==(w/'plain.txt').read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==25,len(lines)
    for mode in range(3):
        part=lines[mode*8:(mode+1)*8]
        partial=0
        for k,line in enumerate(part):
            prefix,why=line.split(' reason=')
            row={p.split('=')[0]:int(p.split('=')[1]) for p in prefix.split()}
            dead=k%2
            assert row['vm']==mode and row['case']==k and row['phase']==int(k<4)
            assert row['absent']==int(k>=2) and row['health']==(-500 if dead else 52)
            assert row['amount']==(600 if dead else 48) and row['partial']==1+dead+int(k<4)
            partial+=row['partial']
            if k<4:assert why=='ok' and row['order']==(21 if dead else 1)
            else:assert ('field=damage'+('Yaw' if k<6 else 'Dir')+' slot=144') in why and 'watcher' in why
        assert partial==16
    items=list((folder/'coredeps').glob('*.json'))
    assert len(items)==1
    core=deps(items)
    for k,v in core.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert len(core)==3 and any(k.endswith('g_cod1_actor_state_consumer_core.h') for k in core)
    assert (w/(name+'-drain.txt')).read_bytes()==b'PASS drains=8 callbacks=18\r\n'
    write(w/(name+'-core-inputs.json'),core)
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),core=dict(
        compile=pin((folder/'drain.log').read_bytes()),binary=pin((folder/'drain.exe').read_bytes()),
        inputs=aggregate(core),output=pin((w/(name+'-drain.txt')).read_bytes())))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
    assert r['components']['plain']['core'][k]==r['components']['asan']['core'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['reference']['private_inputs']=pin((w/'inputs.bin').read_bytes())
assert r['reference']['private_inputs']==b['reference']['private_inputs']
cases={c['label']:c['calls'] for c in ref['cases']}
assert len(cases)==7
def at(label,key):return [c['delta'] for c in cases[label] if key in c['events']]
assert at('hurt','notify:pain')==[0,50,450,500,550] and at('hurt','group:5')==[500]
assert at('pop','notify:pain')==[0,0] and at('pop','live')==[50]
for k,result in [('pop',4),('pop4',0)]:
    call,exit=cases[k][-2:]
    assert call['result']==1 and call['after']['queue']==[3,0]
    assert exit['after']['actual']==[4] and exit['after']['source']==False
    assert exit['events'].index('group:5')<exit['events'].index('resume_result:'+str(result))
assert at('death','finish6')==at('death','group:6')==[800]
assert [c['after']['substate'] for c in cases['death']]==[400,400,400,401,401]
assert at('finish','group:6')==[50] and cases['finish'][-1]['result']==2
assert at('body','trace')==[0] and not at('body','select')
events=[e for group in cases.values() for c in group for e in c['events']]
r['observed']=dict(original=7,dispatcher_entries=sum(map(len,cases.values())),drains=events.count('drained'),
    state_callbacks=18,select=events.count('select'),start6=events.count('start:6'),start7=events.count('start:7'),
    pain=events.count('notify:pain'),group5=events.count('group:5'),group6=events.count('group:6'),
    modes=['classic','stack','stack_wait_event_archive'],
    per_mode=dict(sessions=8,completed=4,refused_yaw=2,refused_dir=2,partial=16))
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

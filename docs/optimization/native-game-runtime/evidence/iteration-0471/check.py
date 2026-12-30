from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0471').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","fixture.py","parts.json","controls.inc","filesystem.inc","probe.c","probe.cmd","plain.txt","check.py"]:
    actual=text(w/name)
    assert actual==text(where/name)
scope=runpy.run_path(str(where/'fixture.py'),run_name='verify')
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
r=dict(experiment='E0473',parent='7f6193890980221b0cfb7cd75d712007ec55a30d',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    for inc in ('gsc_session_actor_bootstrap.inc','gsc_session_map_item_actor_fields.inc','gsc_vm_entity_fields.inc','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_world_event.inc','gsc_world_event.h','gsc_session_world_event.inc','gsc_vm_world_event.inc','enter.inc','session_fixture.inc'):
        assert any(p.endswith('/'+inc) for p in local),inc
    assert any(p.endswith('/registry.inc') for p in local)
    parts=read(w/'parts.json')
    parts={(s/'src/game/gsc_host'/k).resolve().relative_to(s).as_posix():v for k,v in parts.items()}
    for k,v in parts.items():assert compiled[k]==v,k
    log=(folder/'compile.log').read_bytes()
    final=(folder/'compilehost.log').read_bytes() if (folder/'compilehost.log').is_file() else b''
    assert b'error' not in final and final.count(b'warning C')==final.count(b'warning C4101') and final.count(b'warning C') in (0,18)
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),host_recompile=pin(final))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.endswith(b'PASS actors\r\n') and output==(w/'plain.txt').read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==31,len(lines)
    for mode in range(3):
        part=lines[mode*10:(mode+1)*10]
        partial=0
        for k,line in enumerate(part):
            prefix,why=line.split(' reason=')
            row={p.split('=')[0]:int(p.split('=')[1]) for p in prefix.split()}
            dead=k%2
            assert row['vm']==mode and row['case']==k and row['phase']==int(k<4)
            assert row['absent']==int(2<=k<8) and row['health']==(-500 if dead else 52)
            assert row['amount']==(600 if dead else 48)
            if k<4:assert why=='ok'
            else:
                key='Taken' if k>=8 else 'Yaw' if k<6 else 'Dir'
                assert 'field=damage'+key+' slot=144' in why and 'session_probe::main' in why
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['reference']['private_inputs']=pin((w/'inputs.bin').read_bytes())
assert r['reference']['private_inputs']==b['reference']['private_inputs']
prior=read(ev/'iteration-0469/REFERENCE.json')
raw={c['label']:c for c in prior['cases']}
cases={c['label']:c for c in ref['cases']}
assert len(cases)==len(ref['cases'])==22
for key,v in ref['modules'].items():
    assert v['source']==prior['resources']['animscripts/'+key+'.gsc']['input']['sha256']
assert ref['windows']['script']==prior['resources']['maps/pathfinder.gsc']['input']['sha256']
assert [x[1] for x in ref['windows']['statements']]==[1338,2009,2034,2037,2262]
assert ref['windows']['script_count']==901
from collections import Counter
reads=Counter()
for label,case in cases.items():
    for item in case['native']:
        assert [item['kind'],item['value']]==raw[case['sample']]['fields'][item['field']]
        assert item['at'] in case['op_offsets']
        reads[item['field']]+=1
assert reads==dict(damageyaw=12,damagedir=2,damagelocation=5)
assert cases['switch']['result']==cases['continue']['argument']==0
assert cases['cover']['threads']==[[2280,2614,0]] and cases['normal']['threads']==[[232,2614,0]]
assert cases['cross']['threads']==[[338,None,0]]
assert cases['yaw0']['clip']==cases['yaw90']['clip']==cases['high']['clip'] and len({cases[k]['clip'] for k in ['yaw0','yaw180','mid']})==3
assert cases['death']['op_offsets'][-1]==319 and cases['flag']['op_offsets'][-1]==161
for k in ['actor_weapon_fields','actor_script_fields']:
    assert 'src/game/gsc_host/g_cod1_'+k+'.inc' in parts
locations={}
for k,terms in {
 'gsc_host/g_cod1_gsc_test.c':['gsc_session_select_map_actor_program','gsc_session_admit_actor_bootstrap','GscMapItemSelect(error'],
 'gsc_host/g_cod1_map_items.inc':['gsc_session_select_map_items('],
 'cod1_gsc/gsc_session_map_item_actor_fields.inc':[':session_actor_read(s,&ref,field,&result,error,cap)'],
 'cod1_gsc/gsc_session_actor_bootstrap.inc':['s->actor_bootstrap.fields.read('],
 'gsc_host/g_cod1_actor_bootstrap_host.inc':['host.fields=*G_Cod1ActorTrainingFieldHost()'],
 'gsc_host/g_cod1_actor_weapon_fields.inc':['return ActorScriptFieldRead(user,input,name,out,error,size)'],
 'gsc_host/g_cod1_training_carbine_host.inc':['return fields->read(fields->user,ref,name,out,error,size)'],
 'gsc_host/g_cod1_actor_script_fields.inc':['ActorDamageFieldOwner(input,name,&lease)']}.items():
    p=s/'src/game'/k
    lines=text(p).splitlines()
    hits=[[i for i,line in enumerate(lines,1) if term in line] for term in terms]
    assert all(hits),k
    locations[k]=dict(input=pin(p.read_bytes()),lines=hits)
r['route']=locations
r['observed']=dict(original=22,reads=reads,installed_scripts=901,
    modes=['classic','stack','stack_wait_event_archive'],
    per_mode=dict(sessions=10,completed=4,refused_yaw=2,refused_dir=2,retired=2))
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

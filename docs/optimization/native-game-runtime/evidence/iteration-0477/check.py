from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0477').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","g_cod1_body_animation.h","probe.c","probe.cmd","fixture.py","parts.json","plain.txt","check.py"]:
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
r=dict(experiment='E0479',parent='d868c7bb0d9c023b3c1f8d2d829a06ae250498f9',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0476/original.py','iteration-0475/original.py','iteration-0474/original.py','iteration-0474/phase.py','iteration-0473/original.py','iteration-0472/original.py','iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    assert {Path(p).name for p in local}>={'probe.c','cod1_xanim_instance.h','g_cod1_actor_clone_storage45.h','registry.inc','g_cod1_body_animation.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    assert log.count(b'warning C')==log.count(b'warning C4102')==577
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output==b'PASS transferred=2 cancelled=17 reused=2 stale_handles=2 headers=320\r\n'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
cases=ref['cases']
assert [c['label'] for c in cases]==['shared','server','partial','revisit']
for c in cases:
    label=c['label']
    shared=int(label!='server')
    assert c['dispatch']==[[94,40],[94,144],[146,0],[105,0],[123,0],[122,0],[146,0]]
    assert c['release']==[2,1]
    calls=['advance','frame','queue','scheduler','drained','prepare']
    if label=='partial':calls+=['slice','scheduler']
    calls+=['step','slot','trajectory','think13','stage7']
    if label=='revisit':calls+=['slot']
    assert calls==c['calls']
    assert [c[k] for k in ('kind','frame','flag','trajectory','handler','deadline')]==[13,3,0,8,1,17150]
    assert c['pose']==[1,17000,500,872415232,0,0]
    assert [v['phase'] for v in c['banks']]==['install','94','94','create','146','105','after','123','122','146','next']
    for j,v in enumerate(c['banks']):
        alive1=int(j<(5 if shared else 2))
        alive2=int(j<(5 if shared else 3))
        assert v['objects']==[alive1,alive2,int(j>=3)]
        assert v['old']==[int(j<2),shared*int(j<5)]
        assert v['new']==[2 if j<3 else 3,2*shared if j<5 else 3]
        assert v['selected']==alive1
        assert v['index']==([1,2,0] if j<6 else [0]*3)
        assert v['regions']==([0,2,0,0,0,3] if j<6 else [0]*6)
        assert v['refs']==[4 if j<6 else 3]*3
        assert v['count']==(3 if j<6 else 1)
        assert v['clock']==[0x3e800000,0x3e000000 if j<8 else 0x3e800000,4 if j<8 else 0x40004,0,0x3f800000,0x3f800000]
r['observed']=dict(original_conversions=4,engine_dispatches=28,old_rows_released=8,
    kind13_ticks=4,handler1_calls=4,controlled_early_partial=1,revisit=1,
    game_moves=2,callback_refusals=17,source_reuse=2,stale_handles=2,header_pair_bytes=320)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

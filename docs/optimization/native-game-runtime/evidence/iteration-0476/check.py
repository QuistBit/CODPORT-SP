from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0476').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["server.c","QUESTION.txt","original.py","REFERENCE.json","g_cod1_body_pool.h","probe.c","probe.cmd","fixture.py","parts.json","plain.txt","check.py"]:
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
r=dict(experiment='E0478',parent='b95e10f53014b7d5e4251807c6139455f72d7bda',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0475/original.py','iteration-0474/original.py','iteration-0474/phase.py','iteration-0473/original.py','iteration-0472/original.py','iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    assert len(items)==2
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','server.c','server.inc','server.h','cod1_xanim_instance.h','g_cod1_actor_clone_storage45.h','registry.inc','g_cod1_body_pool.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    assert log.count(b'warning C')==log.count(b'warning C4102')==577
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output==b'PASS cases=10 distances=85 evictions=9 transfers=3 replacements=1 actor_denials=6 generic_retire=1\r\n'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
cases=ref['cases']
labels=['single','zero','tie','far','tail','owned','rounded','next','hole','last']
assert [c['label'] for c in cases]==labels
incoming=0x12121212
for c in cases:
    idx=c['slot']
    old=40+idx
    tree=0x34343434+idx
    full=not c['empty']
    owned=c['label']=='owned'
    assert len(c['dist'])==(c['cap'] if full else idx)
    assert idx==(c['dist'].index(max(c['dist'])) if full else min(c['empty']))
    assert c['row']==[incoming,144] and c['tree']==tree
    assert c['inuse']==1 and c['deadline']==17100
    assert c['lookups']==([tree] if full else [])+[incoming] and c['lookup']==incoming
    order=['convert_entry','api88','post:killanimscript','retire_team','retire_team']
    if full:order+=['unlink','free94:'+str(old)]
    order+=['api88','post:death','free94:144','create92','initial','link:0x2004d6d8','stage7','service146']
    if full:order+=['tree105']
    if owned:order+=['tree90']
    assert c['events']==order
    assert c['free']==([0,1,1] if c['label']=='tail' else [1,1,0] if full else [0,0,0])
    before=[tree,old if full else 2**32-1,incoming]
    empty=[tree,2**32-1,incoming]
    after=[incoming,144,tree]
    prior=[31+idx,1] if full else [0,0]
    retired=[32+idx,0] if full else [0,0]
    queued=[int(full and not owned),int(owned)]
    zeros=[0,0]
    marks=[]
    def add(pc,bank,state,queues):
        marks.append([hex(0x20000000+pc),*bank,*state,*queues])
    add(0x4cca0,before,prior,zeros)
    if full:
        for pc in (0x46200,0x46296):add(pc,before,prior,zeros)
        add(0x46314,before,prior,queued)
        for pc in (0x46472,0x464c0):add(pc,empty,prior,queued)
        add(0x4cda3,empty,retired,queued)
    add(0x4d631,empty,retired,queued)
    for pc in (0x4d66d,0x448f0,0x44908,0x4d689,0x46a00):add(pc,after,retired,queued)
    add(0x1fa3c,after,retired,zeros)
    assert c['marks']==marks
    ops=[105,90] if owned else [105] if full else []
    assert c['drain']==[[op,0x67676767 if owned else tree,tree,incoming,*queued] for op in ops]
assert cases[6]['dist']==[0x4b800000]*2 and cases[7]['dist']==[0x4b800000,0x4b800001]
assert sum(len(c['dist']) for c in cases)==85
r['vectors']=pin((w/'vectors.txt').read_bytes())
r['observed']=dict(original_conversions=10,full=9,distances=85,controlled_reentrant_lookups=19,
    deferred_105=9,deferred_90=1,server_teardowns=3,same_key_model_replacement=1,
    stale_server_keys=3,changed_game_allocation=1,ordinary_selector_actor_denials=6,generic_retire=1)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

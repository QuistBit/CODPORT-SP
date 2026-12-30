from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0472').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","g_cod1_actor_ground6.h","probe.c","probe.cmd","vectors.py","plain.txt","check.py"]:
    actual=text(w/name)
    assert actual==text(where/name)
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
r=dict(experiment='E0474',parent='021be50611dfb6d123604036bffdcc19ae195243',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    assert {Path(p).name for p in local}=={'probe.c','g_cod1_actor_ground6.h','bg_cod1_active_prone14.h','bg_cod1_actor_prone14.h','cod1_actor_prone_controller14.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    assert log.count(b'warning C')==log.count(b'warning C4102')==1282
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output==b'PASS rows=31 traces=211 links=4 tags=5 controls=6\r\n'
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
assert calls==dict(enter6=19,think6=19,initial=11,refresh=11,link=4,tag=5)
lengths=Counter(len(c['traces']) for c in cases)
assert lengths=={9:9,10:13,0:9}
for row in cases:
    a,h,z=row['before'],row['after'],row['controller']
    if row['entry']:
        assert h['clock']==[17000,400,17050,17550]
        assert row['calls'][:2]==['enter6','initial' if row['traces'] else 'think6']
    else:
        assert ('link' in row['calls'])==(row['delta']>=500)
        assert bool(row['traces'])==bool(a['cells'][0])
    assert (z!=h)==(row['label']=='attached_active')
    if row['traces']:
        assert h['cells'][0]==1 and 'tag' not in row['calls']
        pcs=[t['pc'] for t in row['traces']]
        order=['0x2004d1b8']+['0x2004cecd','0x2004cf20','0x2004cfe3','0x2004d036']*2+['0x2004d2be']
        assert pcs==order[:len(pcs)]
        assert all(t['mask']==row['mask']&0xfdff3fff for t in row['traces'])
r['vectors']=pin((w/'vectors.txt').read_bytes())
r['observed']=dict(calls=calls,trace_count=211,by_queries={str(k):v for k,v in lengths.items()},
                   entries=19,isolated_tails=12,controller_probes=31,late_controls=6)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

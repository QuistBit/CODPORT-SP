from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0475').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","g_cod1_actor_conversion.h","probe.c","probe.cmd","fixture.py","parts.json","plain.txt","check.py"]:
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
r=dict(experiment='E0477',parent='55dd148a6dde21180ed5170e5b337d2b9bd99f57',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
for f in ('iteration-0474/original.py','iteration-0474/phase.py','iteration-0473/original.py','iteration-0472/original.py','iteration-0470/original.py','iteration-0470/BUILD_INPUTS.json','iteration-0469/BUILD_INPUTS.json','iteration-0469/REFERENCE.json','iteration-0469/original.py','iteration-0463/original.py','iteration-0461/REFERENCE.json','iteration-0420/compiler.py','iteration-0288/NOTIFY_ARGUMENT_FLOW.json'):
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
    assert {Path(p).name for p in local}>={'probe.c','bg_cod1_active_prone14.h','registry.inc','g_cod1_actor_conversion.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    assert log.count(b'warning C')==log.count(b'warning C4102')==0
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output==b'PASS cases=12 support=7 peers=36 stale=72\r\n'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert b['reference'][k]==ref[k]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
cases=ref['cases']
assert [c['label'] for c in cases]==['wake','second','active','expired','mode8','settled','exit','flag','clear','model','long','foreign']
for c in cases:
    label=c['label']
    foreign=label=='foreign'
    support=label in ('wake','second','expired','clear','model','long','foreign')
    assert c['identity']==[144,13,1,17100,8,1,2]
    assert c['slot']==int(label=='second') and c['lookup']==0x12121212
    assert c['claim_before']==[1,1,1,1,1,2,1]
    assert c['claim']==c['after']==([0,0,0,1,1,2,1] if foreign else [0,0,0,0,0,1,1])
    assert c['enemy_count']==0
    assert c['queries']==9*support and ('sample' in c)==support
    assert c['final'][:2]==[0x12121212,144]
    if not support:assert c['final'][2:]==c['saved']
    else:assert c['final'][2:]==[1,17050 if label in ('expired','clear') else 17000,500,872415232,0,0]
    order=['finish','group','retire_team','retired_team','result:2','convert_entry','api88',
        'post:killanimscript','retire_team','retire_team','api88','post:death','free94']
    if label=='model':order.append('create92')
    if support:order.append('initial')
    assert c['events']==order+['link:0x2004d6d8','stage7','service146']
    m=c['marks']
    pcs=[0x4c550,0x4c676,0x72f10,0x4c689,0x4d57b,0x4cca0,0x4d631,0x4d66d,0x4d679,0x448f0,0x4d689,0x4d699]
    if support:pcs.append(0x4d6c4)
    pcs.extend([0x4d6cf,0x4e75c])
    assert [hex(0x20000000+x) for x in pcs]==[r[0] for r in m]
    for j,r0 in enumerate(m):
        assert r0[1:5]==[int(j<2),int(j<3),0 if j<4 else 2**32-17,0 if j<3 else 2**32-33]
        actor=0x12121212
        body=0x34343434+c['slot']
        assert r0[5:]==([actor,body,2**32-1] if j<7 else [body,actor,144])
    for j in range(3):
        live=j!=2
        enemy=j!=1 or foreign
        tm=2 if j==0 else 1
        due=18200 if label=='long' else 17060
        p=[0x90cafe,144,1,int(j!=1),1,33,44,due,int(enemy),1200*enemy,144,1,144,144,1]+[1]*24
        assert p==c['before'][j]
        if live:
            p[5]=0
            if tm==2 and enemy:p[7]=max(due,17550)
            p[8:11]=[0,0,0 if tm==2 else -1]
            p[14]=0
            for k in (0,2,3):p[15+k*6:21+k*6]=[0,0,1,1,1,0]
        assert p==c['team'][j]
        if live:p[:5]=[0x07ffcafe,2047,0,0,int(j==1)]
        assert p==c['actor'][j]
        if live:p[4]=0
        p[11:14]=[0,2047,2047]
        assert p==c['entity'][j]
r['vectors']=pin((w/'vectors.txt').read_bytes())
r['observed']=dict(original_frames=24,conversions=12,team_cleanup_entries=36,peer_rows=36,stale_or_inactive_checks=72,
    support_passes=7,trace_count=63,model_create=1,lookup_transferred_tree=12,
    unchanged_retire_helper_keeps_enemy=True,unchanged_retire_helper_keeps_favorite=True)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])

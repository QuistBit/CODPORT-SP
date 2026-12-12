from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0419').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==3 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='4d20b4e0080e958d77d724acc2412d9e386952aec7d008cf3e3143f22d90b046'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0421','parent':'72f9596196276a8adcfdf081baf15fa0c05dc87f','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-result'
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
extract=Path(__file__).parent/'extract.py'
exec(extract.read_text(encoding="utf-8-sig"),{'__name__':'verify'})
for k,n in [('paired-plain',4),('paired-asan',4),('flow',1),('ir',1)]:
    inputs={}
    deps=list((w/k/'deps').glob('*.json'))
    assert len(deps)==n
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    if n==4:
        assert {'probe.c','types.inc','baseline.inc','candidate.inc','common.inc',
                'candidate-src/src/game/cod1_gsc/gsc_fixture.c',
                'candidate-src/src/game/cod1_gsc/gsc_session.c',
                'candidate-src/src/qcommon/cod1_actor_generic_tree14.h'}<=inputs.keys()
    else:
        assert k+'.c' in inputs
    log=(w/k/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['paired-plain']==r['components']['paired-asan']
print(r['components']['paired-plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==12 and 'subtreeComparisons=420 ordinals=2078 fallback=1 invalid=1'==lines[1]
assert all(x.endswith('old=56/3682220 new=1/66496') for x in lines[2:])
assert sum('kept=1' in x for x in lines)==4
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
assert len((w/'ir.txt').read_text().splitlines())==10
assert len((w/'flow.txt').read_text().splitlines())==8 and (w/'flow.txt').read_text().count('calls=AB times=17100/17150')==2
assert sum(x['constructor'] for x in json.loads((w/'ORIGINAL.json').read_bytes())['rows'] if 'constructor' in x)==9
assert sum(x['rows_229_at_one_while_273_progresses'] for x in json.loads((w/'PRONE_FLOW.json').read_bytes())['slots'].values())==41
from statistics import median
cpu=[t.split(',') for t in (w/'cpu.txt').read_text().splitlines()[1:]]
assert [x[0] for x in cpu]==list('01100110') and all(int(x[1])==2500 for x in cpu)
r['measurements']={}
for k in ('0','1'):
    rows=[dict(user_us=int(u)/25000,kernel_us=int(kr)/25000,thread_us=(int(u)+int(kr))/25000,wall_us=float(wall)*400) for i,n,u,kr,wall in cpu if i==k]
    med={key:median(row[key]for row in rows)for key in rows[0]}
    print(k,med)
    r['measurements'][k]={'samples':rows,'median':med}
for name in ['../iteration-0418/human.atr','../iteration-0418/other.atr','pose.txt','887.bin','888.bin','889.bin','899.bin','900.bin']:
    r['inputs'][name]=pin((w/name).read_bytes())
assert r['inputs']['../iteration-0418/human.atr']['sha256']=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['common.inc','types.inc','baseline.inc','candidate.inc','probe.c','flow.c','ir.c','probe.cmd','ir.cmd','build_game.cmd','paired-plain.txt','paired-asan.txt','cpu.txt','ir.txt','flow.txt','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['ir/test.exe','flow/test.exe','game-result/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe','paired-plain/test.exe','paired-asan/test.exe','paired-plain/gsc_fixture.obj','paired-plain/gsc_session.obj','paired-plain/gsc_native_imports.obj']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-result/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)

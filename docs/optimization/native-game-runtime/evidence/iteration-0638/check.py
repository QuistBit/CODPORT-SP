from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0638').resolve()
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if where.resolve()==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
ev=Path('docs/optimization/native-game-runtime/evidence')
def event_text(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return blob.decode('utf-8-sig')
def previous(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return json.loads(blob)
for name in ["QUESTION.txt","prepare.py","edits.json","g_cod1_entity_delete_item.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","inputs.py","DEFS.json","peers.json","peers.rsp","fixture.c","delete.c","delete.cmd","prepare_vm.py","entity-setup.inc","vm.c","vm.cmd","resources.py","stock.txt","plain.txt","control.txt","probe.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'inputs.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(636,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert record['base']=='E0626' and record['abi']==[86,61] and record['protocol']==61
assert len(fixture['peers'])==56
assert len(replay['targets'])==7 and sum(t['tu'] for t in replay['targets'].values())==299
assert record['linked_old_objects']==55 and len(record['compiled'])==5
assert record['artifacts']['qagamex86.dll']==pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
assert {k:v for k,v in record['artifacts'].items()if k!='qagamex86.dll'}=={k:v for k,v in replay['artifacts'].items()if k!='qagamex86.dll'}
g=read(w/'game-inputs.json')
wolf=read(w/'wolf-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
assert replay['targets']['wolf']['revision_aware_inputs']==aggregate(wolf)
assert len(g)==1116 and len(wolf)==304
cases={};data={};logs={}
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local


runpy.run_path(str(where/'prepare_vm.py'),run_name='verify')
origin=w.parent/'iteration-0636'
prior=read(origin/'game-inputs.json')
assert aggregate(prior)==previous_proof['game_inputs']
assert set(g)==set(prior)|set(source['changes'])
assert {k for k in g if g[k]!=prior.get(k)}==set(source['changes'])
failed=previous(637,'ENTRY.json')['failed']
assert failed['script_line']==541
import zipfile
resources=read(w/'DEFS.json')
assert len(resources)==48
index={}
for p in sorted(Path(sys.argv[1]).glob('pak*.pk3')):
    with zipfile.ZipFile(p) as z:
        for f in z.infolist():
            k=f.filename.lower().replace(chr(92),'/')
            if k.startswith('weapons/sp/') and not f.is_dir():
                index[hashlib.sha256(k[11:].encode()).hexdigest()]=(p,f)
assert len(index)==48
for key,size,digest in resources:
    p,f=index[key]
    with zipfile.ZipFile(p) as z:assert pin(z.read(f))==dict(bytes=size,sha256=digest)
classes=[4,6,7,8,9,13,14,16,17,18,19,20,27,28,29,30,31,33,35,38,39,40,41,42,43,46]
weapons=[34,35,11,38,5,14,37,40,2,36,36,13,43,39,41,3,32,7,33,44,42,45,18,18,6,12]
def checkcase(vm,old,rows):
    expected=[]
    if vm:
        for stack in range(2):
            for pose in range(6):
                expected.append(f'flow stack={stack} attach={pose} '+(
                  'rc=0 unlink=1 live=1 item=1 notices=0 prior-refusal' if old else
                  'rc=1 unlink=1 live=0 item=0 notices=3 t50=60,70,71 t100=81,82,83 active=0'))
        expected.append('PASS deletion VM cases=12')
    else:
        for c,wp in zip(classes,weapons):
            for a in range(3):
                for p in range(6):
                    expected.append(f'delete c={c} arg={a} kind={p} tr={int(p in (2,4))} wp={wp} fault=0 '+(
                      'rc=0 checks=2 death=1 unlink=1 linked=0 alive=1 same=1 attached=0 item=1 retired=0 exact=0 changed=0' if old else
                      'rc=1 checks=5 death=1 unlink=1 linked=0 alive=0 same=0 attached=0 item=0 retired=1 exact=1 changed=0'))
        if not old:
            for n in range(1,53):
                changed=n in (3,6,13,34,35,43)
                checks=0 if n>=44 else 5 if n>=42 else 3+n%2 if n>=32 else 1 if n<=3 or n==5 else 2
                values=[n==43,checks,4<=n<=43,11<=n<=43,(n<=11 or n>=44) and n not in (3,6,46),n!=42,not changed and n!=42,(n<=10 or n>=44) and not changed,n not in (42,43),n<=3 or n>=42,n==42,changed]
                keys='rc checks death unlink linked alive same attached item retired exact changed'.split()
                expected.append(f'delete c=14 arg=1 kind=2 tr=1 wp=37 fault={n} '+' '.join(f'{k}={int(v)}' for k,v in zip(keys,values)))
        expected.append('PASS deletion variants=78 cases=468 '+('faults=0 committed=0 reused=0' if old else 'faults=50 committed=2 reused=6'))
    assert len(rows)==len(expected)
    for r,e in zip(rows,expected):assert r==e,(r,e)
for name in ('stock','plain','asan','control','probe','legacy'):
    vm=name in ('control','probe','legacy')
    old=name in ('control','stock')
    checked=name in ('asan','legacy')
    group='checked' if checked else 'selected'
    inherited=fixture['prior']['item_components'][group]['objects']
    inherited={k:inherited[k] for k in ('trigger.obj','context.obj','item.obj')}
    d=w/name
    files=list((d/'deps').glob('*.json'))
    assert [p.name for p in files]==[('vm' if vm else 'delete')+'.c.json']
    local=deps(files)
    assert len(local)==458+vm-old
    for k,v in local.items():
        if '/candidate-src/' in k:
            prefix,path=k.split('/candidate-src/')
            assert prefix==('iteration-0636' if old else 'iteration-0638')
            assert (prior if old else g).get(path)==v,path
    raw=(d/'compile.log').read_bytes()
    warnings=Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore')))
    expected=dict(C4005=1,C5287=1,C4405=1,C4101=2,C4102=2070,C4090=2)
    if checked:expected.update(C4731=2,C5073=2)
    assert warnings==expected
    log=w/(name+'.txt')
    checkcase(vm,old,text(log).splitlines())
    cases[name]=dict(inputs=aggregate(local),local=len(local),inherited=inherited,warnings=warnings,
      log=pin(log.read_bytes()),compiler=pin(raw),binary=pin((d/'test.exe').read_bytes()))
    print(name,len(local),sum(warnings.values()),flush=True)
for a,b in [('plain','asan'),('probe','legacy')]:
    for k in ('inputs','log'):assert cases[a][k]==cases[b][k]
summary=dict(experiment='E0640',base='E0638',live_origin='E0639',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=aggregate(resources),
    fixture_objects=aggregate(fixture['peers']),base_rebuild=record['base_rebuild'],
    observed=dict(previous_failure=failed,classes=26,variants=78,normal=468,early_refused=50,committed=2,reused=6,
      vm_sessions_per_binary=12,world_sources=previous_proof['observed']['world_sources'],
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0640 confirmed',record['artifacts']['qagamex86.dll']['sha256'])

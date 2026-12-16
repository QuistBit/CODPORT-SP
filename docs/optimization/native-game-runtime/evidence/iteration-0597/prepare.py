"""Verify E0596 against the accepted E0598 run. Build a clean x86 compiler input set.
This script reads source inputs only and never launches a game.
"""
import json,subprocess,hashlib,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0597')
r=w.parent
base='acb113fc573b912c8237bf01ced4894f55b0180e'
gitroot=Path.cwd()
ev=Path('docs/optimization/native-game-runtime/evidence')
source=Path(__file__).parent
before=r/'iteration-0589'
game=r/'iteration-0594'
candidate=game/'candidate-src'
stage=w/'candidate-src'
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def agg(data):return pin(json.dumps(data,sort_keys=True,separators=(',',':')).encode())
def lf(data):return data.replace(b'\r\n',b'\n')
def prev(n,f):
    p=ev/f'iteration-{n:04d}'
    meta=json.loads(git('show',base+':'+p.as_posix()+'/MANIFEST.json'))
    raw=git('show',base+':'+p.as_posix()+'/'+f)
    assert pin(raw)==meta['files'][f],f
    return json.loads(raw)
def store_record(name,data):
    p=w/name
    b=(json.dumps(data,indent=2,sort_keys=True)+'\n').encode()
    if __name__=='verify' or p.exists():assert p.read_bytes()==b,p
    else:
        with p.open('xb') as f:f.write(b)
def paths(folder):
    return {p.relative_to(folder).as_posix():p for p in (folder/'src').rglob('*') if p.is_file()}
assert git('rev-parse',base+':src').strip()==b'3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert git('rev-parse',base+':tools').strip()==b'15230c4472c9f8482d45d826e29322dd9438b0cb'
assert w.resolve()==gitroot/w and stage.resolve()==gitroot/stage
original=prev(589,'BUILD_INPUTS.json')
approved=prev(594,'BUILD_INPUTS.json')
natural=prev(596,'ENTRY.json')
assert natural['natural_entry'] and natural['source_set']==approved['source']['after']
assert natural['user_test']['exact_failure_block_equal']
assert natural['failed']['script_line']==2519
assert natural['runtime_inputs']['qagamex86.dll']==approved['artifacts']['qagamex86.dll']
assert prev(596,'DELIVERY.json')['candidate']==natural['source_set']
assert original['abi']==approved['abi']==[85,61] and original['protocol']==approved['protocol']==61
raw={k:p.read_bytes() for k,p in paths(candidate).items()}
assert len(raw)==1942 and agg({k:pin(v) for k,v in raw.items()})==approved['source']['after']
recipes=['tools/windows-x86.json','tools/windows-headers.json']
for k in recipes:
    raw[k]=(candidate/k).read_bytes()
    assert pin(raw[k])==approved['inputs'][k]
recipes_by_target=json.loads(raw[recipes[0]])
header_sets=json.loads(raw[recipes[1]])
revisions={v for group in header_sets.values() for v in group.values()}
assert len(revisions)==31
driver='tools/build_windows.py'
raw[driver]=git('show',base+':'+driver)
others=['main/training_player.cfg','main/ui/menudef.h']+['packaging/windows/'+q for q in (
    'wolfconfig.cfg','Play-Training.cmd','Play-Training-Multi.cmd','Play-Training-Single.cmd',
    'Play-Training-Native.cmd','Play-Training.ps1','THREADING-MODES.md')]
for k in sorted(revisions.union(others)):
    path=candidate/k
    raw[k]=path.read_bytes()
for k in approved['source']['revision_headers']:
    assert raw['src/game/q_shared.h']==raw[k]
approved_targets={**original['targets'],**approved['targets']}
maps={}
for name,defn in approved_targets.items():
    where=game if name=='game' else before
    files=read(where/(name+'-inputs.json'))
    assert agg(files)==defn['revision_aware_inputs']
    for k,h in files.items():
        p=next((k2 for k2 in raw if k2.lower()==k.lower()),None)
        assert p is not None and pin(raw[p])==h,(name,k)
    maps[name]=files
assert sum(q['tu'] for q in approved_targets.values())==299
if __name__!='verify':
    assert not stage.exists()
    stage.mkdir()
for k,v in raw.items():
    path=stage/k
    assert path.resolve()==gitroot/path
    normalized=lf(v)
    if __name__=='verify':
        assert path.read_bytes()==normalized,k
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as f:f.write(normalized)
after={k:pin(lf(v))for k,v in raw.items()}
report=dict(experiment='E0599',parent=base,candidate=approved['source']['after'],protocol=61,original_abi=[85,61],
    normalized_sources=agg({k:v for k,v in after.items() if k.startswith('src/')}),input_set=agg(after),
    raw_input_set=agg({k:pin(v)for k,v in raw.items()}),input_count=len(raw),
    normalized_header=after['src/game/q_shared.h'],build_driver=after[driver],revision_count=len(revisions))
store_record('SET.json',report)
print('canonical LF',len(raw),report['normalized_sources']['sha256'])

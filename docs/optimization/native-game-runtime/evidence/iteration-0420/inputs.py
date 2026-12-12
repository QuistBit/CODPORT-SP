from pathlib import Path
import hashlib,json,difflib,re
base=Path('build/native-game-runtime').resolve()
work=base/'iteration-0420'
def sha(b):return hashlib.sha256(b).hexdigest()
def profile(path):
    inputs=path/'obj/inputs'
    deps=list((path/'obj/game/dependencies').glob('*.json'))
    names=set()
    for p in deps:
        d=json.loads(p.read_bytes())['Data']
        for k in [d['Source']]+d['Includes']:
            f=Path(k)
            if f.is_relative_to(inputs):names.add(f.relative_to(inputs).as_posix().lower())
    logs=b''.join(p.read_bytes() for p in (path/'obj/game').glob('compile-*.log'))
    assert len(deps)==60 and b'C4013' not in logs and b'error C' not in logs
    print(len(names),len(deps),logs.count(b'warning C'))
    return {n:sha((inputs/n).read_bytes())for n in sorted(names)},dict(TUs=len(deps),local=len(names),warnings=logs.count(b'warning C'),dll=sha((path/'bin/qagamex86.dll').read_bytes()))
a=base/'iteration-0334/course-retirement-game'
b=work/'trace-game'
left,old=profile(a)
right,new=profile(b)
assert left.keys()==right.keys()
assert old['dll']=='da9cebb05c56ede91f19a080cdbf7f062fcf0c55a96898664ab770c156b2607e'
delta={k:[left[k],v] for k,v in right.items() if v!=left[k]}
print(list(delta))
assert set(delta)=={'src/game/cod1_gsc/gsc_vm_'+s+'.inc' for s in ('results','event_payloads','r232_actor_animations','r232_actor_look')}
for k in delta:
    before,after=[(p/'obj/inputs'/k).read_text(encoding="utf-8").splitlines() for p in [a,b]]
    assert not [s for s in difflib.ndiff(before,after) if s.startswith('- ')]
def group(d):return sha(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
print(new)
(work/'INPUTS.json').write_bytes((json.dumps(dict(old=old,new=new,before=group(left),after=group(right),changed=delta),indent=2)+'\n').encode())

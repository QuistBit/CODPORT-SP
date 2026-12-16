"""Trace the source inventory using the existing commit's evidence; no writes to the source trees."""
import sys,json,hashlib,subprocess,collections
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0597')
initial=w.parent/'iteration-0458'/'candidate-src'
final=w.parent/'iteration-0594'/'candidate-src'
parent='acb113fc573b912c8237bf01ced4894f55b0180e'
ev=Path('docs/optimization/native-game-runtime/evidence')
def git(*a):return subprocess.check_output(['git',*a]).strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def scan(root):return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def lf(b):return b.replace(b'\r\n',b'\n')
def files_at(paths):
    data=('\n'.join(parent+':'+s for s in paths)+'\n').encode()
    response=subprocess.check_output(['git','cat-file','--batch'],input=data)
    raw={}
    for s in paths:
        info,response=response.split(b'\n',1)
        h,kind,d=info.split()
        assert kind==b'blob'
        n=int(d)
        raw[s]=response[:n]
        assert response[n:n+1]==b'\n'
        response=response[n+1:]
    assert not response
    return raw
assert git('rev-parse',parent+':src').decode()=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert git('rev-parse',parent+':tools').decode()=='15230c4472c9f8482d45d826e29322dd9438b0cb'
# One record per input set, including explicit reuse. The two other iterations have no successor source set.
def path(n,k):return (ev/f'iteration-{n:04d}'/k).as_posix()
numbers=[j for j in range(458,595) if j not in (461,593)]
meta=files_at([path(j,'MANIFEST.json') for j in numbers])
manifest={j:json.loads(meta[path(j,'MANIFEST.json')])['files'] for j in numbers}
selected={j:('source.json' if 'source.json' in manifest[j] else 'BUILD_INPUTS.json')for j in numbers}
records=files_at([path(j,selected[j]) for j in numbers])
history={}
for j,k in selected.items():
    record=records[path(j,k)]
    assert pin(record)==manifest[j][k],j
    u=json.loads(record)
    if j==458:
        s=scan(initial)
        start=aggregate(s)
        assert start==u['isolated']['all']
        continue
    if k!='source.json':u=u['source']
    if j==538:unmodified=s.copy()
    if j==539:s=unmodified
    before=aggregate(s)
    if 'before' not in u:
        assert j in (*range(470,480),482) and not u.get('changes')
    else:assert u['before']==before,j
    for name,p in u.get('removed',{}).items():
        assert name=='src/game/g_cod1_turret_shot.h' and j==505 and p==s.pop(name)
    for name,p in u.get('changes',{}).items():
        assert name.startswith('src/') and set(p)=={'bytes','sha256'}
        s[name]=p
    assert aggregate(s)==u['after'],j
    history[j]=[before['sha256'],u['after']['sha256'],len(u.get('changes',{})),len(u.get('removed',{}))]
assert len(history)==134 and history[538][1]!=history[537][1] and history[539][0]==history[537][1]
after=scan(final)
assert after==s
tracked={n for n in git('ls-tree','-r','--name-only','-z',parent,'--','src').decode().split(chr(0)) if n}
new=set(after)-tracked
missing=tracked-set(after)
edits=set()
# Use blobs of the named parent, independent of line-ending configuration in the working tree.
def read_many(paths):
    for j in range(0,len(paths),32):
        yield from files_at(paths[j:j+32]).items()
for k,b in read_many(sorted(tracked.intersection(after))):
    if pin(b)!=after[k] and lf(b)!=lf((final/k).read_bytes()):edits.add(k)
changed=edits|new
for k in changed:(final/k).read_bytes().decode('utf-8')
assert (len(tracked),len(after),len(new),len(edits))==(1870,1942,73,295)
assert missing=={'src/game/g_cod1_turret_shot.h'}
targets=json.loads((final/'tools/windows-x86.json').read_bytes())
files={}
for name in targets:
    sub=w.parent/('iteration-0594'if name=='game'else'iteration-0589')
    files[name]={k.lower()for k in json.loads((sub/(name+'-inputs.json')).read_bytes())}
lookup=collections.defaultdict(list)
for k in sorted(changed):
    consumers=tuple(s for s in sorted(files) if k.lower() in files[s])
    lookup['+'.join(consumers) or 'no_consumer'].append(k)
counts={name:sum(k.lower() in subset for k in changed)for name,subset in files.items()}
assert counts==dict(game=311,cgame=30,renderer=6,wolf=60,ui=2,splines=0,botlib=0),counts
assert lookup['no_consumer']==['src/game/g_cod1_actor_animation.h','src/game/g_cod1_actor_traverse_core.h']
headers=json.loads((final/'tools/windows-headers.json').read_bytes())
revisions=sorted({v for data in headers.values()for v in data.values()})
outside={}
for k,b in read_many(revisions+['tools/windows-headers.json','tools/windows-x86.json']):
    a=(final/k).read_bytes()
    if lf(b)!=lf(a):outside[k]=pin(lf(a))
assert sorted(outside)==[f'tools/source-revisions/{q}/game/q_shared.h' for q in ('118C','453A')],outside
assert list(outside.values())==[pin(lf((final/'src/game/q_shared.h').read_bytes()))]*2
metadata={}
for k,rows in {
    'cod1_gsc/gsc_vm_state.inc':[202,235],
    'cod1_gsc/gsc_vm_arrays.inc':[327],
    'cod1_gsc/gsc_fixture.c':[6573],
    'gsc_host/g_cod1_entity_host.c':[465,466,484,485,1139]
}.items():
    lines=(final/'src/game'/k).read_bytes().splitlines()
    for line in rows:
        at=lines[line-1]
        assert b'control_metadata_name' in at or b'target' in at,(k,line,at)
        metadata[k+':'+str(line)]=pin(at)
report=dict(parent=parent,start=start,candidate=aggregate(s),source_records=len(history),
    evidence_pins=aggregate({k:pin(v) for k,v in records.items()}),transitions=aggregate(history),
    observation_only_0538=history[538],successor_0539=history[539],
    tracked=len(tracked),files=len(after),added=len(new),edited=len(edits),removed=sorted(missing),
    new_names=sorted(new),compiled_targets=counts,by_consumer=lookup,revision_overrides=outside,
    metadata=metadata,metadata_scalar_readonly=True,direct_map_attempt=False)
data=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
p=w/'AUDIT.json'
if __name__!='verify' and not p.exists():
    with p.open('xb') as f:f.write(data)
assert p.read_bytes()==data
print(len(history),counts,sorted(outside))

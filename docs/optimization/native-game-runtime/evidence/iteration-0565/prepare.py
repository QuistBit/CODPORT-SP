from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0565')
prev=w.parent/'iteration-0564'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0564/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0566' and b['source']['after']['sha256']=='b11176f863b36136ff71fcd826ddaee4c8a0c5515766555f0aa82e35cd148855'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
# Exclude the E0566 refusal instrumentation. Pin every input to the E0565
# source tree and account separately for each private and public bound.
ordinary=w.parent/'iteration-0563'/'candidate-src'
refset=json.loads(prior(563,'BUILD_INPUTS.json'))['source']['after']
reference=scan(ordinary)
assert aggregate(reference)==refset==b['source']['before']
cow=v+'gsc_vm_array_cow_r238.inc'
assert set(k for k,t in before.items()if reference.get(k)!=t)=={cow}
assert 'r238_capacity_report564' not in read(ordinary/cow)
storage='GSC_ARRAY_CONTAINER_STORAGE'
limit='array_container_limit(r)'
api='GSC_ARRAY_CONTAINER_CAPACITY'
# P: backing storage or physical index. L: selected logical bound.
# M: runtime-to-portable mapping, widen only its source ID map.
patches={"gsc_fixture.c":{"P":[464,465],"L":[],"M":[]},
"gsc_stack_exec.inc":{"P":[],"L":[367,368],"M":[]},
"gsc_vm_ai_arrays.inc":{"P":[],"L":[65,83],"M":[]},
"gsc_vm_animation_refs.inc":{"P":[50],"L":[],"M":[]},
"gsc_vm_array_collect.inc":{"P":[7,8,9,147],"L":[173],"M":[]},
"gsc_vm_array_cow_r238.inc":{"P":[26,29,81,95,127,141,185,186,232,251,252,253,292],"L":[82,128,179,207,214,256],"M":[]},
"gsc_vm_array_lookup55.inc":{"P":[9,41],"L":[],"M":[]},
"gsc_vm_arrays.inc":{"P":[133,134],"L":[31,145,346,498],"M":[]},
"gsc_vm_bullet_trace.inc":{"P":[],"L":[18],"M":[]},
"gsc_vm_cohort_storage.inc":{"P":[6],"L":[],"M":[]},
"gsc_vm_cow_lookup55.inc":{"P":[11,21],"L":[],"M":[]},
"gsc_vm_game_owner.inc":{"P":[],"L":[135],"M":[129]},
"gsc_vm_keybinding.inc":{"P":[],"L":[52],"M":[]},
"gsc_vm_node_queries.inc":{"P":[],"L":[113],"M":[]},
"gsc_vm_results.inc":{"P":[],"L":[1031,1032],"M":[]},
"gsc_vm_spawner_arrays.inc":{"P":[],"L":[49,66],"M":[]},
"gsc_vm_spawner_team_arrays.inc":{"P":[],"L":[33,50],"M":[]},
"gsc_vm_vehicle_nodes.inc":{"P":[],"L":[112],"M":[]}}
for file,roles in patches.items():
    filename=v+file
    original=read(ordinary/filename)
    lines=original.splitlines(True)
    for role,indices in roles.items():
        for number in indices:
            old=lines[number-1]
            assert api in old,(file,number,old)
            if role=='M':
                assert 'map['+api+'+1],source_ids['+api+']' in old
                lines[number-1]=old.replace(api,storage,1)
            else:lines[number-1]=old.replace(api,storage if role=='P' else limit)
    revised=''.join(lines)
    if file=='gsc_fixture.c':
        marker='typedef struct { int count, numeric_count, keybinding; } ArrayContainer;'
        revised=sub(revised,marker,"/* Private VM backing. Reserve the existing root budget plus at most one\n * more container per member. Collection requests and the inter-map game\n * graph retain their separate, narrower contracts. */\nenum { GSC_ARRAY_CONTAINER_STORAGE = GSC_ARRAY_CONTAINER_CAPACITY + GSC_ARRAY_ENTRY_CAPACITY };\n"+marker)
        marker='#include "gsc_stack_value.inc"'
        revised=sub(revised,marker,"/* Both authenticated, post-bootstrap map continuations select the\n * lifetime directory after validating the owner. Only those sessions\n * can consume the additional storage. Other profiles still stop at 256. */\nstatic int array_container_limit(const GscRuntime *r) {\n    return r->expand_map_tasks && r->lifetime_enabled &&\n           r->r237_frame_buckets_enabled && r->r243_thread_start_enabled &&\n           r->r238_array_value_cow_enabled\n        ? GSC_ARRAY_CONTAINER_STORAGE : GSC_ARRAY_CONTAINER_CAPACITY;\n}\n"+marker)
    assert 'r238_capacity_report564' not in revised
    if b'\r\n' in (ordinary/filename).read_bytes():revised=revised.replace('\n','\r\n')
    put(root/filename,revised.encode())
assert set(k for k,t in scan(root).items()if reference.get(k)!=t)=={v+k for k in patches}
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==18,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))

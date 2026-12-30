from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0551')
prev=w.parent/'iteration-0550'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0550/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0552' and b['source']['after']['sha256']=='63b1c22bbf872240a7be85350e828d287255282e4c50c6f0f4bdd0af43dd8da9'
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
# Drop only the excluded E0552 reporting instrumentation. Require byte-for-byte
# identity with the last ordinary implementation as well as its source tree.
ordinary=w.parent/'iteration-0549'/'candidate-src'
refset=json.loads(prior(549,'BUILD_INPUTS.json'))['source']['after']
scan_reference=scan(ordinary)
assert aggregate(scan_reference)==refset==b['source']['before']
cow=v+'gsc_vm_array_cow_r238.inc'
assert set(k for k,t in before.items()if scan_reference.get(k)!=t)=={cow}
put(root/cow,(ordinary/cow).read_bytes())
needle='static int array_collect_at_boundary(GscRuntime *,Task *);'
edit(v+'gsc_vm_results.inc',before_line(needle,inc('threshold.inc')),
    ('r->array_count>=GSC_ARRAY_CONTAINER_CAPACITY*3/4','r->array_count>=array_container_scan_threshold(r)'))
edit(v+'gsc_stack_exec.inc',('r->array_count < GSC_ARRAY_CONTAINER_CAPACITY * 3 / 4','r->array_count < array_container_scan_threshold(r)'))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))

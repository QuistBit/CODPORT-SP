from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0561')
prev=w.parent/'iteration-0560'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0560/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0562' and b['source']['after']['sha256']=='24478a67a5b33acad8b9c9bb803dc36b76443ab36b0443f1aa05095df3cdccae'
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
edit(v+'gsc_fixture.c',
 ("    return runtime_start_configured_main(r,&certificate,current!=NULL);",
  "    /* A validated composed map owns its children across frames just as\n     * the placed-cohort continuation does. Grow the pointer directory\n     * only after both certificates have stayed current. */\n    if(current&&r->lifetime_enabled)r->expand_map_tasks=1;\n    return runtime_start_configured_main(r,&certificate,current!=NULL);"))
edit(v+'gsc_vm_lifetime.inc',
 ("/* R106 task storage policy. Legacy modes keep their embedded 32 monotonic\n * slots. Lifetime mode allocates at most 128 stable slots lazily: a live task's\n * Task, Frame and continuation pointers never move while spawning another.\n * Physical slot order is unrelated to scheduling; serial is the birth order.\n * This bounded allocation policy is not a claim about the original VM cap. */",
  "/* R106 task storage policy. Legacy modes keep 32 monotonic slots.\n * Lifetime mode starts with 128 lazy slots. Authenticated map starts\n * can grow the directory. Tasks, frames and continuations stay in place.\n * Physical slot order is unrelated to scheduling. Serial is birth order.\n * These storage choices do not imply a limit in the original VM. */"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))

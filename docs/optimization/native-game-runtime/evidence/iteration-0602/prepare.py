from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0602')
prev=w.parent/'iteration-0601'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0601/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0603' and b['source']['after']['sha256']=='352714ae386ec62cdcb7db4c9dc86c671a48b61f92448c6d5a5ff131c2365275'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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

entry=json.loads(prior(601,'ENTRY.json'))
assert entry['source_set']==b['source']['after'] and entry['failed']['main_not_started']
assert entry['failed']['helper']=='ActorControllerMapCapture' and not entry['starts']
assert entry['experiment']=='E0603' and not entry['accept_for_preview']
c=h+'g_cod1_actor_scripted_controller.inc'
p=h+'g_cod1_actor_placed_init.inc'
edit(c,before_line(' uint64_t generation,peer,look,loco;c1XAnimTree_t tree;',
                   ' const GscPlacedInitReturnRequest*placed;const void*service;\n'))
t=read(base/p)
a=t.index('/* This grant is nested in an actual returned dynamic INIT.')
z=t.index('static int ActorControllerMapFrame',a)
q=t.index('static int ActorControllerMapSame(',z)
end=t.index('static int ActorControllerMapCapture',q)
old=t[q:end]
k=old.index(' if(o->kind!=C1CTRL_INIT')
j=old.index('    !cod1EntityActive',k)
fresh=sub(old,old[k:j],' if(!ActorControllerMapSource(o)||\n')
fresh=sub(fresh,' const C1SpawnControllerScope*f=&cod1SpawnControllerScope;\n','')
u=t.index(' if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;',end)
v1=t.index(' m->peer=cod1GenericMapPeer;',u)
edit(p,(t[a:z],inc('source.inc')),
    ('  o->current==ActorSpawnControllerCurrent&&o->context==&cod1SpawnControllerScope&&','  ActorControllerMapSource(o)&&'),
    (old,fresh),(t[u:v1],inc('capture.inc')))
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))

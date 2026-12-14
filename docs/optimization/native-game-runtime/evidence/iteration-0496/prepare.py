from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0496')
prev=w.parent/'iteration-0495'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0495/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
marker='static void ActorMapTreeUnbind(unsigned i,uint64_t serial,const GscEntityRef*entity){'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,'''static void ActorMapDropRows(c1XAnimTree_t*t){
 if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
 free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;
 /* Preserve both the stable header and the row serial high-water mark. */
 if(t->revision!=UINT64_MAX)++t->revision;
 if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;
}
'''+marker),
 (''' if(!cod1MapTrees.deferred[i].used){
  if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
  free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;
 }
 /* Preserve row serials across reuse. Invalidate even an empty transaction. */
 if(t->revision!=UINT64_MAX)++t->revision;
 if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;''',''' if(!cod1MapTrees.deferred[i].used)ActorMapDropRows(t);
 else{
  if(t->revision!=UINT64_MAX)++t->revision;
  if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;
 }'''))
marker='#include "g_cod1_entity_delete_runtime_actor.inc"'
edit(h+'g_cod1_entity_host.c',(marker,read(source/'drain.inc')+'\n'+marker))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))

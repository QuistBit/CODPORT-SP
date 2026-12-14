from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0490')
prev=w.parent/'iteration-0489'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0489/BUILD_INPUTS.json').read_bytes())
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
marker=' c1XAnimTree_t other[C1MAP_OTHER_COUNT];'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,marker+'''
 C1GARecord body[C1MAP_BODY_COUNT];
 unsigned retained;
 int moving,cancelled;'''),
 (' for(i=0;i<C1MAP_OTHER_COUNT;i++){\n  const c1XAnimTree_t*t=', ''' if(cod1MapTrees.retained)for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  if(r->nodes&&ActorOverlap(p,n,r->nodes,sizeof(ActorCloneBlock45)))return 1;
 }
 for(i=0;i<C1MAP_OTHER_COUNT;i++){
  const c1XAnimTree_t*t='''),
 (' cod1MapTrees.ready=0;memset', ''' if(cod1MapTrees.moving)cod1MapTrees.cancelled=1;
 if(cod1MapTrees.retained){
  for(i=0;i<C1MAP_BODY_COUNT;i++)ActorGenericFreeOwned(cod1MapTrees.body+i);
  memset(cod1MapTrees.body,0,sizeof(cod1MapTrees.body));cod1MapTrees.retained=0;
 }
 cod1MapTrees.ready=0;memset'''))
marker='#include "g_cod1_actor_immediate_host.inc"'
edit(h+'g_cod1_entity_host.c',(marker,marker+'\n'+read(source/'body_transfer.inc')))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))

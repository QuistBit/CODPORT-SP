from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0494')
prev=w.parent/'iteration-0493'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0493/BUILD_INPUTS.json').read_bytes())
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
marker=' unsigned char closed[C1MAP_BODY_COUNT];'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,marker+'''
 unsigned char bodyByEntity[MAX_GENTITIES],detached[C1MAP_BODY_COUNT];'''),
 (' cod1MapTrees.closing=0;', ''' memset(cod1MapTrees.bodyByEntity,0,sizeof(cod1MapTrees.bodyByEntity));
 memset(cod1MapTrees.detached,0,sizeof(cod1MapTrees.detached));
 cod1MapTrees.closing=0;'''))
marker='int G_Cod1ScriptTreeBeforeClear(const GscEntityRef *);'
edit('src/game/g_cod1_entity_host.h',(marker,marker+'\nint G_Cod1BodyBeforeClear(const GscEntityRef *);'))
marker='        if (!G_Cod1ScriptTreeBeforeClear(&cod1FreeRef)) return;'
edit('src/game/g_utils.c',(marker,marker+'\n        if (!G_Cod1BodyBeforeClear(&cod1FreeRef)) return;'))
def prior(name):
    file=d/'iteration-0476'/name
    data=file.read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==json.loads((file.parent/'MANIFEST.json').read_bytes())['files'][name]
    return data.decode()
pool=prior('g_cod1_body_pool.h')
distance=pool[pool.index('static int C1BodyDistance('):pool.index('static int C1BodyChoose(')]
inc=h+'g_cod1_entity_host.c'
old=read(base/inc)
a=old.index('static int BodyAllocationHeld(const GscEntityRef*ref){')
z=old.index('/* Closing a GAME allocation',a)
r=old.index('static int BodyAllocationRetire(const GscEntityRef*ref){')
t=old.index('static int BodyMapClose(void){',r)
marker='/* Private compiled-map storage only.'
edit(inc,
 (old[a:z],''),
 (old[r:t],'''static int BodyAllocationRetire(const GscEntityRef*ref){
 unsigned k;
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 k=cod1MapTrees.bodyByEntity[ref->slot];
 return !k||(k<=C1MAP_BODY_COUNT&&BodyMemberAt(k-1,ref)&&BodyModelRetire(k-1));
}
'''),
 ('static int BodyAllocationRetire(const GscEntityRef*);','''static int BodyAllocationRetire(const GscEntityRef*);
static int BodyAllocationDetach(const GscEntityRef*);'''),
 ('    ActorRetireEntity( &previous );','''    if(!BodyAllocationDetach(&previous)){G_Error("body membership refused before birth");return;}
    ActorRetireEntity( &previous );'''),
 (marker,'#include <float.h>\n'+distance+read(source/'choice.inc')+'\n'+marker),
 (' unsigned slot;\n int now;\n} C1MapBodyMove;', ''' unsigned slot,capacity;
 GscEntityRef player;
 int now;
} C1MapBodyMove;'''),
 (' const c1XAnimTree_t*t,*empty;', ' const c1XAnimTree_t*t,*empty;\n C1MapBodyChoice choice;'),
 (' return !cod1MapTrees.closing&&!cod1MapTrees.body[q->slot].used', ''' return !BodyAllocationHeld(&q->lease.entity)&&BodyMapSelect(q->capacity,&q->player,&choice)&&
    choice.index==q->slot&&!choice.retained&&!cod1MapTrees.body[q->slot].used'''),
 (' cod1MapTrees.body[q.slot]=*r;', ''' cod1MapTrees.body[q.slot]=*r;
 cod1MapTrees.bodyByEntity[q.lease.entity.slot]=(unsigned char)(q.slot+1);'''),
 (' return r->used&&r->nodes&&r->names&&r->notify&&q->identity', ' return BodyMemberAt(q->slot,ref)&&r->nodes&&r->names&&r->notify&&q->identity'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))

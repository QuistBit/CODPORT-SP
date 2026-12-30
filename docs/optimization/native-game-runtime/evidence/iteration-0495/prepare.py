from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0495')
prev=w.parent/'iteration-0494'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0494/BUILD_INPUTS.json').read_bytes())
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
marker=' C1GARecord body[C1MAP_BODY_COUNT];'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,marker+'''
 /* A displaced dense record is paired with the sparse header at the
  * vacating Actor index. Only reset can drain this private proposal. */
 C1GARecord deferred[COD1_ACTOR_CAPACITY];'''),
 (' for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(ActorXAnimStoragePrivate(i,p,n))return 1;', ''' for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const C1GARecord*r=cod1MapTrees.deferred+i;
  if(ActorXAnimStoragePrivate(i,p,n)||(r->nodes&&ActorOverlap(p,n,r->nodes,sizeof(ActorCloneBlock45))))return 1;
 }'''),
 (' if(cod1MapTrees.moving)cod1MapTrees.cancelled=1;', ''' if(cod1MapTrees.moving)cod1MapTrees.cancelled=1;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(cod1MapTrees.deferred[i].used)ActorGenericFreeOwned(cod1MapTrees.deferred+i);
 memset(cod1MapTrees.deferred,0,sizeof(cod1MapTrees.deferred));'''),
 (' if(o->lease.serial||o->identity||o->tree.live||o->tree.rows||!ActorMapSlotMatches(&o->tree)||',' if(cod1MapTrees.deferred[l->actorIndex].used||o->lease.serial||o->identity||o->tree.live||o->tree.rows||!ActorMapSlotMatches(&o->tree)||'),
 (''' if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
 free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;''',''' if(!cod1MapTrees.deferred[i].used){
  if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
  free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;
 }'''))
edit(h+'g_cod1_actor_placed_init.inc',
 ('static C1MapSetReview*cod1MapReview;', 'static C1MapSetReview *cod1MapReview,*cod1DisplacedReview;'),
 ('''static int ActorMapReviewPrivate(const void*p,size_t n){
 const C1MapSetReview*a=cod1MapReview;
 return ActorOverlap(p,n,&cod1MapReview,sizeof(cod1MapReview))||''','''static int ActorMapOneReviewPrivate(const C1MapSetReview*a,const void*p,size_t n){
 return'''),
 ('static int ActorMapReviewOwner(','''static int ActorMapReviewPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1MapReview,sizeof(cod1MapReview))||
  ActorOverlap(p,n,&cod1DisplacedReview,sizeof(cod1DisplacedReview))||
  ActorMapOneReviewPrivate(cod1MapReview,p,n)||ActorMapOneReviewPrivate(cod1DisplacedReview,p,n);
}
static int ActorMapReviewOwner('''))
path=h+'g_cod1_entity_host.c'
old=read(base/path)
a=old.index(' return !BodyAllocationHeld(&q->lease.entity)')
z=old.index('static int ActorMapBodyTransfer(',a)
edit(path,
 (' unsigned slot,capacity;\n GscEntityRef player;', ''' unsigned slot,capacity;
 GscEntityRef player,displaced;
 uint64_t oldIdentity,oldRecord,oldTree;'''),
 (' c1XAnimTree_t empty;\n} C1MapBodySnapshot;', ''' c1XAnimTree_t empty;
 C1GARecord prior;
} C1MapBodySnapshot;'''),
 (old[a:z],read(source/'exchange.inc')+'\n'),
 (' C1MapSetReview check={0};\n C1MapBodySnapshot*s;', ' C1MapSetReview check={0},prior={0};\n C1MapBodySnapshot*s;'),
 (' check.snapshot=s;check.snapshotBytes=sizeof(*s);check.items=check.local;check.capacity=4;', ''' check.snapshot=s;check.snapshotBytes=sizeof(*s);check.items=check.local;check.capacity=4;
 if(q.oldIdentity){
  memcpy(&s->prior,cod1MapTrees.body+q.slot,sizeof(s->prior));
  prior.items=prior.local;prior.capacity=4;
  if(!C1XAnimStart(&prior.tx,dst)||!ActorMapReviewRows(&prior,&s->prior,0))goto done;
 }'''),
 (' cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;cod1MapReview=&check;', ''' cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;cod1MapReview=&check;
 cod1DisplacedReview=q.oldIdentity?&prior:NULL;'''),
 (' cod1MapReview=NULL;cod1MapTrees.moving=cod1MapTrees.cancelled=0;', ' cod1DisplacedReview=NULL;cod1MapReview=NULL;cod1MapTrees.moving=cod1MapTrees.cancelled=0;'),
 ('    !ActorMapReviewRows(&check,r,1))goto done;', '''    !ActorMapReviewRows(&check,r,1))goto done;
 if(q.oldIdentity&&(!ActorGenericReadOwnerCurrent(cod1MapTrees.body+q.slot,&s->prior,q.oldIdentity)||
    !ActorMapReviewRows(&prior,&s->prior,1)))goto done;'''),
 (' cod1MapTrees.body[q.slot]=*r;', ''' if(q.oldIdentity){
  for(j=1;j<=o->tree.high;j++)o->tree.rows[j].generation=++o->tree.serial;
  cod1MapTrees.deferred[i]=s->prior;
  cod1MapTrees.closed[q.slot]=cod1MapTrees.detached[q.slot]=0;
 }else ++cod1MapTrees.retained;
 cod1MapTrees.body[q.slot]=*r;'''),
 (' ++cod1MapTrees.retained;\n r->nodes=NULL;', ' r->nodes=NULL;'),
 (' C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);',''' if(prior.items){
  C1XAnimDiscard(&prior.tx);if(prior.items!=prior.local)free(prior.items);
 }
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))

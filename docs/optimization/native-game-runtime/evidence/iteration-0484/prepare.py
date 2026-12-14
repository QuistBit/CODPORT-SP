from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0484')
prev=w.parent/'iteration-0483'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0483/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_fixture.h',
 (' unsigned declared,nodes;int rows_available;', ''' unsigned declared,nodes;int rows_available;
 /* Nonzero only on the synchronous command path. Index zero is the
  * implicit root and cannot identify an authored operand. */
 struct {uint16_t index,parentOrdinal;} command[6];'''))
edit(v+'gsc_fixture.c',
 ('} DynamicTreeDefinition;', '''} DynamicTreeDefinition;
/* One immutable, Runtime-owned map for the Actor catalog. The first
 * stride holds declaration -> index. At most twice as many rows can
 * exist including the root and one implicit leaf per empty branch.
 * Remaining cells store (ordinal, parent index) pairs in ENGINE order. */
typedef struct {
    uint64_t definition;
    unsigned stride;
    uint16_t *cells;
} DynamicActorIndex;'''),
 (' AnimationNamespaceCatalog catalogs[GSC_MAP_ANIMATION_CATALOGS];',' DynamicActorIndex actorIndex;\n AnimationNamespaceCatalog catalogs[GSC_MAP_ANIMATION_CATALOGS];'),
 ('  (r->r54_dirty_scope&&Cod1ModelStringOverlap(p,bytes,r->r54_dirty_scope,r->r54_dirty_scope_bytes))||','''  (r->animation_namespace.actorIndex.cells&&Cod1ModelStringOverlap(p,bytes,r->animation_namespace.actorIndex.cells,
    5u*r->animation_namespace.actorIndex.stride*sizeof(uint16_t)))||
  (r->r54_dirty_scope&&Cod1ModelStringOverlap(p,bytes,r->r54_dirty_scope,r->r54_dirty_scope_bytes))||'''),
 ('    stack_code_free(&runtime->stack_program);','    dynamic_actor_release(&runtime->animation_namespace.actorIndex);\n    stack_code_free(&runtime->stack_program);'))
head='static int dynamic_tree_index(const GscAnimationCatalog *catalog,const DynamicTreeWork *work,'
edit(v+'gsc_vm_animation_namespace.inc',
 (head,'''static void dynamic_actor_release(DynamicActorIndex*a){
    uint16_t*p=a->cells;
    memset(a,0,sizeof(*a));
    if(p)GSC_RUNTIME_FREE(p);
}
static int dynamic_actor_begin(DynamicActorIndex*a,unsigned declared){
    if(!a||a->cells||!declared||declared>GSC_ANIMATION_CATALOG_CAPACITY)return 0;
    a->stride=declared+1;
    a->cells=GSC_RUNTIME_CALLOC(5u*a->stride,sizeof(*a->cells));
    return a->cells!=NULL;
}
static int dynamic_actor_link(DynamicActorIndex*a,unsigned index,unsigned ordinal,unsigned parent){
    uint16_t*pair;
    if(!a)return 1;
    if(!a->cells||!index||index>=2*a->stride||parent>=index||!ordinal)return 0;
    pair=a->cells+a->stride+2*index;
    if(pair[0])return 0;
    if(ordinal!=TREE_VOID&&ordinal!=TREE_VOID_LOOP){
        if(ordinal>=a->stride||a->cells[ordinal])return 0;
        a->cells[ordinal]=(uint16_t)index;
    }
    pair[0]=(uint16_t)ordinal;pair[1]=(uint16_t)parent;
    return 1;
}
static unsigned dynamic_actor_lookup(const DynamicActorIndex*a,const DynamicTreeDefinition*d,
    unsigned ordinal,unsigned parentOrdinal){
    unsigned index,parent;
    const uint16_t*rows;
    if(!a||!d||!d->identity||d->identity!=a->definition||!a->cells||
       !ordinal||ordinal>=a->stride||parentOrdinal>=ordinal||d->count>2*a->stride)return 0;
    index=a->cells[ordinal];rows=a->cells+a->stride;
    if(!index||index>=d->count||rows[2*index]!=ordinal)return 0;
    parent=rows[2*index+1];
    if(parent>=index||rows[2*parent]!=parentOrdinal||a->cells[parentOrdinal]!=parent)return 0;
    return index;
}
'''+head),
 ('DynamicTreeDefinition *out,unsigned parent,unsigned index,unsigned depth){','DynamicTreeDefinition *out,DynamicActorIndex*a,unsigned parent,unsigned index,unsigned depth){'),
 ('        if(!work[child].keep)continue;\n        if(pos<DYNAMIC_TREE_MAX){','        if(!work[child].keep)continue;\n        if(!dynamic_actor_link(a,pos,child,index))return 0;\n        if(pos<DYNAMIC_TREE_MAX){'),
 ('''        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=parent&&(catalog->entries[parent-1].flags&GSC_ANIMATION_NODE_LOOPSYNC)
                ? TREE_VOID_LOOP : TREE_VOID;''','''        unsigned implicit=parent&&(catalog->entries[parent-1].flags&GSC_ANIMATION_NODE_LOOPSYNC)
                ? TREE_VOID_LOOP : TREE_VOID;
        if(!dynamic_actor_link(a,pos,implicit,index))return 0;
        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=(uint16_t)implicit;'''),
 ('dynamic_tree_index(catalog,work,out,child,start,depth+1)','dynamic_tree_index(catalog,work,out,a,child,start,depth+1)'),
 ('DynamicTreeWork *work,DynamicTreeDefinition *out){','DynamicTreeWork *work,DynamicTreeDefinition *out,DynamicActorIndex*a){'),
 ('dynamic_tree_index(catalog,work,out,0,0,0)','dynamic_tree_index(catalog,work,out,a,0,0,0)'),
 ('''        if(!dynamic_tree_compile(catalogs[i],space,i,0,work,d)||serial==UINT64_MAX)break;
        d->identity=++serial;''','''        DynamicActorIndex*a=!i&&space->program->map_actor_animations_selected?&space->actorIndex:NULL;
        if(a&&!dynamic_actor_begin(a,catalogs[i]->count))break;
        if(!dynamic_tree_compile(catalogs[i],space,i,0,work,d,a)||serial==UINT64_MAX)break;
        d->identity=++serial;
        if(a)a->definition=d->identity;'''),
 ('refused:GSC_RUNTIME_FREE(staged);return 0;','refused:if(staged)dynamic_actor_release(&staged->actorIndex);\n    GSC_RUNTIME_FREE(staged);return 0;'))
edit(v+'gsc_vm_r232_actor_animations.inc',
 (' v.nodes=c->definition.count;v.rows_available=v.nodes<=DYNAMIC_TREE_MAX;', ''' v.nodes=c->definition.count;v.rows_available=v.nodes<=DYNAMIC_TREE_MAX;
 if(q){
  unsigned i;
  const DynamicActorIndex*a=&r->animation_namespace.actorIndex;
  if(a->stride!=def->count+1||a->definition!=v.definition||!a->cells)return none;
  for(i=0;i<6;i++){
   const GscAnimationLengthRequest*arg=q->animation+i;
   const GscAnimationCatalogEntry*e;
   unsigned index;
   if(!arg->ordinal)continue;
   if(arg->ordinal>def->count||arg->runtime_identity!=v.instance||strcmp(arg->tree,c->tree))return none;
   e=def->entries+arg->ordinal-1;
   if(e->ordinal!=arg->ordinal||e->flags!=arg->flags||strcmp(e->name,arg->name))return none;
   index=dynamic_actor_lookup(a,&c->definition,e->ordinal,e->parent);
   if(!index)return none;
   v.command[i].index=(uint16_t)index;
   v.command[i].parentOrdinal=(uint16_t)e->parent;
  }
 }'''))
edit(h+'g_cod1_actor_generic_host.inc',
 ('static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*);','static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*,const GscActorAnimationRequest*);'),
 ('ActorMapReceiverValidate(input,runtime,now,current,ctx);','ActorMapReceiverValidate(input,runtime,now,current,ctx,NULL);'))
edit(h+'g_cod1_actor_immediate_host.inc',
 ('ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx)','ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx,input)'))
edit(h+'g_cod1_actor_placed_init.inc',
 (' int(*current)(void*),void*ctx){\n const cod1ActorBankOwner_t bank=cod1GenericMapOwner;', ' int(*current)(void*),void*ctx,const GscActorAnimationRequest*q){\n const cod1ActorBankOwner_t bank=cod1GenericMapOwner;'),
 (' if(!a.source||a.declared!=C1GA_COUNT-1||a.instance!=runtime||!a.space||!a.definition)return 0;', ''' if(!a.source||a.declared!=C1GA_COUNT-1||a.instance!=runtime||!a.space||!a.definition)return 0;
 /* The map tree is still keyed by declarations. Never use a compact
  * position as an ordinal or grant Entity playback above its limit. */
 for(unsigned i=0;i<6;i++){
  unsigned ordinal=q?q->animation[i].ordinal:0;
  if(!ordinal){if(a.command[i].index||a.command[i].parentOrdinal)return 0;continue;}
  if(ordinal>=tree->count||!a.command[i].index||a.command[i].index>=a.nodes||
     a.command[i].parentOrdinal!=tree->defs[ordinal].parent)return 0;
 }'''),
 ('a.definition==b.definition&&a.declared==b.declared&&a.nodes==b.nodes;', 'a.definition==b.definition&&a.declared==b.declared&&a.nodes==b.nodes&&\n  !memcmp(a.command,b.command,sizeof(a.command));'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))

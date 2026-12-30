from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0543')
prev=w.parent/'iteration-0542'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0542/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0544' and b['source']['after']['sha256']=='179c67d8ee7192970b8ff845d81304ca3dce77ce4173d292062bec6eb17266cc'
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
edit('src/game/g_cod1_path_entity_registry.inc',
 (" memset(r,0,sizeof(*r));r->entity=*ref;r->flags=(flags&1)?0x3000u:0;r->present=1;return 1;",
  ''' memset(r,0,sizeof(*r));r->entity=*ref;r->flags=(flags&1)?0x3000u:0;
 r->spawnflags=flags;r->model=ent->s.modelindex;
 if(ent->model&&strlen(ent->model)<sizeof(r->modelName))strcpy(r->modelName,ent->model);
 r->present=1;return 1;'''),
 ("#include \"g_cod1_path_world.inc\"",
  '#include "g_cod1_path_world.inc"\n'+inc('dynamic.inc').rstrip()),
 ('''static int Cod1DoorTemporarilyMasked(const GscEntityRef*ref){
 const C1PathWorldRow*r;''',
  '''static int Cod1DoorTemporarilyMasked(const GscEntityRef*ref){
 const C1PathWorldRow*r;
 if(cod1PathWorldPhase==C1_NODE_PLACING)return Cod1PlacementMasked(ref);'''),
 (" if(!G_Cod1EntityMapEpoch()||!g_cod1MapEntities||cod1PathWorldPhase||",
  ''' if(!G_Cod1EntityMapEpoch()||!g_cod1MapEntities||
    (noDynamic==C1_NODE_MASKED?cod1PathWorldPhase!=C1_NODE_PLACING:cod1PathWorldPhase!=0)||
    (noDynamic>=C1_NODE_MASKED&&(level.spawning||level.restarted||mask!=0x00820011u))||'''),
 ('''  if(noDynamic&&(flags&0x1000u))return 0;
  if(G_Cod1ActorPathRead(&ref,&a)){if(!!a.linked!=!!e->r.linked)return 0;continue;}''',
  '''  if(noDynamic==1&&(flags&0x1000u))return 0;
  if(G_Cod1ActorPathRead(&ref,&a)){
   if((noDynamic>=C1_NODE_MASKED&&(flags&0x1000u))||!!a.linked!=!!e->r.linked)return 0;
   continue;
  }
  if(noDynamic>=C1_NODE_MASKED&&(flags&0x1000u)){
   if(!Cod1PlacementDynamic(&ref,r,e,flags,noDynamic==C1_NODE_MASKED))return 0;
   continue;
  }'''),
 ('''int G_Cod1PathNodePlaceTrace(const cod1SpatialTraceQuery_t*input,trace_t*out){
 if(!input||input->passEntity[0]!=ENTITYNUM_NONE||input->passEntity[1]!=ENTITYNUM_NONE||
    input->mins[0]!=-15.0f||input->mins[1]!=-15.0f||input->mins[2]!=0.0f||
    input->maxs[0]!=15.0f||input->maxs[1]!=15.0f||
    (input->maxs[2]!=30.0f&&input->maxs[2]!=72.0f))return 0;''',
  '''static int Cod1NodeHull(const cod1SpatialTraceQuery_t*input){
 if(!input||input->passEntity[0]!=ENTITYNUM_NONE||input->passEntity[1]!=ENTITYNUM_NONE||
    input->mins[0]!=-15.0f||input->mins[1]!=-15.0f||input->mins[2]!=0.0f||
    input->maxs[0]!=15.0f||input->maxs[1]!=15.0f||
    (input->maxs[2]!=30.0f&&input->maxs[2]!=72.0f))return 0;
 return 1;
}
int G_Cod1PathNodePlaceTrace(const cod1SpatialTraceQuery_t*input,trace_t*out){
 if(!Cod1NodeHull(input))return 0;'''),
 ('''/* An entire synchronous graph preparation must see ONE world, not a series
 * of separately valid queries. This receipt owns no contents mutation and
 * grants no dynamic-path/native graph authority. Any observed change retires
 * it permanently; restoring old bytes cannot revive it. */''',
  '''/* A single snapshot owns the full synchronous preparation. Only the V7
 * loop may project its dynamic rows. A stale receipt cannot be revived. */'''),
 ("static void Cod1PathNodeWorldReset(void){",
  inc('placement.inc')+"""static void Cod1PathNodeWorldReset(void){
 (void)Cod1PlacementRestore();cod1NodeStaging=0;"""),
 ("    cod1NodeWorldTime!=level.time||!Cod1OptReady(0x00820011u,1))goto stale;",
  '''    cod1NodeWorldTime!=level.time||!Cod1OptReady(0x00820011u,
     cod1PlacementReceipt?C1_NODE_MASKED:cod1NodeStaging?C1_NODE_NORMAL:1)||
    receipt!=cod1NodeWorldReceipt)goto stale;'''),
 ('''     memcmp(&r->shared,&e->r,sizeof(e->r))||memcmp(&r->state,&e->s,sizeof(e->s))||
     r->isActor!=G_Cod1ActorPathRead(&r->ref,&actor))goto stale;''',
  '''     !Cod1PlacementShared(r,&e->r)||memcmp(&r->state,&e->s,sizeof(e->s))||
     r->isActor!=G_Cod1ActorPathRead(&r->ref,&actor))goto stale;'''),
 ('''int G_Cod1PathNodeWorldBegin(uint64_t*out){
 int i;
 if(!out||cod1NodeWorldReceipt||cod1SpawnTraceBusy||cod1NodeWorldSerial==UINT64_MAX||
    !Cod1OptReady(0x00820011u,1))return 0;''',
  '''static int Cod1NodeWorldCapture(uint64_t*out,int stage){
 int i;
 if(!out||Cod1NodeOutputPrivate(out,sizeof(*out))||cod1NodeWorldReceipt||cod1PlacementReceipt||
    cod1SpawnTraceBusy||cod1NodeWorldSerial==UINT64_MAX||
    !Cod1OptReady(0x00820011u,stage?C1_NODE_NORMAL:1)||cod1NodeWorldReceipt||cod1PlacementReceipt)return 0;
 cod1NodeStaging=stage;'''),
 ("/* Separate typed path-flag proof, intentionally not G_Cod1PathEntityRead:",
  inc('scope.inc')+"""/* Separate typed path-flag proof, intentionally not G_Cod1PathEntityRead:"""),
 (''' if(!out||Cod1PathEntityOverlap(out,sizeof(*out))||
    Cod1PathWorldOverlap(out,sizeof(*out),g_entities,sizeof(g_entities))||
    Cod1PathWorldOverlap(out,sizeof(*out),cod1NodeWorldRows,sizeof(cod1NodeWorldRows))||
    Cod1PathWorldOverlap(out,sizeof(*out),&cod1NodeWorldReceipt,sizeof(cod1NodeWorldReceipt))||
    Cod1PathWorldOverlap(out,sizeof(*out),&cod1NodeWorldSerial,sizeof(cod1NodeWorldSerial))||
    Cod1PathWorldOverlap(out,sizeof(*out),&cod1NodeWorldEpoch,sizeof(cod1NodeWorldEpoch))||
    Cod1PathWorldOverlap(out,sizeof(*out),&cod1NodeWorldCount,sizeof(cod1NodeWorldCount))||
    Cod1PathWorldOverlap(out,sizeof(*out),&cod1NodeWorldTime,sizeof(cod1NodeWorldTime)))return 0;''',
  " if(!out||cod1PlacementReceipt||Cod1NodeOutputPrivate(out,sizeof(*out)))return 0;"))
edit('src/game/g_cod1_path_sight.inc',
 ("    if(!input||!start||!end||!out||",
  "    if(cod1PathWorldPhase==C1_NODE_PLACING||!input||!start||!end||!out||"))
edit('src/game/g_cod1_dynamic_path_graph.h',
 ('''static C1DPGraphCandidate*C1DP_GraphBuild(const unsigned char*prepared,size_t bytes,unsigned count,
 const C1DPV7Row*rows,const C1DPV7Link*data,unsigned linkCount,
 C1DPPlaceQuery trace,void*context,C1DPGraphFailure*failure){''',
  '''typedef int (*C1DPPlaceFence)(void*,int);
static C1DPGraphCandidate*C1DP_GraphBuildScoped(const unsigned char*prepared,size_t bytes,unsigned count,
 const C1DPV7Row*rows,const C1DPV7Link*data,unsigned linkCount,
 C1DPPlaceQuery trace,void*context,C1DPGraphFailure*failure,C1DPPlaceFence fence){'''),
 (" memcpy(g->records,prepared,need);failure->stage=3;",
  ''' memcpy(g->records,prepared,need);failure->stage=3;
 if(fence&&!fence(context,1))goto fail;'''),
 ("  if(!C1DP_PlaceCandidate(&p,trace,context,&why))goto fail;",
  "  if(!C1DP_PlaceCandidate(&p,trace,context,&why)){if(fence)(void)fence(context,0);goto fail;}"),
 (" failure->stage=4;failure->index=0;",
  ''' if(fence&&!fence(context,0))goto fail;
 failure->stage=4;failure->index=0;'''),
 ("/* Required-query variant for a complete private graph DATA candidate. Failure",
  '''static C1DPGraphCandidate*C1DP_GraphBuild(const unsigned char*prepared,size_t bytes,unsigned count,
 const C1DPV7Row*rows,const C1DPV7Link*data,unsigned linkCount,
 C1DPPlaceQuery trace,void*context,C1DPGraphFailure*failure){
 return C1DP_GraphBuildScoped(prepared,bytes,count,rows,data,linkCount,trace,context,failure,NULL);
}
/* Required-query variant for a complete private graph DATA candidate. Failure'''),
 ('''static C1DPGraphCandidate*C1DP_GraphLoadV7(const unsigned char*prepared,size_t bytes,unsigned count,
 const unsigned char*lump,size_t lumpBytes,C1DPPlaceQuery trace,void*ctx,C1DPGraphFailure*failure){''',
  '''static C1DPGraphCandidate*C1DP_GraphLoadV7Scoped(const unsigned char*prepared,size_t bytes,unsigned count,
 const unsigned char*lump,size_t lumpBytes,C1DPPlaceQuery trace,void*ctx,C1DPGraphFailure*failure,C1DPPlaceFence fence){'''),
 (" g=C1DP_GraphBuild(prepared,bytes,count,rows,links,layout.links,trace,ctx,failure);",
  " g=C1DP_GraphBuildScoped(prepared,bytes,count,rows,links,layout.links,trace,ctx,failure,fence);"),
 ('''done:free(decodedRows);free(decodedLinks);free(rows);free(links);C1NV_Free(v);return g;
}''',
  '''done:free(decodedRows);free(decodedLinks);free(rows);free(links);C1NV_Free(v);return g;
}
static C1DPGraphCandidate*C1DP_GraphLoadV7(const unsigned char*prepared,size_t bytes,unsigned count,
 const unsigned char*lump,size_t lumpBytes,C1DPPlaceQuery trace,void*ctx,C1DPGraphFailure*failure){
 return C1DP_GraphLoadV7Scoped(prepared,bytes,count,lump,lumpBytes,trace,ctx,failure,NULL);
}'''))
edit('src/game/g_cod1_node_graph_stage.inc',
 ("static int Cod1NodePlaceTrace(const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){",
  "static int Cod1NodePlaceTraceWithWorld(uint64_t world,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){"),
 (" if(!G_Cod1PathNodePlaceTrace(&q,&tr))return 0;",
  " if(world?!Cod1PlacementTrace(world,&q,&tr):!G_Cod1PathNodePlaceTrace(&q,&tr))return 0;"),
 ("static int Cod1GraphPlaceImpl(void*ctx,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){",
  '''static int Cod1NodePlaceTrace(const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
 return Cod1NodePlaceTraceWithWorld(0,start,mins,maxs,end,pass,mask,out);
}
static int Cod1GraphPlacementFence(void*ctx,int enter){
 C1GraphAcquire*a=(C1GraphAcquire*)ctx;
 if(enter&&!Cod1GraphAcquireCurrent(a))return 0;
 return Cod1PlacementFence(a->world,enter);
}
static int Cod1GraphPlaceImpl(void*ctx,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){'''),
 (" if(!Cod1GraphAcquireCurrent(a)||!Cod1NodePlaceTrace(start,mins,maxs,end,pass,mask,&value)||!Cod1GraphAcquireCurrent(a))return 0;",
  " if(!Cod1GraphAcquireCurrent(a)||!Cod1NodePlaceTraceWithWorld(a->world,start,mins,maxs,end,pass,mask,&value)||!Cod1GraphAcquireCurrent(a))return 0;"),
 (" if(!G_Cod1PathNodeWorldBegin(&a.world)||!Cod1GraphAcquireCurrent(&a))goto done;",
  " if(!Cod1NodeWorldCapture(&a.world,1)||!Cod1GraphAcquireCurrent(&a))goto done;"),
 (" g=C1DP_GraphLoadV7(a.prepared->records,(size_t)a.prepared->count*116,a.prepared->count,copy,bytes,Cod1GraphPlace,&a,&failure);",
  " g=C1DP_GraphLoadV7Scoped(a.prepared->records,(size_t)a.prepared->count*116,a.prepared->count,copy,bytes,Cod1GraphPlace,&a,&failure,Cod1GraphPlacementFence);"))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))

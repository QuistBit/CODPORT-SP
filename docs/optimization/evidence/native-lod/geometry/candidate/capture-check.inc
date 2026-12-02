static unsigned successful,failed,preserved,checkedSurfaces,workerCaptures;
static size_t compactBytes,rawBytes;

static int Inside(const cnsArena_t *owner,const void *p,size_t n){
 uintptr_t a=(uintptr_t)owner->data,b=(uintptr_t)p;
 return b>=a&&b-a<=owner->used&&n<=owner->used-(b-a);
}

static void CompareMeshes(const cod1TurretActorSubmission_t *s,const cod1TurretActorSubmission_t *r,
                          const cnsArena_t *a,const cnsArena_t *b){
 unsigned i,j;
 REQUIRE(s->surfaces==r->surfaces&&s->compact&&!s->geometry&&!r->compact&&r->geometry);
 REQUIRE(!memcmp(&s->state,&r->state,sizeof(s->state))&&!memcmp(s->bounds,r->bounds,sizeof(s->bounds)));
 REQUIRE(Inside(a,s,sizeof(*s))&&Inside(a,s->compact,s->surfaces*sizeof(*s->compact)));
 for(i=0;i<s->surfaces;i++){
  const srfCod1ActorGeometry_t *g=s->compact+i;const srfTriangles_t *t=r->geometry+i;
  REQUIRE(g->surfaceType==SF_COD1_ACTOR_GEOMETRY&&t->surfaceType==SF_TRIANGLES&&r->shader[i]==s->shader[i]);
  REQUIRE(g->numVerts==t->numVerts&&g->numIndexes==t->numIndexes);
  REQUIRE(Inside(a,g->verts,g->numVerts*sizeof(*g->verts))&&Inside(a,g->indexes,g->numIndexes*sizeof(*g->indexes)));
  REQUIRE(Inside(b,t->verts,t->numVerts*sizeof(*t->verts))&&Inside(b,t->indexes,t->numIndexes*sizeof(*t->indexes)));
  for(j=0;j<(unsigned)g->numVerts;j++){
   REQUIRE(!memcmp(g->verts[j].xyz,t->verts[j].xyz,12)&&!memcmp(g->verts[j].normal,t->verts[j].normal,12));
   REQUIRE(!memcmp(g->verts[j].uv,t->verts[j].st,8)&&!memcmp(t->verts[j].color,"\xff\xff\xff\xff",4));
   REQUIRE(!memcmp(t->verts[j].lightmap,"\0\0\0\0\0\0\0\0",8));
  }
  for(j=0;j<(unsigned)g->numIndexes;j++)REQUIRE(g->indexes[j]==t->indexes[j]);
 }
}

static void TestPublish(c1aa14Resource_t *raw,c1aa14Seal_t *seal,const cv14Transform *bones,unsigned n){
 static backEndData_t frame[2];
 static const signed char choices[][C1AA14_PARTS]={{0,0,0},{1,2,0},{2,1,-1},{-1,0,-1},{1,-1,0},{2,2,0}};
 static shader_t shader;
 model_t model={0};cod1TurretActorModel_t *actor=calloc(1,sizeof(*actor));
 cod1TurretActorRenderState_t api={0};trRefEntity_t a={0},b={0},unchanged;
 cod1TurretActorSubmission_t *first=NULL,*firstRaw=NULL,*last,*lastRaw;
 unsigned i,p,j,lod;size_t checkpoint,cap;
 REQUIRE(actor);tr.registered=1;tr.numModels=2;tr.models[1]=&model;model.type=MOD_COD1_TURRET_ACTOR;model.cod1TurretActor=actor;
 for(i=0;i<2;i++){
  frame[i].cod1TurretArena.used=13;frame[i].cod1TurretArena.capacity=4*1024*1024;
  frame[i].cod1TurretArena.data=malloc(frame[i].cod1TurretArena.capacity);backEndData[i]=frame+i;REQUIRE(frame[i].cod1TurretArena.data);
 }
 cod1ActorSkinScratch.capacity=2*1024*1024;cod1ActorSkinScratch.used=0;cod1ActorSkinScratch.data=malloc(cod1ActorSkinScratch.capacity);REQUIRE(cod1ActorSkinScratch.data);
 for(p=0;p<C1AA14_PARTS;p++)for(j=0;j<XM14_SURFS;j++){
  actor->shader[p][j]=&shader;
  for(lod=1;lod<C1AA14_LODS;lod++)actor->alternateShader[lod-1][p][j]=&shader;
 }
 api.size=sizeof(api);api.version=COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;api.hModel=1;
 api.ownerNum=221;api.generation=42;api.epochLo=1;api.sampleTick=111;api.boneCount=n;
 for(i=0;i<n;i++){memcpy(api.q[i],bones[i].q,16);memcpy(api.p[i],bones[i].p,12);}
 for(i=0;i<sizeof(choices)/sizeof(*choices);i++){
  tr.smpFrame=1;memset(&actor->sealed,0,sizeof(actor->sealed));actor->resource=raw;C1J_Configure(0,0);
  REQUIRE(R_CaptureCod1TurretActorLods(&api,&b,choices[i]));lastRaw=b.cod1TurretActorSubmission;
  C1J_Configure(1,2);tr.smpFrame=0;actor->sealed=*seal;actor->resource=(c1aa14Resource_t*)seal->resource;
  REQUIRE(R_CaptureCod1TurretActorLods(&api,&a,choices[i]));last=a.cod1TurretActorSubmission;
  if(!i){first=last;firstRaw=lastRaw;}
  memset(cod1ActorSkinScratch.data,0xcd,cod1ActorSkinScratch.used);
  CompareMeshes(last,lastRaw,&frame[0].cod1TurretArena,&frame[1].cod1TurretArena);
  CompareMeshes(first,firstRaw,&frame[0].cod1TurretArena,&frame[1].cod1TurretArena);
  successful++;preserved++;checkedSurfaces+=last->surfaces;
 }
 checkpoint=frame[0].cod1TurretArena.used;cap=frame[0].cod1TurretArena.capacity;
 unchanged=a;
 frame[0].cod1TurretArena.capacity=checkpoint+1;
 REQUIRE(!R_CaptureCod1TurretActorLods(&api,&a,choices[0])&&frame[0].cod1TurretArena.used==checkpoint&&!memcmp(&a,&unchanged,sizeof(a)));
 frame[0].cod1TurretArena.capacity=cap;failed++;
 /* Allow the skin payload but refuse its descriptor. */
 {
  size_t payload=0;
  for(j=0;j<first->surfaces;j++)payload+=C1AA14_Align(first->compact[j].numVerts*sizeof(c1aa14Vertex_t))+C1AA14_Align(first->compact[j].numIndexes*sizeof(unsigned short));
  frame[0].cod1TurretArena.capacity=checkpoint+payload+16;
  REQUIRE(!R_CaptureCod1TurretActorLods(&api,&a,choices[0])&&frame[0].cod1TurretArena.used==checkpoint&&!memcmp(&a,&unchanged,sizeof(a)));
  frame[0].cod1TurretArena.capacity=cap;failed++;
 }
 actor->shader[2][0]=NULL;
 REQUIRE(!R_CaptureCod1TurretActorLods(&api,&a,choices[0])&&frame[0].cod1TurretArena.used==checkpoint&&!memcmp(&a,&unchanged,sizeof(a)));failed++;
 {
  cnsArena_t overlap=cod1ActorSkinScratch;size_t keep=overlap.used;
  REQUIRE(!C1AA14_CaptureSealedGeometry(seal,seal->resource,bones,n,&cod1ActorSkinScratch,&overlap,1,choices[0])&&overlap.used==keep);failed++;
 }
 compactBytes+=frame[0].cod1TurretArena.used-13;rawBytes+=frame[1].cod1TurretArena.used-13;
 /* Release the actual seal before the deferred consumer touches either frame. */
 C1AA14_Unseal(seal);memset(actor,0xdd,sizeof(*actor));free(actor);
 memset(cod1ActorSkinScratch.data,0xcd,cod1ActorSkinScratch.used);free(cod1ActorSkinScratch.data);
 CompareMeshes(first,firstRaw,&frame[0].cod1TurretArena,&frame[1].cod1TurretArena);preserved++;
 for(i=0;i<2;i++)free(frame[i].cod1TurretArena.data);
}

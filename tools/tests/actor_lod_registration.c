/* Offline registration of locally supplied XModels. FS and shader lookup
 * record inputs and release order. The complete resource loader is compiled. */
#include "tr_local.h"
#include <windows.h>
static unsigned pageRequests,protectRequests,pagesLive,refusedPage,refusedProtect;
static unsigned proofRuns,newCaptures,rebinds,bindMisses;
static int noPages;
static void *TestPage(void *p,size_t bytes,DWORD mode,DWORD permissions){
 void *r;
 if(++pageRequests==refusedPage||noPages)return NULL;
 r=VirtualAlloc(p,bytes,mode,permissions);if(r)pagesLive++;
 return r;
}
static BOOL TestProtect(void *p,size_t bytes,DWORD mode,DWORD *old){
 if(++protectRequests==refusedProtect)return 0;
 return VirtualProtect(p,bytes,mode,old);
}
static BOOL TestRelease(void *p,size_t bytes,DWORD mode){
 if(!pagesLive||!VirtualFree(p,bytes,mode))abort();
 pagesLive--;return 1;
}
#define VirtualAlloc TestPage
#define VirtualProtect TestProtect
#define VirtualFree TestRelease
#include "cod1_actor_sealed14.h"
#define C1AA14_WeightProof(a,b) (++proofRuns,C1AA14_WeightProof(a,b))
#include "cod1_actor_parts14.h"
#undef C1AA14_WeightProof
#define C1AA14_Initial(a,b) (++newCaptures,C1AA14_Initial(a,b))
#define C1AA14_Rebind(a,b,c,d) (++rebinds,C1AA14_Rebind(a,b,c,d))
#define C1AA14_CaptureParts(...) (++bindMisses,C1AA14_CaptureParts(__VA_ARGS__))
#include "tr_cod1_turret_actor_resource.inc"
#undef C1AA14_CaptureParts
#undef C1AA14_Rebind
#undef C1AA14_Initial
#undef VirtualAlloc
#undef VirtualProtect
#undef VirtualFree
#include <stdarg.h>

#define CHECK(x) do { if (!(x)) {fprintf(stderr,"registration line %d: %s\n",__LINE__,#x);exit(2);} } while(0)
trGlobals_t tr;
refimport_t ri;
static model_t model;
static shader_t materials[160],missing;
static unsigned materialCount,fsDepth,reads;
static void *buffers[40];
static int missingMesh,missingShader,resetAt,modelSerial,shaderCalls,shaderTrigger;
static void Boundary(int at){
 if(resetAt==at){resetAt=0;R_Cod1TurretActorReset();}
}

model_t *R_AllocModel(void){memset(&model,0,sizeof(model));model.index=++modelSerial;Boundary(4);return &model;}
/* Drive the actual lazy and immediate submission and frame teardown. */
int r_numentities;
backEndData_t *backEndData[2];
static cvar_t lazyCapture;
static qboolean useLods;
qboolean R_Cod1ActorLodEnabled(void){return useLods;}
model_t *R_GetModelByHandle(qhandle_t h){CHECK(model.index==h);return &model;}
static cvar_t *TestGetCvar(const char *name,const char *initial,int flags){
 CHECK(!strcmp(name,"r_cod1ActorLazyCapture")&&!strcmp(initial,"1")&&!flags);
 return &lazyCapture;
}
#define R_ClearActorCapturePins Test_ClearActorCapturePins
#include "tr_cod1_turret_actor_submission.inc"
#undef R_ClearActorCapturePins
void R_ClearActorCapturePins(void){Test_ClearActorCapturePins();modelSerial=0;}
void QDECL Com_sprintf(char *out,int length,const char *format,...){
 va_list args;va_start(args,format);vsnprintf(out,(size_t)length,format,args);va_end(args);
}
shader_t *R_FindShader(const char *name,int lightmap,qboolean mip){
 unsigned i;
 Boundary(2);
 if(++shaderCalls==shaderTrigger)Boundary(5);
 CHECK(lightmap==LIGHTMAP_NONE&&mip&&strlen(name)<sizeof(materials[0].name));
 if(missingShader){missingShader=0;missing.defaultShader=qtrue;return &missing;}
 for(i=0;i<materialCount;i++)if(!strcmp(name,materials[i].name))return materials+i;
 CHECK(materialCount<sizeof(materials)/sizeof(*materials));
 strcpy(materials[materialCount].name,name);return materials+materialCount++;
}
static int TestReadResource(const char *name,void **out){
 FILE *f;long size;*out=NULL;reads++;
 if(missingMesh&&!strcmp(name,"xmodelsurfs/USAirborneA_LOD11"))return -1;
 f=fopen(name,"rb");if(!f)return -1;
 CHECK(!fseek(f,0,SEEK_END));size=ftell(f);rewind(f);CHECK(size>0&&fsDepth<40);
 Boundary(1);*out=malloc((size_t)size);CHECK(*out&&fread(*out,1,(size_t)size,f)==(size_t)size);
 fclose(f);buffers[fsDepth++]=*out;return (int)size;
}
static void FreeFile(void *ptr){CHECK(fsDepth&&buffers[--fsDepth]==ptr);free(ptr);Boundary(3);}

static const c1aa14View_t *TestView(const cod1TurretActorModel_t *m,c1aa14View_t *view){
 if(m->parts){CHECK(!m->resource&&!m->sealed.storage);return &m->parts->view;}
 CHECK(C1AA14_RawView(m->resource,view));return view;
}
static c1aa14Frame_t *TestCapture(const cod1TurretActorModel_t *m,const cv14Transform *world,
                                  unsigned n,cnsArena_t *arena,const signed char *levels){
 return m->parts?C1AA14_CaptureParts(m->parts,world,n,arena,NULL,0,levels,m->enabled):
                 C1AA14_CaptureRegisteredLods(&m->sealed,m->resource,world,n,arena,0,levels);
}
static size_t SourceSize(const cod1TurretActorModel_t *m){
 return m->parts?m->parts->sourceBytes:m->resource->sourceBytes;
}
static unsigned capturePairs,meshPairs,splitPairs;
static void CompareCapture(const cod1TurretActorModel_t *a,const cod1TurretActorModel_t *b,unsigned lod){
 cv14Skeleton bind=R_ActorPart(a,0)->mesh.bind;cv14Transform t;cv14Pose pose={0};
 signed char levels[C1AA14_PARTS]={0};cnsArena_t arena={0};size_t size;unsigned p;
 unsigned char *reference;
 CV14_Identity(&t);t.p[0]=23.5f;t.p[1]=-39.f;t.p[2]=17.125f;
 CV14_ApplyPose(&bind,&pose,&t);
 for(p=0;p<R_ActorCount(a);p++)
  levels[p]=R_Cod1ActorLodAvailable(a,p,(int)lod)?(signed char)lod:0;
 arena.capacity=1024u*1024u;arena.data=calloc(1,arena.capacity);CHECK(arena.data);
 CHECK(TestCapture(a,bind.world,bind.n,&arena,levels));
 size=arena.used;reference=malloc(size);CHECK(reference);
 memcpy(reference,arena.data,size);
 /* Identical output addresses let us compare even the embedded pointers. */
 memset(arena.data,0,size);arena.used=0;
 CHECK(TestCapture(b,bind.world,bind.n,&arena,levels));
 CHECK(arena.used==size&&!memcmp(reference,arena.data,size));
 free(reference);free(arena.data);capturePairs++;
}
/* Compare the complete detached frame and both split arenas at matching
 * addresses, including hidden parts, a selected attachment without its base
 * and a full (client-supplied) skeleton. */
static void CompareFull(const cod1TurretActorModel_t *a,const cod1TurretActorModel_t *b){
 cv14Skeleton bind=R_ActorPart(a,0)->mesh.bind;cv14Transform t,world[C1DT_MAX_BONES];
 cv14Pose pose={0};cnsArena_t scratch={0},draw={0};c1aa14Frame_t *frame;
 signed char levels[C1AA14_PARTS]={0};unsigned i,p,n,pass;
 size_t size=1024u*1024u,sm,dm;
 unsigned char *metadata=malloc(size),*geometry=malloc(size);
 float first[2][3],second[2][3];
 scratch.data=malloc(size);scratch.capacity=size;draw.data=malloc(size);draw.capacity=size;
 CHECK(scratch.data&&draw.data&&metadata&&geometry);
 CV14_Identity(&t);t.p[0]=-13.5f;t.p[1]=7.125f;t.p[2]=31.f;CV14_ApplyPose(&bind,&pose,&t);
 frame=TestCapture(a,bind.world,bind.n,&scratch,NULL);
 CHECK(frame);n=frame->boneCount;memcpy(world,frame->world,n*sizeof(*world));
 CHECK(C1AA575_PoseBounds(&a->lodBounds,a->resource,world,n,1,first));
 CHECK(C1AA575_ViewBounds(&b->lodBounds,&b->parts->view,world,n,1,second));
 CHECK(!memcmp(first,second,sizeof(first)));
 for(pass=0;pass<4;pass++){
  for(p=0;p<R_ActorCount(a);p++){
   int lod=(int)((p+pass)%C1AA14_LODS);
   levels[p]=pass==p?-1:R_Cod1ActorLodAvailable(a,p,lod)?(signed char)lod:0;
  }
  scratch.used=draw.used=0;memset(scratch.data,0,size);memset(draw.data,0,size);
  CHECK(C1AA14_CaptureSealedGeometry(&a->sealed,a->resource,world,n,&scratch,&draw,1,levels));
  sm=scratch.used;dm=draw.used;
  memcpy(metadata,scratch.data,sm);memcpy(geometry,draw.data,dm);
  scratch.used=draw.used=0;memset(scratch.data,0,sm);memset(draw.data,0,dm);
  frame=C1AA14_CaptureParts(b->parts,world,n,&scratch,&draw,1,levels,b->enabled);
  CHECK(frame&&scratch.used==sm&&draw.used==dm);
  CHECK(!memcmp(metadata,scratch.data,sm)&&!memcmp(geometry,draw.data,dm));
  for(i=0;i<frame->surfaceCount;i++){
   const c1aa14Surface_t *sf=frame->surface+i;
   CHECK((unsigned char *)sf->vertex>=draw.data&&(unsigned char *)(sf->vertex+sf->vertices)<=draw.data+dm);
   CHECK((unsigned char *)sf->index>=draw.data&&(unsigned char *)(sf->index+sf->indexes)<=draw.data+dm);
  }
  splitPairs++;
 }
 scratch.used=draw.used=0;
 CHECK(!C1AA14_CaptureParts(b->parts,world,n-1,&scratch,&draw,1,NULL,b->enabled));
 for(i=0;i<n;i++)if(b->parts->topology.bones[i].duplicateBone>=0){
  world[i].p[0]+=2.5f;
  CHECK(!C1AA14_CaptureParts(b->parts,world,n,&scratch,&draw,1,NULL,b->enabled));
  break;
 }
 CHECK(!scratch.used&&!draw.used);
 free(geometry);free(metadata);free(draw.data);free(scratch.data);
}
static void CompareOwners(const cod1TurretActorModel_t *a,const cod1TurretActorModel_t *b){
 c1aa14View_t va,vb;
 const c1aa14View_t *x=TestView(a,&va),*y=TestView(b,&vb);
 c1dtTopology_t top=*y->topology;unsigned p,l,s;
 c1aaBounds575_t pose=b->poseBounds,levels=b->lodBounds;
 CHECK(a!=b&&x->storage!=y->storage&&a->sealed.resource==a->resource&&b->parts);
 CHECK(x->partCount==y->partCount&&SourceSize(a)==SourceSize(b));
 CHECK(!memcmp(&a->definition,&b->definition,sizeof(a->definition)));
 CHECK(!memcmp(a->bounds,b->bounds,sizeof(a->bounds)));
 CHECK(pose.resource==y->storage&&levels.resource==y->storage);
 pose.resource=levels.resource=x->storage;
 CHECK(!memcmp(&pose,&a->poseBounds,sizeof(pose))&&!memcmp(&levels,&a->lodBounds,sizeof(levels)));
 for(p=0;p<x->partCount;p++){
  const c1aa14Part_t *u=x->part[p],*v=y->part[p];
  CHECK(top.models[p].resource==&v->source);
  top.models[p].resource=&u->source;
  CHECK(!memcmp(&u->source,&v->source,sizeof(u->source))&&!memcmp(&u->model,&v->model,sizeof(u->model)));
  CHECK(!memcmp(&u->mesh.bind,&v->mesh.bind,sizeof(u->mesh.bind))&&!v->tag[0]&&!strcmp(u->tag,b->definition.tag[p]));
  for(l=0;l<C1AA14_LODS;l++){
   c1aa14MeshView_t f,g;
   CHECK(R_Cod1ActorLodAvailable(a,p,l)==R_Cod1ActorLodAvailable(b,p,l));
   if(!R_Cod1ActorLodAvailable(a,p,l))continue;
   CHECK(C1AA14_MeshView(u,l,&f)&&C1AA14_MeshView(v,l,&g)&&f.count==g.count);
   if(l)CHECK(u->alternate[l-1].bytes==v->alternate[l-1].bytes);
   for(s=0;s<f.count;s++){
    const cnSourceSurface_t *m=f.surfaces+s,*n=g.surfaces+s;
    CHECK(m->numVerts==n->numVerts&&m->numIndexes==n->numIndexes);
    CHECK(m->verts!=n->verts&&m->indexes!=n->indexes);
    CHECK(!memcmp(m->verts,n->verts,m->numVerts*sizeof(*m->verts)));
    CHECK(!memcmp(m->indexes,n->indexes,m->numIndexes*sizeof(*m->indexes)));
    CHECK(R_Cod1ActorLodShader(a,p,l,s)==R_Cod1ActorLodShader(b,p,l,s));
    meshPairs++;
   }
  }
 }
 CHECK(!memcmp(x->topology,&top,sizeof(top)));
 for(l=0;l<C1AA14_LODS;l++)CompareCapture(a,b,l);
 CompareFull(a,b);
}
static cod1TurretActorResourceState_t Outfit(int helmet){
 cod1TurretActorResourceState_t d={0};
 d.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;d.size=sizeof(d);d.partCount=2+helmet;
 strcpy(d.model[0],"character_airborne");strcpy(d.model[1],"basehead_a_02");
 if(helmet)strcpy(d.model[2],"gear_US_helmet_net");
 return d;
}
static void CheckChanges(void){
 int mode;unsigned prior;cod1TurretActorModel_t *ref,*warm,*donor;
 for(mode=0;mode<7;mode++){
  cod1TurretActorResourceState_t from=Outfit(mode!=1),to=Outfit(mode==1||mode==2||mode==5||mode==6),bad;
  if(mode==2)strcpy(to.model[0],"character_airborne_101");
  if(mode==5)strcpy(to.model[0],"character_airborne_101slvup");
  if(mode==6)strcpy(to.tag[2],"tag_helmet");
  missingMesh=missingShader=0;
  refusedPage=pageRequests+1; /* independent legacy seal, identical inputs */
  CHECK(RE_RegisterCod1TurretActor(&to)==1&&!fsDepth&&!model.cod1TurretActor->parts&&model.cod1TurretActor->sealed.storage);
  ref=model.cod1TurretActor;ref->pendingFrames++;
  R_Cod1TurretActorReset();CHECK(!R_RegisteredActorPart(to.model[0],0));
  missingMesh=mode==3;missingShader=mode==4;
  CHECK(RE_RegisterCod1TurretActor(&from)==1&&!fsDepth);
  donor=model.cod1TurretActor;missingMesh=missingShader=0;
  CHECK(R_RegisteredActorPart(from.model[0],0)==R_ActorPart(donor,0));
  CHECK(!R_RegisteredActorPart("Character_airborne",0));
  bad=from;strcpy(bad.tag[1],"tag_absent_from_skeleton");
  prior=reads;CHECK(!RE_RegisterCod1TurretActor(&bad)&&reads==prior&&!fsDepth);
  CHECK(RE_RegisterCod1TurretActor(&to)==2&&!fsDepth);
  if(mode==0||mode==6)CHECK(reads==prior);
  if(mode==1)CHECK(reads==prior+3);
  if(mode==2||mode==5)CHECK(reads==prior+5);
  if(mode==3||mode==4)CHECK(reads==prior+1);
  warm=model.cod1TurretActor;CHECK(warm->next==donor);
  CHECK(warm->parts&&warm->parts->view.storage==warm->parts);
  prior=reads;CHECK(RE_RegisterCod1TurretActor(&to)==2&&reads==prior);
  /* The source registration is gone before a single comparison is made. */
  warm->pendingFrames++;R_Cod1TurretActorReset();CHECK(warm->retired&&ref->retired);
  CompareOwners(ref,warm);R_ReleaseActorCapture(warm);R_ReleaseActorCapture(ref);
 }
 for(mode=1;mode<=5;mode++){
  cod1TurretActorResourceState_t from=Outfit(0),to=Outfit(1);
  CHECK(RE_RegisterCod1TurretActor(&from)==1);
  shaderTrigger=shaderCalls+1;
  if(mode==5){
   int p,l;
   for(p=0;p<from.partCount;p++)for(l=1;l<C1AA14_LODS;l++)
    shaderTrigger+=R_ActorPart(model.cod1TurretActor,p)->model.ns[l];
  }
  resetAt=mode;CHECK(!RE_RegisterCod1TurretActor(&to));
  CHECK(!fsDepth&&!resetAt&&!cod1TurretActorResources);
  prior=reads;CHECK(RE_RegisterCod1TurretActor(&to)==1&&!fsDepth&&reads==prior+13);
  R_Cod1TurretActorReset();
 }
 CHECK(meshPairs==378&&capturePairs==21&&splitPairs==28);
 printf("PASS registered actor parts: %u surfaces, %u full captures, 5 reset boundaries.\n",meshPairs,capturePairs);
 printf("PASS %u split-arena full-skeleton comparisons, including hidden parts.\n",splitPairs);
}

static void NoOwners(void){
 unsigned i;
 CHECK(!pagesLive&&!fsDepth&&!cod1TurretActorResources);
 for(i=0;i<R_ACTOR_PART_BUCKETS;i++)CHECK(!actorPartIndex[i]);
}
static void PageFailures(void){
 cod1TurretActorResourceState_t from=Outfit(1),to=Outfit(0);
 unsigned pass,i,prior;
 for(pass=0;pass<2;pass++)for(i=1;i<=4;i++){
  if(pass)refusedProtect=protectRequests+i;else refusedPage=pageRequests+i;
  CHECK(RE_RegisterCod1TurretActor(&from)==1&&!model.cod1TurretActor->parts);
  CHECK(model.cod1TurretActor->sealed.resource&&pagesLive==1&&!R_FindActorPin(from.model[0]));
  R_Cod1TurretActorReset();NoOwners();
 }
 noPages=1;
 CHECK(RE_RegisterCod1TurretActor(&from)==1);
 CHECK(!model.cod1TurretActor->sealed.storage&&!model.cod1TurretActor->parts&&!pagesLive);
 CHECK(!R_RegisteredActorPart(from.model[0],0));
 CompareCapture(model.cod1TurretActor,model.cod1TurretActor,2);
 R_Cod1TurretActorReset();NoOwners();noPages=0;
 CHECK(RE_RegisterCod1TurretActor(&from)==1&&pagesLive==4);
 prior=reads;refusedProtect=protectRequests+1;
 CHECK(RE_RegisterCod1TurretActor(&to)==2&&reads==prior&&pagesLive==5);
 CHECK(model.cod1TurretActor->parts&&model.cod1TurretActor->parts->pin[0]==R_FindActorPin(from.model[0]));
 R_Cod1TurretActorReset();NoOwners();
}
static void CheckOverlap(const cod1TurretActorModel_t *m){
 const c1aa14Composition_t *c=m->parts;
 const c1aa14PartData_t *data=c->pin[0]->data;
 cv14Skeleton bind=data->part.mesh.bind;
 cnsArena_t scratch={0},draw={0};
 signed char levels[C1AA14_PARTS]={0};
 unsigned char *guard=malloc(1024u*1024u),*second=malloc(1024u*1024u);
 cv14Pose pose={0};cv14Transform t;size_t n;
 CHECK(guard&&second);
 CV14_Identity(&t);CV14_ApplyPose(&bind,&pose,&t);
 draw.data=second;draw.capacity=scratch.capacity=1024u*1024u;
 scratch.data=(unsigned char *)data->part.alternate[0].surfaces[0].verts;
 CHECK(!C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 scratch.data=guard;draw.data=(unsigned char *)data->part.alternate[1].surfaces[0].indexes;
 CHECK(!C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 draw.data=guard;CHECK(!C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 draw.data=second;scratch.data=(unsigned char *)c;
 CHECK(!C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 scratch.data=guard;draw.capacity=4;
 CHECK(!C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 CHECK(!draw.used&&!scratch.used);
 draw.capacity=1024u*1024u;
 CHECK(C1AA14_CaptureParts(c,bind.world,bind.n,&scratch,&draw,0,levels,m->enabled));
 n=draw.used;CHECK(n&&scratch.used);memset(guard,0xdc,scratch.used);
 free(guard);free(second);
}
static void CheckReset(void){
 cod1TurretActorResourceState_t from=Outfit(1),to=Outfit(0);
 cod1TurretActorModel_t *donor,*warm,*again;
 unsigned i,prior,before;
 for(i=2;i<=5;i++){
  if(i==3)continue;
  CHECK(RE_RegisterCod1TurretActor(&from)==1);
  donor=model.cod1TurretActor;donor->pendingFrames++;
  if(i==5){
   int p,l;shaderTrigger=shaderCalls+1;
   for(p=0;p<to.partCount;p++)for(l=1;l<C1AA14_LODS;l++)
    shaderTrigger+=R_ActorPart(donor,p)->model.ns[l];
  }
  resetAt=(int)i;prior=reads;
  CHECK(!RE_RegisterCod1TurretActor(&to)&&!resetAt&&reads==prior);
  CHECK(!cod1TurretActorResources&&!R_FindActorPin(from.model[0])&&donor->retired);
  CHECK(donor->parts->pin[0]->refs==1&&pagesLive==4);
  R_ReleaseActorCapture(donor);NoOwners();
 }
 CHECK(RE_RegisterCod1TurretActor(&from)==1);
 donor=model.cod1TurretActor;prior=reads;before=proofRuns;
 missingShader=1;
 CHECK(RE_RegisterCod1TurretActor(&to)==2&&reads==prior);
 warm=model.cod1TurretActor;CHECK(warm->parts&&warm->parts->pin[0]==donor->parts->pin[0]);
 CHECK(!R_Cod1ActorLodAvailable(warm,0,1)&&R_Cod1ActorLodAvailable(donor,0,1));
 CHECK(!R_Cod1ActorLodShader(warm,0,1,0)&&R_Cod1ActorLodAvailable(warm,0,2));
 strcpy(to.tag[1],"tag_weapon_right");
 CHECK(RE_RegisterCod1TurretActor(&to)==3&&reads==prior&&proofRuns==before);
 again=model.cod1TurretActor;CHECK(R_Cod1ActorLodAvailable(again,0,1));
 CHECK(again->parts->pin[0]==warm->parts->pin[0]&&pagesLive==6);
 CheckOverlap(again);
 donor->pendingFrames++;warm->pendingFrames+=2;again->pendingFrames++;
 R_Cod1TurretActorReset();
 CHECK(!R_FindActorPin(to.model[0])&&warm->parts->pin[0]->refs==3&&pagesLive==6);
 R_ReleaseActorCapture(warm);CHECK(warm->pendingFrames==1&&warm->parts->pin[0]->refs==3);
 R_ReleaseActorCapture(again);CHECK(warm->parts->pin[0]->refs==2);
 R_ReleaseActorCapture(warm);CHECK(donor->parts->pin[0]->refs==1&&pagesLive==4);
 CheckOverlap(donor);R_ReleaseActorCapture(donor);NoOwners();
}
static void CheckWarm(const char *weapon){
 cod1TurretActorResourceState_t from=Outfit(1),to=Outfit(0);
 cod1TurretActorModel_t *donor,*warm,*baseline,*fresh;
 unsigned prior,newCount,miss,steps,p,proof;
 if(weapon){
  CHECK(strlen(weapon)<sizeof(from.model[3]));to=from;
  strcpy(from.model[3],weapon);strcpy(from.tag[3],"tag_weapon_right");from.partCount++;
 }
 refusedPage=pageRequests+1;
 CHECK(RE_RegisterCod1TurretActor(&to)==1&&model.cod1TurretActor->sealed.storage);
 baseline=model.cod1TurretActor;baseline->pendingFrames++;R_Cod1TurretActorReset();
 CHECK(RE_RegisterCod1TurretActor(&from)==1);donor=model.cod1TurretActor;CHECK(donor->parts);
 proof=proofRuns;steps=rebinds;prior=reads;newCount=newCaptures;miss=bindMisses;
 CHECK(RE_RegisterCod1TurretActor(&to)==2);warm=model.cod1TurretActor;
 CHECK(rebinds==steps+1&&bindMisses==miss&&newCaptures==newCount);
 CHECK(proofRuns==proof&&reads==prior&&warm->parts&&donor->parts!=warm->parts);
 CHECK(warm->parts->topology.boneCount<donor->parts->topology.boneCount);
 for(p=0;p<(unsigned)to.partCount;p++){
  CHECK(warm->parts->pin[p]==donor->parts->pin[p]&&warm->parts->pin[p]->refs==3);
  CHECK(R_ActorPart(warm,p)==R_ActorPart(donor,p));
 }
 warm->pendingFrames++;R_Cod1TurretActorReset();
 CHECK(warm->parts->pin[0]->refs==1);
 CompareOwners(baseline,warm);
 CHECK(RE_RegisterCod1TurretActor(&to)==1&&reads>prior);fresh=model.cod1TurretActor;
 CHECK(fresh->parts->pin[0]!=warm->parts->pin[0]&&fresh->parts->pin[0]->refs==2);
 CompareOwners(baseline,fresh);
 R_ReleaseActorCapture(warm);R_ReleaseActorCapture(baseline);
 R_Cod1TurretActorReset();NoOwners();
 printf("PASS %s removal: fresh topology, no reads, no bind reskin, no new proofs.\n",weapon?"weapon":"helmet");
}
/* Use real tag names. Every pair of attachment positions has a new topology
 * but all definitions reference the same three XModels. */
static void CheckMany(void){
 cod1TurretActorResourceState_t d=Outfit(1);
 cod1TurretActorModel_t *m[33];
 const c1mrSkeleton_t *s;
 const char *names[24]={""};
 unsigned n=1,i,j,count=0,prior,captures,proof,misses;
 CHECK(RE_RegisterCod1TurretActor(&d)==1);
 m[0]=model.cod1TurretActor;CHECK(m[0]->parts&&pagesLive==4);
 s=&R_ActorPart(m[0],0)->source.skeleton;
 prior=reads;captures=newCaptures;proof=proofRuns;misses=bindMisses;
 for(i=0;i<s->boneCount&&n<24;i++){
  const char *name=s->boneName[i];
  if(strncmp(name,"tag_",4)||strlen(name)>=sizeof(d.tag[0]))continue;
  for(j=0;j<n;j++)if(!strcmp(names[j],name))break;
  if(j==n)names[n++]=name;
 }
 for(i=0;i<n&&count<32;i++)for(j=0;j<n&&count<32;j++){
  if(!i&&!j)continue;
  strcpy(d.tag[1],names[i]);strcpy(d.tag[2],names[j]);
  CHECK(RE_RegisterCod1TurretActor(&d)==(int)count+2);
  count++;m[count]=model.cod1TurretActor;
  CHECK(m[count]->parts&&m[count]->parts!=m[0]->parts);
  CHECK(m[count]->parts->pin[0]==m[0]->parts->pin[0]&&pagesLive==4+count);
  CHECK(!strcmp(m[count]->parts->topology.models[1].tagName,names[i]));
  CHECK(!strcmp(m[count]->parts->topology.models[2].tagName,names[j]));
 }
 CHECK(count==32&&reads==prior&&newCaptures==captures&&proofRuns==proof&&bindMisses>misses);
 for(i=0;i<=count;i++)m[i]->pendingFrames++;
 R_Cod1TurretActorReset();CHECK(m[0]->parts->pin[1]->refs==33);
 for(i=0;i<count;i+=2){R_ReleaseActorCapture(m[i]);R_ReleaseActorCapture(m[count-1-i]);}
 CHECK(m[count]->parts->pin[2]->refs==1&&pagesLive==4);
 CheckOverlap(m[count]);R_ReleaseActorCapture(m[count]);NoOwners();
 printf("PASS %u additional compositions: %u shared models, %u changed bind fallbacks, descriptor %u vs raw %u bytes.\n",
  count,3,bindMisses-misses,(unsigned)sizeof(c1aa14Composition_t),(unsigned)sizeof(c1aa14Resource_t));
}
static void CheckScene(int mode){
 static backEndData_t frame;
 cod1TurretActorRenderState_t state={0};
 cod1TurretActorResourceState_t d=Outfit(1);
 cod1TurretActorModel_t *r;
 cod1TurretActorSubmission_t *queued[2],*draw;
 trRefEntity_t out;
 cv14Skeleton bind;cv14Transform t;cv14Pose pose={0};
 c1aa14Frame_t *capture;cnsArena_t scratch={0};
 unsigned i;size_t bytes;
 void *image;
 if(mode==1)refusedPage=pageRequests+1;
 noPages=mode==2;
 CHECK(RE_RegisterCod1TurretActor(&d)==1);r=model.cod1TurretActor;
 CHECK((r->parts!=NULL)==(mode==0)&&(r->sealed.storage!=NULL)==(mode==1));
 tr.numModels=2;ri.Cvar_Get=TestGetCvar;lazyCapture.integer=1;useLods=qtrue;
 bind=R_ActorPart(r,0)->mesh.bind;CV14_Identity(&t);CV14_ApplyPose(&bind,&pose,&t);
 scratch.capacity=1024u*1024u;scratch.data=malloc(scratch.capacity);CHECK(scratch.data);
 capture=TestCapture(r,bind.world,bind.n,&scratch,NULL);CHECK(capture);
 state.version=COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;state.size=sizeof(state);
 state.generation=3;state.ownerNum=12;state.sampleTick=4100;
 state.epochLo=1;state.hModel=1;state.boneCount=capture->boneCount;
 for(i=0;i<capture->boneCount;i++){
  memcpy(state.q[i],capture->world[i].q,16);memcpy(state.p[i],capture->world[i].p,12);
 }
 free(scratch.data);
 frame.cod1TurretArena.capacity=2u*1024u*1024u;
 frame.cod1TurretArena.data=malloc(frame.cod1TurretArena.capacity);CHECK(frame.cod1TurretArena.data);
 frame.cod1TurretArena.used=0;
 for(i=0;i<2;i++){
  backEndData[i]=&frame;tr.smpFrame=i;r_numentities=0;
  CHECK(RE_AddCod1TurretActorToScene(&state)&&r_numentities==1);
  queued[i]=frame.entities[0].cod1TurretActorSubmission;
  CHECK(queued[i]->pendingModel==r&&r->pendingFrames==i+1);
 }
 R_ClearPendingActorCaptures(0);CHECK(!queued[0]->pendingModel&&r->pendingFrames==1);
 CHECK(R_CaptureCod1TurretActor(&state,&out));
 draw=out.cod1TurretActorSubmission;CHECK(draw&&draw->surfaces);
 CHECK((draw->compact!=NULL)==(mode!=2));
 useLods=qfalse;lazyCapture.integer=0;r_numentities=0;
 CHECK(RE_AddCod1TurretActorToScene(&state)&&r_numentities==1&&r->pendingFrames==1);
 CHECK(!frame.entities[0].cod1TurretActorSubmission->pendingModel);
 /* The queued entry is nulled by reset, detached geometry stays intact. */
 bytes=frame.cod1TurretArena.used-((unsigned char *)draw-frame.cod1TurretArena.data);
 image=malloc(bytes);CHECK(image);memcpy(image,draw,bytes);
 R_Cod1TurretActorReset();
 CHECK(!queued[1]->pendingModel&&!memcmp(image,draw,bytes));
 if(draw->compact){
  CHECK(draw->compact[0].numVerts>0&&draw->compact[0].numIndexes>0);
  CHECK(draw->compact[0].indexes[0]<draw->compact[0].numVerts);
 }else CHECK(draw->geometry[0].indexes[0]<draw->geometry[0].numVerts);
 free(image);free(frame.cod1TurretArena.data);
 backEndData[0]=backEndData[1]=NULL;noPages=0;NoOwners();
}
static void CheckRepeated(void){
 cod1TurretActorResourceState_t from=Outfit(1),to=from,changed;
 cod1TurretActorModel_t *donor,*pair,*fresh;
 unsigned prior,steps,proof,miss;
 unsigned short saved,up;
 CHECK(RE_RegisterCod1TurretActor(&from)==1);donor=model.cod1TurretActor;
 prior=reads;proof=proofRuns;steps=rebinds;
 to.partCount=4;strcpy(to.model[3],from.model[2]);strcpy(to.tag[3],"tag_weapon_right");
 CHECK(RE_RegisterCod1TurretActor(&to)==2);pair=model.cod1TurretActor;
 CHECK(pair->parts&&pair->parts->pin[2]==pair->parts->pin[3]&&pair->parts->pin[3]->refs==4);
 CHECK(rebinds==steps+1&&proofRuns==proof&&reads==prior);
 CHECK(pair->parts->topology.models[2].firstBone!=pair->parts->topology.models[3].firstBone);
 CHECK(donor->parts->pin[2]==pair->parts->pin[2]);
 changed=to;
 strcpy(changed.tag[2],"tag_weapon_right");changed.tag[3][0]=0;
 CHECK(RE_RegisterCod1TurretActor(&changed)==3);fresh=model.cod1TurretActor;
 CHECK(fresh->parts->pin[2]==fresh->parts->pin[3]&&fresh->parts->pin[2]->refs==6);
 CHECK(fresh->parts->topology.models[2].anchorBone==pair->parts->topology.models[3].anchorBone);
 CHECK(fresh->parts->topology.models[3].anchorBone==pair->parts->topology.models[2].anchorBone);
 fresh->pendingFrames++;R_Cod1TurretActorReset();
 CHECK(fresh->parts->pin[2]->refs==2);R_ReleaseActorCapture(fresh);NoOwners();
 /* First registration of a repeated XModel still has two DObj positions. */
 CHECK(RE_RegisterCod1TurretActor(&to)==1);pair=model.cod1TurretActor;
 CHECK(pair->parts&&pair->parts->pin[2]==pair->parts->pin[3]&&pair->parts->pin[3]->refs==3);
 R_Cod1TurretActorReset();NoOwners();
 /* Same file identity with changed FP controls still needs a fresh bind. */
 to=Outfit(0);
 CHECK(RE_RegisterCod1TurretActor(&from)==1);
 prior=reads;proof=proofRuns;steps=rebinds;miss=bindMisses;
 __asm fnstcw saved
 up=saved^0x0800u;
 __asm fldcw up
 CHECK(RE_RegisterCod1TurretActor(&to)==2);
 __asm fldcw saved
 CHECK(rebinds==steps+1&&bindMisses==miss+1&&proofRuns==proof&&reads==prior);
 R_Cod1TurretActorReset();NoOwners();
}

int main(int argc,char **argv){
 int mode;
 tr.registered=qtrue;ri.FS_ReadFile=TestReadResource;ri.FS_FreeFile=FreeFile;
 for(mode=0;mode<3;mode++){
  cod1TurretActorResourceState_t input={0};cod1TurretActorModel_t *owner;unsigned i,p,lod,prior;
  input.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;input.size=sizeof(input);input.partCount=3;
  strcpy(input.model[0],"character_airborne");strcpy(input.model[1],"basehead_a_02");strcpy(input.model[2],"gear_US_helmet_net");
  missingMesh=mode==1;missingShader=mode==2;
  CHECK(RE_RegisterCod1TurretActor(&input)==1&&!fsDepth&&model.numLods==3);
  prior=reads;CHECK(RE_RegisterCod1TurretActor(&input)==1&&reads==prior);
  owner=model.cod1TurretActor;CHECK(owner&&(owner->parts||owner->sealed.storage)&&owner->lodBounds.resource==(owner->parts?(const void *)owner->parts:(const void *)owner->resource));
  CHECK(R_Cod1ActorLodAvailable(owner,0,1)==(mode==0));
  CHECK(R_Cod1ActorLodAvailable(owner,0,0)&&R_Cod1ActorLodAvailable(owner,0,2));
  CHECK(R_Cod1ActorLodAvailable(owner,1,2)&&!R_Cod1ActorLodAvailable(owner,2,1));
  for(p=0;p<R_ActorCount(owner);p++)for(lod=0;lod<C1AA14_LODS;lod++){
   const xm14Model *meta=&R_ActorPart(owner,p)->model;
   if(!R_Cod1ActorLodAvailable(owner,p,(int)lod))continue;
   for(i=0;i<(unsigned)meta->ns[lod];i++){
    char expected[128];shader_t *actual=R_Cod1ActorLodShader(owner,p,lod,i);
    CHECK(R_Cod1TurretActorPath(expected,"skins/",meta->skin[lod][i]));
    CHECK(actual&&!actual->defaultShader&&!strcmp(actual->name,expected));
   }
  }
  CHECK(!R_Cod1ActorLodShader(owner,2,2,0));
  owner->pendingFrames++;R_Cod1TurretActorReset();CHECK(owner->retired&&owner->pendingFrames==1&&(owner->parts||owner->sealed.storage));
  R_ReleaseActorCapture(owner);CHECK(!cod1ActorSkinScratch.data);
 }
 CheckChanges();
 NoOwners();PageFailures();CheckReset();CheckWarm(NULL);CheckMany();
 for(mode=0;mode<3;mode++)CheckScene(mode);
 if(argc==2)CheckWarm(argv[1]);
 CheckRepeated();
 puts("PASS optional mesh / shader fallback, exact material per level, FS LIFO, repeated registration and retirement.");
 return 0;
}

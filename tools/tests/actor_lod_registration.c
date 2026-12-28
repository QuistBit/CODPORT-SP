/* Offline registration of locally supplied XModels. FS and shader lookup
 * record inputs and release order. The complete resource loader is compiled. */
#include "tr_local.h"
#include "tr_cod1_turret_actor_resource.inc"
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
void R_ClearActorCapturePins(void){modelSerial=0;}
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

static unsigned capturePairs,meshPairs;
static void CompareCapture(const cod1TurretActorModel_t *a,const cod1TurretActorModel_t *b,unsigned lod){
 cv14Skeleton bind=a->resource->part[0].mesh.bind;cv14Transform t;cv14Pose pose={0};
 signed char levels[C1AA14_PARTS]={0};cnsArena_t arena={0};size_t size;unsigned p;
 unsigned char *reference;
 CV14_Identity(&t);t.p[0]=23.5f;t.p[1]=-39.f;t.p[2]=17.125f;
 CV14_ApplyPose(&bind,&pose,&t);
 for(p=0;p<a->resource->partCount;p++)
  levels[p]=R_Cod1ActorLodAvailable(a,p,(int)lod)?(signed char)lod:0;
 arena.capacity=1024u*1024u;arena.data=calloc(1,arena.capacity);CHECK(arena.data);
 CHECK(C1AA14_CaptureRegisteredLods(&a->sealed,a->resource,bind.world,bind.n,&arena,0,levels));
 size=arena.used;reference=malloc(size);CHECK(reference);
 memcpy(reference,arena.data,size);
 /* Identical output addresses let us compare even the embedded pointers. */
 memset(arena.data,0,size);arena.used=0;
 CHECK(C1AA14_CaptureRegisteredLods(&b->sealed,b->resource,bind.world,bind.n,&arena,0,levels));
 CHECK(arena.used==size&&!memcmp(reference,arena.data,size));
 free(reference);free(arena.data);capturePairs++;
}
static void CompareOwners(const cod1TurretActorModel_t *a,const cod1TurretActorModel_t *b){
 const c1aa14Resource_t *x=a->resource,*y=b->resource;
 c1dtTopology_t top=y->topology;unsigned p,l,s;
 c1aaBounds575_t pose=b->poseBounds,levels=b->lodBounds;
 CHECK(a!=b&&x!=y&&a->sealed.resource==x&&b->sealed.resource==y);
 CHECK(a->sealed.bytes==b->sealed.bytes&&x->partCount==y->partCount&&x->sourceBytes==y->sourceBytes);
 CHECK(!memcmp(&a->definition,&b->definition,sizeof(a->definition)));
 CHECK(!memcmp(a->bounds,b->bounds,sizeof(a->bounds)));
 CHECK(pose.resource==y&&levels.resource==y);
 pose.resource=levels.resource=x;
 CHECK(!memcmp(&pose,&a->poseBounds,sizeof(pose))&&!memcmp(&levels,&a->lodBounds,sizeof(levels)));
 for(p=0;p<x->partCount;p++){
  const c1aa14Part_t *u=x->part+p,*v=y->part+p;
  CHECK(top.models[p].resource==&v->source);
  top.models[p].resource=&u->source;
  CHECK(!memcmp(&u->source,&v->source,sizeof(u->source))&&!memcmp(&u->model,&v->model,sizeof(u->model)));
  CHECK(!memcmp(&u->mesh.bind,&v->mesh.bind,sizeof(u->mesh.bind))&&!strcmp(u->tag,v->tag));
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
 CHECK(!memcmp(&x->topology,&top,sizeof(top)));
 for(l=0;l<C1AA14_LODS;l++)CompareCapture(a,b,l);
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
  CHECK(RE_RegisterCod1TurretActor(&to)==1&&!fsDepth);
  ref=model.cod1TurretActor;ref->pendingFrames++;
  R_Cod1TurretActorReset();CHECK(!R_RegisteredActorPart(to.model[0],0));
  missingMesh=mode==3;missingShader=mode==4;
  CHECK(RE_RegisterCod1TurretActor(&from)==1&&!fsDepth);
  donor=model.cod1TurretActor;missingMesh=missingShader=0;
  CHECK(R_RegisteredActorPart(from.model[0],0)==donor->resource->part);
  CHECK(!R_RegisteredActorPart("Character_airborne",0));
  bad=from;strcpy(bad.tag[1],"tag_absent_from_skeleton");
  prior=reads;CHECK(!RE_RegisterCod1TurretActor(&bad)&&reads==prior&&!fsDepth);
  CHECK(RE_RegisterCod1TurretActor(&to)==2&&!fsDepth);
  if(mode==0||mode==6)CHECK(reads==prior);
  if(mode==1)CHECK(reads==prior+3);
  if(mode==2||mode==5)CHECK(reads==prior+5);
  if(mode==3||mode==4)CHECK(reads==prior+1);
  warm=model.cod1TurretActor;CHECK(warm->next==donor);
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
    shaderTrigger+=model.cod1TurretActor->resource->part[p].model.ns[l];
  }
  resetAt=mode;CHECK(!RE_RegisterCod1TurretActor(&to));
  CHECK(!fsDepth&&!resetAt&&!cod1TurretActorResources);
  prior=reads;CHECK(RE_RegisterCod1TurretActor(&to)==1&&!fsDepth&&reads==prior+13);
  R_Cod1TurretActorReset();
 }
 printf("PASS registered actor parts: %u surfaces, %u full captures, 5 reset boundaries.\n",meshPairs,capturePairs);
}

int main(void){
 int mode;
 tr.registered=qtrue;ri.FS_ReadFile=TestReadResource;ri.FS_FreeFile=FreeFile;
 for(mode=0;mode<3;mode++){
  cod1TurretActorResourceState_t input={0};cod1TurretActorModel_t *owner;unsigned i,p,lod,prior;
  input.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;input.size=sizeof(input);input.partCount=3;
  strcpy(input.model[0],"character_airborne");strcpy(input.model[1],"basehead_a_02");strcpy(input.model[2],"gear_US_helmet_net");
  missingMesh=mode==1;missingShader=mode==2;
  CHECK(RE_RegisterCod1TurretActor(&input)==1&&!fsDepth&&model.numLods==3);
  prior=reads;CHECK(RE_RegisterCod1TurretActor(&input)==1&&reads==prior);
  owner=model.cod1TurretActor;CHECK(owner&&owner->sealed.storage&&owner->lodBounds.resource==owner->resource);
  CHECK(R_Cod1ActorLodAvailable(owner,0,1)==(mode==0));
  CHECK(R_Cod1ActorLodAvailable(owner,0,0)&&R_Cod1ActorLodAvailable(owner,0,2));
  CHECK(R_Cod1ActorLodAvailable(owner,1,2)&&!R_Cod1ActorLodAvailable(owner,2,1));
  for(p=0;p<owner->resource->partCount;p++)for(lod=0;lod<C1AA14_LODS;lod++){
   const xm14Model *meta=&owner->resource->part[p].model;
   if(!R_Cod1ActorLodAvailable(owner,p,(int)lod))continue;
   for(i=0;i<(unsigned)meta->ns[lod];i++){
    char expected[128];shader_t *actual=R_Cod1ActorLodShader(owner,p,lod,i);
    CHECK(R_Cod1TurretActorPath(expected,"skins/",meta->skin[lod][i]));
    CHECK(actual&&!actual->defaultShader&&!strcmp(actual->name,expected));
   }
  }
  CHECK(!R_Cod1ActorLodShader(owner,2,2,0));
  owner->pendingFrames++;R_Cod1TurretActorReset();CHECK(owner->retired&&owner->pendingFrames==1&&owner->sealed.storage);
  R_ReleaseActorCapture(owner);CHECK(!cod1ActorSkinScratch.data);
 }
 CheckChanges();
 puts("PASS optional mesh / shader fallback, exact material per level, FS LIFO, repeated registration and retirement.");
 return 0;
}

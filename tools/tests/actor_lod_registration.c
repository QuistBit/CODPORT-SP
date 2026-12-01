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
static int missingMesh,missingShader;

model_t *R_AllocModel(void){memset(&model,0,sizeof(model));model.index=1;return &model;}
void R_ClearActorCapturePins(void){}
void QDECL Com_sprintf(char *out,int length,const char *format,...){
 va_list args;va_start(args,format);vsnprintf(out,(size_t)length,format,args);va_end(args);
}
shader_t *R_FindShader(const char *name,int lightmap,qboolean mip){
 unsigned i;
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
 *out=malloc((size_t)size);CHECK(*out&&fread(*out,1,(size_t)size,f)==(size_t)size);
 fclose(f);buffers[fsDepth++]=*out;return (int)size;
}
static void FreeFile(void *ptr){CHECK(fsDepth&&buffers[--fsDepth]==ptr);free(ptr);}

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
 puts("PASS optional mesh / shader fallback, exact material per level, FS LIFO, repeated registration and retirement.");
 return 0;
}

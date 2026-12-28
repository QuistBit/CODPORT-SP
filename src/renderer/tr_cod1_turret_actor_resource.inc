#include "tr_cod1_turret_actor.h"
#include "cod1_view_hands_material.h"
static cod1TurretActorModel_t *cod1TurretActorResources;
static uint64_t cod1ActorRegistration=1;
/* Skinning is synchronous on the renderer front end. Only the final draw
 * vertices and the animated bounds have to survive until backend completion. */
cnsArena_t cod1ActorSkinScratch;
static int R_ReserveActorSkinScratch(size_t bytes) {
 unsigned char *data;
 if (bytes <= cod1ActorSkinScratch.capacity) return 1;
 data = realloc(cod1ActorSkinScratch.data, bytes);
 if (!data) return 0;
 cod1ActorSkinScratch.data = data;
 cod1ActorSkinScratch.capacity = bytes;
 return 1;
}
#include "tr_cod1_turret_actor_parts.inc"
static void R_FreeActorResource(cod1TurretActorModel_t *r){
 if(r->parts)C1AA14_ReleaseView(r->parts);
 else if(r->sealed.storage)C1AA14_Unseal(&r->sealed);
 else C1AA14_Free(r->resource);
 free(r);
}
void R_ReleaseActorCapture(cod1TurretActorModel_t*r){if(r&&r->pendingFrames){r->pendingFrames--;if(r->retired&&!r->pendingFrames)R_FreeActorResource(r);}}
void R_Cod1TurretActorReset(void){cod1TurretActorModel_t*r=cod1TurretActorResources,*next;
 if(!++cod1ActorRegistration)++cod1ActorRegistration;
 R_ClearActorIndex();
 R_ClearActorCapturePins();while(r){next=r->next;r->retired=1;if(!r->pendingFrames)R_FreeActorResource(r);r=next;}cod1TurretActorResources=NULL;
 free(cod1ActorSkinScratch.data);
 memset(&cod1ActorSkinScratch,0,sizeof(cod1ActorSkinScratch));
}
static int R_Cod1TurretActorPath(char out[128],const char*prefix,const char*name){size_t i,n;if(!name||!memchr(name,0,64)||!(n=strlen(name))||n>=64||strstr(name,"..")||strchr(name,':')||strchr(name,'\\')||strchr(name,'/'))return 0;for(i=0;i<n;i++)if((unsigned char)name[i]<32)return 0;if(strlen(prefix)+n>=128)return 0;strcpy(out,prefix);strcat(out,name);return 1;}
/* Existing registrations keep the exact case-sensitive XModel and all
 * of its decoded, immutable surfaces until RE_BeginRegistration or reset.
 * Look up the part by its actual name. Neither the owning entity nor the
 * attachment tag identifies a model. Never borrow across a file or shader
 * callback. A missing optional LOD is not a negative cache entry. */
static const c1aa14Part_t *R_RegisteredActorPart(const char *name,int lod){
 const cod1TurretActorModel_t *owner;
 c1aa14PartRef_t *pin=R_FindActorPin(name);
 if(pin&&lod>=0&&lod<C1AA14_LODS&&(!lod||pin->data->part.alternate[lod-1].count))return &pin->data->part;
 for(owner=cod1TurretActorResources;owner;owner=owner->next){
  const c1aa14Resource_t *r=owner->sealed.resource;
  unsigned i;
  if(!r||owner->retired||owner->handle<=0||
     owner->resource!=r||owner->sealed.storage!=r||
     owner->sealed.bytes<C1AA14_Align(sizeof(*r))+C1AA14_Align(sizeof(c1aa14Proofs_t))||
     r->partCount>C1AA14_PARTS||r->partCount!=(unsigned)owner->definition.partCount)continue;
  for(i=0;i<r->partCount;i++){
   const c1aa14Part_t *part=r->part+i;
   if(memchr(owner->definition.model[i],0,sizeof(owner->definition.model[i]))&&
      !strcmp(part->source.modelName,name)&&!strcmp(owner->definition.model[i],name)&&
      R_Cod1ActorLodAvailable(owner,i,lod))return part;
  }
 }
 return NULL;
}
/* The base model already owns the skeleton. Only publish an optional LOD
 * when its mesh and every shader in that level's own material list exist. */
static void R_LoadActorLod(cod1TurretActorModel_t *model,unsigned part,unsigned lod,unsigned registered,c1aa14PartRef_t **pin){
 const uint64_t registration=cod1ActorRegistration;
 const xm14Model *meta=&R_ActorPart(model,part)->model;
 shader_t *shaders[XM14_SURFS];char path[128];void *data=NULL;int bytes,s;
 if(!meta->lod[lod][0]||meta->ns[lod]<1||meta->ns[lod]>XM14_SURFS)return;
 for(s=0;s<meta->ns[lod];s++){
  if(!R_Cod1TurretActorPath(path,"skins/",meta->skin[lod][s]))return;
  shaders[s]=R_FindShader(path,LIGHTMAP_NONE,qtrue);
  if(!tr.registered||registration!=cod1ActorRegistration||!shaders[s]||shaders[s]->defaultShader)return;
 }
 if(!R_Cod1TurretActorPath(path,"xmodelsurfs/",meta->lod[lod]))return;
 if(model->parts){
  /* The pin owns a positively loaded LOD. Material acceptance still belongs
   * to this registration. A failed shader disables just this occurrence. */
  if(R_ActorPart(model,part)->alternate[lod-1].count==meta->ns[lod]){
   memcpy(model->alternateShader[lod-1][part],shaders,(size_t)meta->ns[lod]*sizeof(*shaders));
   model->enabled[part]|=1u<<lod;
  }
  return;
 }
 if(registered){
  const c1aa14Part_t *src=*pin?&(*pin)->data->part:R_RegisteredActorPart(model->definition.model[part],(int)lod);
  if(src&&C1AA14_CopyRegisteredLod(model->resource,part,lod,src)){
   memcpy(model->alternateShader[lod-1][part],shaders,(size_t)meta->ns[lod]*sizeof(*shaders));
   return;
  }
 }
 if(*pin){C1AA14_DropPart(*pin);*pin=NULL;}
 bytes=ri.FS_ReadFile(path,&data);
 if(tr.registered&&registration==cod1ActorRegistration&&bytes>0&&C1AA14_LoadLod(model->resource,part,lod,data,(size_t)bytes))
  memcpy(model->alternateShader[lod-1][part],shaders,(size_t)meta->ns[lod]*sizeof(*shaders));
 if(data)ri.FS_FreeFile(data);
}
static int R_ReserveActorLodScratch(const cod1TurretActorModel_t *r){
 size_t bytes=C1AA14_Align(sizeof(c1aa14Frame_t));unsigned p,lod,s;
 for(p=0;p<R_ActorCount(r);p++){
  size_t maximum=0;
  for(lod=0;lod<C1AA14_LODS;lod++){
   c1aa14MeshView_t mesh;size_t level;
   if(!R_Cod1ActorLodAvailable(r,p,(int)lod)||!C1AA14_MeshView(R_ActorPart(r,p),(int)lod,&mesh))continue;
   level=C1AA14_Align(mesh.count*sizeof(c1aa14Surface_t));
   for(s=0;s<mesh.count;s++){
    const cnSourceSurface_t *sf=mesh.surfaces+s;
    if(!C1AA14_Add(&level,C1AA14_Align(sf->numVerts*sizeof(c1aa14Vertex_t)))||
       !C1AA14_Add(&level,C1AA14_Align(sf->numIndexes*sizeof(unsigned short))))return 0;
   }
   if(level>maximum)maximum=level;
  }
  if(!maximum||!C1AA14_Add(&bytes,maximum))return 0;
 }
 return R_ReserveActorSkinScratch(bytes+15);
}
/* Called only through the typed registration export, not a fixed actor alias. */
qhandle_t RE_RegisterCod1TurretActor(const cod1TurretActorResourceState_t*input){
 cod1TurretActorResourceState_t def;cod1TurretActorModel_t*r,*old;model_t*model;
 c1aa14PartInput_t parts[C1AA14_PARTS];void*data[C1AA14_PARTS][3];char partNames[C1AA14_PARTS][64];unsigned i,j;int ok=0,numLods=1;
 const uint64_t registration=cod1ActorRegistration;
 const c1aa14Part_t *ready[C1AA14_PARTS]={0};unsigned registered=0;
 c1aa14PartRef_t *pins[C1AA14_PARTS]={0};c1aa14Initial_t initial;
 if(!tr.registered||!input)return 0;memcpy(&def,input,sizeof(def));
 if(def.version!=COD1_TURRET_ACTOR_RESOURCE_VERSION||def.size!=sizeof(def)||def.partCount<1||def.partCount>C1AA14_PARTS)return 0;
 for(i=0;i<C1AA14_PARTS;i++){
  char path[128];if(i<(unsigned)def.partCount){if(!R_Cod1TurretActorPath(path,"xmodel/",def.model[i])||!memchr(def.tag[i],0,64)||(def.tag[i][0]&&strncmp(def.tag[i],"tag_",4)))return 0;}
  else if(def.model[i][0]||def.tag[i][0])return 0;
 }
 /* Canonical strings prevent unused padding from creating duplicate resources. */
 for(i=0;i<C1AA14_PARTS;i++){size_t n=strlen(def.model[i]),t=strlen(def.tag[i]);memset(def.model[i]+n,0,64-n);memset(def.tag[i]+t,0,64-t);}
 for(old=cod1TurretActorResources;old;old=old->next)if(!memcmp(&old->definition,&def,sizeof(def)))return old->handle;
 memset(data,0,sizeof(data));memset(parts,0,sizeof(parts));r=(cod1TurretActorModel_t*)calloc(1,sizeof(*r));if(!r)return 0;r->definition=def;
 for(i=0;i<(unsigned)def.partCount;i++){
  char path[128];xm14Model meta;int bytes;
  parts[i].modelName=def.model[i];parts[i].tag=def.tag[i];
  if(R_RegisteredActorPart(def.model[i],0)){
   registered|=1u<<i;
   continue;
  }
  if(!R_Cod1TurretActorPath(path,"xmodel/",def.model[i]))goto done;
  bytes=ri.FS_ReadFile(path,&data[i][0]);if(bytes<1||bytes>16*1024*1024||!data[i][0]||!XM14_Model(data[i][0],bytes,&meta))goto done;
  parts[i].model=data[i][0];parts[i].modelBytes=bytes;
  if(!R_Cod1TurretActorPath(path,"xmodelparts/",meta.lod[0]))goto done;strcpy(partNames[i],meta.lod[0]);parts[i].partsName=partNames[i];
  bytes=ri.FS_ReadFile(path,&data[i][1]);if(bytes<1||bytes>16*1024*1024||!data[i][1])goto done;parts[i].parts=data[i][1];parts[i].partsBytes=bytes;
  if(!R_Cod1TurretActorPath(path,"xmodelsurfs/",meta.lod[0]))goto done;
  bytes=ri.FS_ReadFile(path,&data[i][2]);if(bytes<1||bytes>16*1024*1024||!data[i][2])goto done;parts[i].mesh=data[i][2];parts[i].meshBytes=bytes;
 }
 if(!tr.registered||registration!=cod1ActorRegistration)goto done;
 if(registered){
  /* The first lookup recorded positions, never pointers into a resource
   * which file reads or a registration reset could have released. */
  for(i=0;i<(unsigned)def.partCount;i++)if(registered&(1u<<i)){
   ready[i]=R_RegisteredActorPart(def.model[i],0);
   if(!ready[i])goto done;
   if(!memchr(ready[i]->source.partsName,0,sizeof(partNames[i])))goto done;
   strcpy(partNames[i],ready[i]->source.partsName);parts[i].partsName=partNames[i];
  }
  if(!R_TryActorParts(r,parts,ready,pins)&&
     !C1AA14_Assemble(parts,def.partCount,ready,&r->resource))goto done;
 }else if(!C1AA14_Create(parts,def.partCount,&r->resource))goto done;
 if(r->parts){
  if(!R_InitialActorParts(r))goto done;
 }else{cv14Skeleton bind=r->resource->part[0].mesh.bind;cv14Pose empty;cv14Transform identity;cnsArena_t arena;c1aa14Frame_t*captured;
  memset(&empty,0,sizeof(empty));CV14_Identity(&identity);CV14_ApplyPose(&bind,&empty,&identity);memset(&arena,0,sizeof(arena));arena.capacity=16u*1024u*1024u;arena.data=malloc(arena.capacity);if(!arena.data)goto done;
  captured=C1AA14_Capture(r->resource,bind.world,bind.n,&arena);if(captured){C1AA14_Initial(captured,&initial);memcpy(r->bounds,captured->bounds,sizeof(r->bounds));}free(arena.data);
  /* Keep LOD0 usable even when scratch for a larger alternative cannot grow. */
  if(!captured || !R_ReserveActorSkinScratch(arena.used+15))goto done;
 }
 for(i=0;i<(unsigned)def.partCount;i++)for(j=1;j<C1AA14_LODS;j++){
  R_LoadActorLod(r,i,j,registered&(1u<<i),pins+i);
  if(!tr.registered||registration!=cod1ActorRegistration)goto done;
  if(R_Cod1ActorLodAvailable(r,i,(int)j)&&numLods<(int)j+1)numLods=(int)j+1;
 }
 if(numLods>1&&!R_ReserveActorLodScratch(r)){
  if(r->parts)memset(r->enabled,0,sizeof(r->enabled));else C1AA14_DiscardLods(r->resource);
  memset(r->alternateShader,0,sizeof(r->alternateShader));numLods=1;
 }
 /* Sealing is optional: allocation/protection failure preserves the strict
  * existing resource. Successful copies contain no pointer to the old owner. */
 if(r->parts||R_StoreActorParts(r,parts,&initial,pins)){
  C1AA14_ComposeBounds(r->parts,r->enabled,1,&r->poseBounds);
  C1AA14_ComposeBounds(r->parts,r->enabled,C1AA14_LODS,&r->lodBounds);
 }else if(C1AA14_Seal(r->resource,&r->sealed)){
  C1AA14_Free(r->resource);r->resource=(c1aa14Resource_t*)r->sealed.resource;
  C1AA575_Build(r->resource,&r->poseBounds);C1AA575_BuildLevels(r->resource,&r->lodBounds,C1AA14_LODS);
 }
 for(i=0;i<(unsigned)def.partCount;i++)for(j=0;j<(unsigned)R_ActorPart(r,i)->mesh.numSurfaces;j++){
  char path[128];
  const char *skin=C1VM14_Skin0(&R_ActorPart(r,i)->model,def.model[i],0,i,j);
  if(!R_Cod1TurretActorPath(path,"skins/",skin))goto done;
  r->shader[i][j]=R_FindShader(path,LIGHTMAP_NONE,qtrue);
  if(!tr.registered||registration!=cod1ActorRegistration||!r->shader[i][j]||r->shader[i][j]->defaultShader)goto done;
 }
 model=R_AllocModel();if(!tr.registered||registration!=cod1ActorRegistration||!model)goto done;
 Com_sprintf(model->name,sizeof(model->name),"@cod1_turret_actor_%d",model->index);model->type=MOD_COD1_TURRET_ACTOR;model->cod1TurretActor=r;model->numLods=numLods;model->dataSize=sizeof(*r);r->handle=model->index;r->next=cod1TurretActorResources;cod1TurretActorResources=r;ok=1;
 R_IndexActorParts(r->parts);
 done:/* FS_ReadFile uses temporary Hunk storage; unwind our reads in LIFO
       * order on success and on any partially loaded prefix. */
 for(i=C1AA14_PARTS;i>0;--i)for(j=3;j>0;--j)if(data[i-1][j-1])ri.FS_FreeFile(data[i-1][j-1]);
 R_ClearActorPins(pins);
 if(!ok){R_FreeActorResource(r);return 0;}
 return tr.registered&&registration==cod1ActorRegistration?r->handle:0;
}

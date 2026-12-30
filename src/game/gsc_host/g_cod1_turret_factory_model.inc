/* Owned resource/field phase of setmodel. This does not claim DObj topology,
 * tags, animation or firstthink. No constructor selector is enabled here.
 * The existing server bank validates real model/LOD0 parts before the entity
 * adopts its name/index; a configstring alone is never resource authority. */
typedef struct {
 GscTurretFactoryRow*row;GscTurretFactoryRow before;gentity_t body;
 GscTestItemScene items;int time,initialization;
} GscTurretFactoryModelLease;
static int GscTurretFactoryModelCurrent(const GscTurretFactoryModelLease*l){
 return gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&!gscTestStopRequested&&!gscTestCompleted&&
  !level.spawning&&!level.restarted&&level.time==l->time&&gscTestItemInitialization==l->initialization&&
  l->before.session==gscTestSession&&l->before.sessionId==gscTestId&&
  G_Cod1EntitySameAllocation(&l->before.owner)&&!memcmp(l->row,&l->before,sizeof(l->before))&&
  !memcmp(g_entities+l->before.owner.slot,&l->body,sizeof(l->body))&&
  !memcmp(&gscTestItem,&l->items,sizeof(l->items))&&GscTestItemCurrent(&l->items)&&GscTurretFactoryBody(l->row);
}
static int GscTurretFactoryModelReference(const cod1ModelResourceReference_t*r,const char*name,int slot){
 return r->version==COD1_MODEL_RESOURCE_REFERENCE_VERSION&&r->bytes==sizeof(*r)&&r->operation==COD1_MODEL_RESOURCE_QUERY&&
  !r->reserved&&r->scene&&r->slot>0&&r->slot<=COD1_PRECACHE_MODELS&&(!slot||r->slot==(unsigned)slot)&&
  memchr(r->name,0,sizeof(r->name))&&!strcmp(r->name,name);
}
int G_Cod1TurretFactorySetModel(const GscEntityRef*ref,const char*input,char*error,size_t cap){
 GscTurretFactoryRow*r;GscTurretFactoryModelLease l;cod1ModelPrecache_t load;
 cod1ModelResourceReference_t query,resource,validate,expected,result;const char*path=NULL;char name[MAX_QPATH];int status,index,slot=0,ok=0;
 if(!ref||GscTurretFactoryPrivate(ref,sizeof(*ref)))return 0;
 r=GscTurretFactoryFind(ref);if(!r)return -1;
 if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}
 if(!input||(cap&&!error)||GscTurretFactoryPrivate(input,MAX_QPATH)||GscTurretFactoryPrivate(error,cap)||
  C1TS14_Overlap(input,MAX_QPATH,error,cap)||C1TS14_Overlap(ref,sizeof(*ref),error,cap)||
  !Cod1PrecacheName(input,1)||strncmp(input,"xmodel/",7)||strchr(input,'\\')||
  !r->committed||!GscTurretFactoryBody(r))return 0;
 memset(name,0,sizeof(name));strcpy(name,input);
 memset(&l,0,sizeof(l));l.row=r;l.before=*r;l.body=g_entities[ref->slot];l.items=gscTestItem;l.time=level.time;l.initialization=gscTestItemInitialization;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretFactoryModelCurrent(&l))goto done;
 memset(&query,0,sizeof(query));query.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;query.bytes=sizeof(query);query.operation=COD1_MODEL_RESOURCE_QUERY;strcpy(query.name,name);
 memset(&resource,0,sizeof(resource));status=trap_Cod1ModelResourceReference(&query,&resource);
 if(!GscTurretFactoryModelCurrent(&l))goto done;
 if(status==COD1_PRECACHE_UNAVAILABLE){
  memset(&load,0,sizeof(load));load.version=COD1_PRECACHE_VERSION;load.bytes=sizeof(load);strcpy(load.name,name);
  slot=trap_Cod1ModelPrecache(&load);if(!GscTurretFactoryModelCurrent(&l)||slot<=0||slot>COD1_PRECACHE_MODELS)goto done;
  query.slot=(unsigned)slot;memset(&resource,0,sizeof(resource));status=trap_Cod1ModelResourceReference(&query,&resource);
  if(!GscTurretFactoryModelCurrent(&l))goto done;
 }
 if(status!=1||!GscTurretFactoryModelReference(&resource,name,slot))goto done;
 index=G_Cod1ScriptModelResolve(name,&path);
 if(!GscTurretFactoryModelCurrent(&l)||index<=0||index>=MAX_MODELS||!path||strcmp(path,name))goto done;
 validate=resource;validate.operation=COD1_MODEL_RESOURCE_VALIDATE;expected=validate;memset(&result,0,sizeof(result));
 if(trap_Cod1ModelResourceReference(&validate,&result)!=1||memcmp(&validate,&result,sizeof(result))||
  memcmp(&validate,&expected,sizeof(expected))||
  !GscTurretFactoryModelCurrent(&l)||strcmp(path,name))goto done;
 /* No external work after this point. Resource and entity publication use
  * copied values; retirement can never redirect this write to a new slot. */
 r->modelIndex=index;r->modelPath=path;strcpy(r->model,name);r->modelResource=resource;
 g_entities[ref->slot].model=(char*)path;g_entities[ref->slot].s.modelindex=index;ok=1;
done:
 gscFactoryTurretBusy=0;
 if(!ok)GscTestError(error,cap,"turret model registration resource/owner/phase boundary refused");
 return ok;
}

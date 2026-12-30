/* Actual factory row/body/model transition and EntitySetModel entry, with
 * authored allocator, item authority and server resource/configstring leaves.
 * This is not a genuine GAME bootstrap, DObj or posed/tagged turret. */
#include "g_local.h"
#include "cod1_gsc/gsc_session.h"
#include "g_cod1_entity_host.h"
#include "cod1_gsc/gsc_fixture.h"
#include "bg_cod1_weapondef.h"
#include "cod1_precache.h"
#include "bg_cod1_script_entity.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "item_scene_production.inc"
gentity_t g_entities[MAX_GENTITIES];level_locals_t level;
static GscTestItemScene gscTestItem;
static GscSession*gscTestSession;static uint64_t gscTestId;
static int gscTestItemInitialization,gscTestStopRequested,gscTestCompleted;
static cwDef_t definition;static unsigned revision,generation;
static GscEntityRef owner;
static int step,injectStep,mutation,queryStatus,loadStatus,resolveStatus,validateStatus,replyFault,reenter,loaded,resolves,loads,cases;
static char stable[MAX_QPATH],inputName[MAX_QPATH];
static char registeredModels[MAX_MODELS][MAX_QPATH];static char g_cod1ScriptModelPaths[MAX_MODELS][MAX_QPATH];static unsigned int g_cod1ScriptModelCacheEpoch;static int g_cod1ScriptModelCacheRetired;
static char stableNames[5][MAX_QPATH],installedModel[MAX_QPATH],events[64];static unsigned eventN;
static int leafKind,injected,missingB,freeStatus,links;static GscEntityRef*borrowedRef;
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int GscTurretPrecachePrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int GscTestItemCurrent(const GscTestItemScene*s){return !memcmp(s,&gscTestItem,sizeof(*s))&&!s->failed;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot==owner.slot&&r->epoch==owner.epoch&&r->generation==generation;}
unsigned CW_RegistryRevision(void){return revision;}
const cwDef_t*CW_Get(int i){return i==0?&definition:NULL;}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static void GscTestError(char*e,size_t n,const char*s){if(e&&n)snprintf(e,n,"%s",s);}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
void QDECL G_Error(const char*fmt,...){(void)fmt;fprintf(stderr,"unexpected GAME fatal cleanup\n");exit(2);}
int G_Cod1ScriptModelResolve(const char*,const char**);

#include "bg_cod1_ammo_registry.h"
uint64_t G_Cod1EntityMapEpoch(void);
int G_Cod1ScriptModelFind(const char*,const char**);
static uint64_t gscTestMapEpoch;static int gscTestBusy=1,mapCurrent=1,moduleCurrent=1,snapshotMutation;
static GscSessionSnapshot fixtureView;
static int GscVehicleMapCurrent(uint64_t e){return mapCurrent&&e==owner.epoch;}
static int GscTestModuleReadCurrent(void){return moduleCurrent;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
 if(s!=gscTestSession)return 0;*out=fixtureView;
 if(snapshotMutation){snapshotMutation=0;gscTestId++;}return 1;
}
#include "map_owner_production.inc"
#include "scope_production.inc"
#include "map_storage_production.inc"
static void scope_fixture_reset(void){
 memset(&gscMapItems,0,sizeof(gscMapItems));memset(&gscModelRegistration,0,sizeof(gscModelRegistration));
 memset(&fixtureView,0,sizeof(fixtureView));gscModelRegistrationSerial=0;
 gscTestBusy=mapCurrent=moduleCurrent=1;snapshotMutation=0;gscTestMapEpoch=1;
}
static void scope_setup(void){
 gscMapItems.selected=gscMapItems.ready=1;gscMapItems.session=gscTestSession;gscMapItems.id=gscTestId;gscMapItems.epoch=owner.epoch;
 gscMapItems.registry.registryRevision=17;gscMapItems.registry.descriptorFingerprint=33;gscMapItems.registry.metadataFingerprint=51;
 fixtureView.session_id=gscTestId;fixtureView.has_runtime=1;fixtureView.state=GSC_SESSION_PREPARED;
 fixtureView.origin_host_ms=fixtureView.last_host_ms=-1;fixtureView.logical_ms=-1;
}
static void scope_running(void){fixtureView.state=GSC_SESSION_RUNNING;fixtureView.busy=1;fixtureView.active_threads=1;fixtureView.origin_host_ms=fixtureView.last_host_ms=level.time;fixtureView.logical_ms=0;}

#include "factory_prefix_production.inc"
static int cod1DObjBuildBusy,cod1DObjBuildCancelled,cod1DObjFactoryBuild;
static uint64_t cod1DObjMutation,cod1DObjEpoch,cod1SpatialEpoch;
static cod1SpatialActorKey_t cod1DObjPendingKey;
static sharedEntity_t cod1DObjFactoryBody;
static void*cod1DObjInstances[MAX_GENTITIES];static struct{int active;}cod1SpatialActors[MAX_GENTITIES];
static struct{int num_entities;}sv;
static int tableReady=1,instance,dobjFault,builds,frees,queries;static cod1SpatialActorKey_t installed;
static int CS_TableReady(void){return tableReady;}
static int CS_KeyValid(const cod1SpatialActorKey_t*k){return k&&k->epoch&&k->lease&&k->generation&&k->slot<ENTITYNUM_MAX_NORMAL;}
static int CS_KeyEqual(const cod1SpatialActorKey_t*a,const cod1SpatialActorKey_t*b){return !memcmp(a,b,sizeof(*a));}
static sharedEntity_t*SV_GentityNum(int slot){return (sharedEntity_t*)(g_entities+slot);}
/* Legacy mode is not exercised by this bounded proposed-factory fixture. */
static int CD_Eligible(const cod1SpatialActorKey_t*k,sharedEntity_t**e){(void)k;(void)e;return COD1_DOBJ_INVALID;}
#include "engine_factory_proposal.inc"

static uint64_t gscSoundEpoch=1;static char gscSoundIndices[256][128];
uint64_t G_Cod1EntityMapEpoch(void){return owner.epoch;}
#include "factory_frames_production.inc"
static int current(void*u){(void)u;return 1;}
static gentity_t expectedBody;static GscTurretFactoryRow expectedRow;
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"FAIL case=%d step=%d %s\n",cases,step,what);exit(1);}}
static void callback(void){
 step++;
 if(leafKind!=injectStep||injected)return;injected=1;
 switch(mutation){
 case 1:generation++;memset(g_entities+owner.slot,0,sizeof(gentity_t));g_entities[owner.slot].health=12345;break;
 case 2:gscFactoryTurrets[0].serial++;break;
 case 3:gscTestId++;break;
 case 4:gscTestItem.incarnation++;break;
 case 5:revision++;break;
 case 6:definition.hash++;break;
 case 7:g_entities[owner.slot].health++;break;
 case 8:gscTestStopRequested=1;break;
 case 9:level.time++;break;
 case 10:gscTestItemInitialization^=1;break;
 case 11:strcpy(inputName,"xmodel/mutated_input");break;
 case 12:G_Cod1TurretFactoryBeforeFree(&owner);generation++;memset(g_entities+owner.slot,0,sizeof(gentity_t));g_entities[owner.slot].health=12345;break;
 case 15:g_cod1ScriptModelCacheEpoch++;break;
 case 16:g_cod1ScriptModelCacheRetired=1;break;
 case 17:GscModelRegistrationCancel();break;
 case 14:borrowedRef->slot=owner.slot+1;break;
 case 13:check(!G_Cod1TurretFactorySetModel(&owner,inputName,NULL,0),"nested owned setmodel refused");break;
 }
 if(mutation==12){instance=1;installed.epoch=owner.epoch;installed.slot=owner.slot;installed.generation=generation;installed.lease++;cod1DObjInstances[owner.slot]=(void*)1;}
 expectedBody=g_entities[owner.slot];expectedRow=gscFactoryTurrets[0];
}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*q){loads++;leafKind=2;callback();if(loadStatus>0){loaded=1;missingB=0;}return loadStatus;}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*q,cod1ModelResourceReference_t*out){
 leafKind=q->operation==COD1_MODEL_RESOURCE_VALIDATE?(gscFactoryTurrets[0].modelChanging?9:4):1;callback();*out=*q;
 if(q->operation==COD1_MODEL_RESOURCE_VALIDATE)return validateStatus;
 if((!loaded)||(missingB&&strstr(q->name,"other")))return COD1_PRECACHE_UNAVAILABLE;
 out->scene=77;out->serverId=100;out->slot=strstr(q->name,"other")?6:5;return queryStatus;
}
void trap_GetConfigstring(int index,char*out,int cap){leafKind=10;callback();if(index<CS_MODELS||index>=CS_MODELS+MAX_MODELS){fprintf(stderr,"invalid model CS");exit(2);}strncpy(out,registeredModels[index-CS_MODELS],cap-1);out[cap-1]=0;}
#include "model_find_production.inc"
int G_Cod1ScriptModelResolve(const char*name,const char**out){int i=strstr(name,"other")?4:3;resolves++;leafKind=3;callback();strcpy(stableNames[i],name);if(resolveStatus)strcpy(registeredModels[i],name);*out=stableNames[i];return resolveStatus?i:0;}

int trap_Cod1DObjBuild(const cod1DObjBuild_t*q,cod1DObjSummary_t*out){sharedEntity_t*e=NULL;int valid;
 builds++;events[eventN++]='B';check(gscFactoryTurrets[0].modelChanging&&g_entities[owner.slot].s.modelindex>0,"model prefix precedes build");
 if(CD_FactoryEligible(&q->key,&e)!=COD1_DOBJ_OK)return COD1_DOBJ_INVALID;
 cod1DObjBuildBusy=1;cod1DObjBuildCancelled=0;cod1DObjFactoryBuild=1;cod1DObjPendingKey=q->key;cod1DObjFactoryBody=*e;
 leafKind=5;callback();valid=CD_TransactionValid(&q->key,e,cod1DObjMutation);cod1DObjBuildBusy=0;cod1DObjFactoryBuild=0;
 if(!valid)return COD1_DOBJ_STALE;if(dobjFault==1)return COD1_DOBJ_UNAVAILABLE;
 instance=1;installed=q->key;strcpy(installedModel,q->models[0].model);cod1DObjInstances[q->key.slot]=(void*)1;
 memset(out,0,sizeof(*out));out->version=COD1_DOBJ_VERSION;out->bytes=sizeof(*out);out->topologySerial=20+builds;out->modelCount=1;out->boneCount=13;
 if(dobjFault==2)out->boneCount=128;if(dobjFault==3)((cod1DObjBuild_t*)q)->modelCount++;
 return COD1_DOBJ_OK;
}
int trap_Cod1DObjQuery(const cod1DObjQuery_t*q,cod1DObjQueryResult_t*out){
 queries++;leafKind=6;callback();if(dobjFault==4||!instance||!CS_KeyEqual(&installed,&q->key))return COD1_DOBJ_STALE;
 memset(out,0,sizeof(*out));out->version=COD1_DOBJ_QUERY_VERSION;out->bytes=sizeof(*out);out->topologySerial=q->topologySerial;out->modelCount=1;out->boneCount=13;out->boneIndex=-1;strcpy(out->model,installedModel);
 if(dobjFault==5)out->topologySerial++;if(dobjFault==6)strcpy(out->model,"xmodel/wrong");return COD1_DOBJ_OK;
}
int trap_Cod1DObjFree(const cod1DObjFree_t*q){frees++;events[eventN++]='F';leafKind=7;callback();if(freeStatus!=COD1_DOBJ_OK)return freeStatus;if(instance&&!CS_KeyEqual(&installed,&q->key))return COD1_DOBJ_STALE;instance=0;cod1DObjInstances[q->key.slot]=NULL;return COD1_DOBJ_OK;}
void trap_LinkEntity(gentity_t*e){GscEntityExecutionCertificate c;links++;events[eventN++]='L';check(e->r.linked&&!(e->r.svFlags&SVF_NOCLIENT)&&e->r.contents==0x200004,"link keeps native visibility/hull");check(!G_Cod1TurretFactoryThreadRead(&owner,&c),"prefix cannot grant a native thread");e->r.linkcount++;leafKind=8;callback();}
static int EntityValidate(void*u,const GscEntityRef*r){(void)u;return G_Cod1EntitySameAllocation(r);}
static void EntityError(char*e,size_t n,const char*s){GscTestError(e,n,s);}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){(void)r;}
static int EntityDiagnosticsEnabled(void){return 0;}
#include "entity_setmodel_production.inc"
static void reset(void){GscTurretFactoryRow*r;gentity_t*e;scope_fixture_reset();
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));memset(&gscTestItem,0,sizeof(gscTestItem));memset(&definition,0,sizeof(definition));memset(&level,0,sizeof(level));
 owner.epoch=1;owner.slot=MAX_CLIENTS;owner.generation=generation=2;revision=1;level.time=100;
 gscTestSession=(GscSession*)(uintptr_t)0x10000;gscTestId=7;gscTestItem.session=gscTestSession;gscTestItem.id=gscTestId;gscTestItem.epoch=4;gscTestItem.map_epoch=1;gscTestItem.incarnation=9;gscTestItem.registered[1]=gscTestItem.complete[1]=1;
 r=gscFactoryTurrets;r->present=r->committed=1;r->serial=8;r->program=11;r->session=gscTestSession;r->sessionId=gscTestId;r->owner=owner;r->registry=1;r->resource=&definition;r->definitionBytes=definition;r->itemEpoch=4;r->itemIncarnation=9;
 r->spawn.contents=0x200004;r->spawn.mins[0]=r->spawn.mins[1]=-32;r->spawn.maxs[0]=r->spawn.maxs[1]=32;r->spawn.maxs[2]=56;r->spawn.health=1;r->spawn.damage=2;
 e=g_entities+owner.slot;e->classname="misc_turret";e->s.number=owner.slot;memcpy(e->r.mins,r->spawn.mins,12);memcpy(e->r.maxs,r->spawn.maxs,12);e->r.contents=r->spawn.contents;e->r.linked=1;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->takedamage=1;e->health=1;e->damage=2;e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_INTERPOLATE;
 gscFactoryTurretBusy=gscFactoryTurretCancelled=0;gscTestStopRequested=gscTestCompleted=gscTestItemInitialization=0;
 gscTestItemInitialization=1;g_cod1ScriptModelCacheEpoch=1;g_cod1ScriptModelCacheRetired=0;
 memset(registeredModels,0,sizeof(registeredModels));memset(g_cod1ScriptModelPaths,0,sizeof(g_cod1ScriptModelPaths));strcpy(registeredModels[1],"xmodel/first");strcpy(registeredModels[2],"xmodel/second");
 step=injectStep=mutation=loaded=resolves=loads=replyFault=0;queryStatus=loadStatus=resolveStatus=validateStatus=1;loadStatus=5;strcpy(inputName,"xmodel/authored_control");stable[0]=0;
 memset(cod1DObjInstances,0,sizeof(cod1DObjInstances));memset(cod1SpatialActors,0,sizeof(cod1SpatialActors));sv.num_entities=MAX_CLIENTS+1;tableReady=1;cod1DObjEpoch=cod1SpatialEpoch=0;cod1DObjMutation=0;cod1DObjBuildBusy=cod1DObjBuildCancelled=cod1DObjFactoryBuild=0;instance=dobjFault=builds=frees=queries=0;memset(&installed,0,sizeof(installed));
 leafKind=injected=missingB=links=0;freeStatus=COD1_DOBJ_OK;eventN=0;memset(events,0,sizeof(events));memset(stableNames,0,sizeof(stableNames));installedModel[0]=0;
 expectedBody=*e;expectedRow=*r;check(GscTurretFactoryBody(r),"actual constructor phase body");
}

static int invoke(const char*name){GscEntityRef copy=owner;int ok;strcpy(inputName,name);borrowedRef=&copy;ok=EntitySetModel(NULL,&copy,inputName,NULL,0);borrowedRef=NULL;return ok;}
static void validModel(const char*name){int index=*name?(strstr(name,"other")?4:3):0;GscEntityExecutionCertificate c;
 check(invoke(name)==1,"actual setter success");check(GscTurretFactoryBody(gscFactoryTurrets),"stable body after link");check(g_entities[owner.slot].s.modelindex==index&&gscFactoryTurrets[0].dobj==(*name!=0),"model/topology publication");check(G_Cod1TurretFactoryThreadRead(&owner,&c)==1,"stable owner certificate resumes");check(!gscFactoryTurretBusy,"scope released");}
static void eventSequence(const char*want){events[eventN]=0;check(!strcmp(events,want),"source-qualified free/rebuild/link order");eventN=0;}
int main(void){int phase,kind;const int faults[]={1,3,4,5,6,7,8,9,10,12,13};
 reset();validModel("xmodel/authored_control");eventSequence("BL");cases++;
 validModel("xmodel/authored_control");eventSequence("FBL");cases++;
 validModel("xmodel/other");eventSequence("FBL");cases++;
 validModel("");eventSequence("FL");check(!instance&&!g_entities[owner.slot].model,"empty native clear");cases++;
 validModel("");eventSequence("L");cases++;
 reset();validModel("xmodel/authored_control");eventN=0;expectedBody=g_entities[owner.slot];expectedRow=gscFactoryTurrets[0];missingB=1;loadStatus=0;
 check(invoke("xmodel/other")==0&&!eventN&&instance&&!memcmp(&expectedBody,g_entities+owner.slot,sizeof(expectedBody))&&!memcmp(&expectedRow,gscFactoryTurrets,sizeof(expectedRow)),"lookup failure precedes publication/free");cases++;
 reset();validModel("xmodel/authored_control");eventN=0;freeStatus=COD1_DOBJ_UNAVAILABLE;check(!invoke("xmodel/other")&&instance&&g_entities[owner.slot].s.modelindex==4&&gscFactoryTurrets[0].broken&&gscFactoryTurrets[0].dobj,"old cleanup refusal preserves native field prefix and cleanup receipt");eventSequence("F");freeStatus=COD1_DOBJ_OK;injectStep=0;check(G_Cod1TurretFactoryBeforeFree(&owner)&&!instance,"failed old cleanup remains releasable");cases++;
 for(kind=1;kind<=6;kind++){reset();validModel("xmodel/authored_control");eventN=0;dobjFault=kind;check(!invoke("xmodel/other")&&g_entities[owner.slot].s.modelindex==4&&gscFactoryTurrets[0].broken&&!gscFactoryTurrets[0].dobj&&!instance,"late rebuild/readback refusal retains new field prefix without old/fake topology");cases++;}
 /* Each changed operation boundary preserves a callback's body mutation or
  * reused allocation. Expected body is sampled by that authored invalidator,
  * never derived from the production model implementation. */
 for(phase=1;phase<=9;phase++)for(kind=0;kind<(int)(sizeof(faults)/sizeof(faults[0]));kind++){
  reset();validModel("xmodel/authored_control");eventN=0;step=0;injectStep=phase;mutation=faults[kind];if(phase==2)missingB=1;
  check(invoke("xmodel/other")==0&&injected,"injected changed boundary refuses");check(!memcmp(g_entities+owner.slot,&expectedBody,sizeof(expectedBody)),"no body overwrite after callback/deletion/reuse");check(!gscFactoryTurretBusy,"failed scope released");
  if(mutation==12)check(instance&&installed.generation!=owner.generation,"new keyed occupant survives");cases++;
 }
 for(phase=1;phase<=8;phase+=3){reset();validModel("xmodel/authored_control");eventN=0;injectStep=phase;mutation=11;validModel("xmodel/other");check(!strcmp(g_entities[owner.slot].model,"xmodel/other"),"borrowed string mutation cannot change copied argument");cases++;}
 for(phase=5;phase<=8;phase+=(phase==5?2:1)){gentity_t foreign;reset();validModel("xmodel/authored_control");g_entities[owner.slot+1].health=777;foreign=g_entities[owner.slot+1];injectStep=phase;mutation=14;validModel("xmodel/other");check(!memcmp(g_entities+owner.slot+1,&foreign,sizeof(foreign)),"copied owner prevents borrowed-ref write to a different entity");cases++;}
 reset();instance=1;installed=GscTurretFactoryKey(gscFactoryTurrets);cod1DObjInstances[owner.slot]=(void*)1;check(!invoke("xmodel/other")&&instance&&!frees,"negative same-key build still owns no cancellation receipt");cases++;
 reset();validModel("xmodel/authored_control");check(G_Cod1TurretFactoryBeforeFree(&owner)&&!instance&&!gscFactoryTurrets[0].present,"accepted replacement topology releases on before-free");cases++;
 /* Late calls can reuse a registered resource, including a case alias, but
  * neither a missing CS name nor a missing resource opens initialization. */
 reset();validModel("xmodel/authored_control");gscTestItemInitialization=0;loads=resolves=0;validModel("xmodel/authored_control");check(!loads&&!resolves,"late repeat is lookup-only");cases++;
 check(invoke("XMODEL/AUTHORED_CONTROL")==1&&!strcmp(g_entities[owner.slot].model,"xmodel/authored_control")&&!loads&&!resolves,"native case alias uses canonical resource");cases++;
 expectedBody=g_entities[owner.slot];expectedRow=gscFactoryTurrets[0];eventN=0;check(!invoke("xmodel/other")&&!loads&&!resolves&&!eventN&&!memcmp(&expectedBody,g_entities+owner.slot,sizeof(expectedBody))&&!memcmp(&expectedRow,gscFactoryTurrets,sizeof(expectedRow)),"late missing name preserves old publication without loading");cases++;
 strcpy(registeredModels[4],"xmodel/other");missingB=1;check(!invoke("xmodel/other")&&!loads&&!resolves&&!eventN,"late registered resource miss cannot allocate");cases++;
 gscTestItemInitialization=1;check(!invoke("xmodel/other")&&!loads&&!resolves&&!eventN,"registered CS never repairs a missing resource by registration");cases++;
 validModel("");cases++;
 reset();gscTestItemInitialization=0;loaded=1;strcpy(registeredModels[4],"xmodel/other");check(!invoke("xmodel/other")&&!loads&&!resolves,"first gap hides later registration");cases++;
 for(kind=0;kind<(int)(sizeof(faults)/sizeof(faults[0]));kind++){reset();injectStep=10;mutation=faults[kind];check(!invoke("xmodel/authored_control")&&injected&&!builds&&!loads&&!resolves,"lookup callback cannot redirect registration ownership");check(!memcmp(g_entities+owner.slot,&expectedBody,sizeof(expectedBody)),"lookup callback body retained");cases++;}
 reset();injectStep=10;mutation=15;check(!invoke("xmodel/authored_control")&&!loads&&!resolves,"model cache epoch retired during lookup");cases++;
 reset();injectStep=10;mutation=16;check(!invoke("xmodel/authored_control")&&!loads&&!resolves,"model cache retired during lookup");cases++;

 {uint64_t token;int initial;GscModelRegistrationScope saved;
 reset();scope_setup();check(GscModelRegistrationBegin(),"current independent PREPARED map opens");
 saved=gscModelRegistration;check(!GscModelRegistrationBegin(),"nested begin refuses");
 check(GscModelRegistrationRead(&token,&initial)&&token&&initial,"prepared interval receipt");cases++;
 scope_running();gscTestItemInitialization=0;check(GscModelRegistrationRead(&token,&initial)&&initial,"independent permission ignores legacy flag");
 validModel("xmodel/authored_control");check(builds&&resolves&&loads,"actual setmodel uses independent initial permission");cases++;
 fixtureView.busy=0;check(GscModelRegistrationEnd()&&!gscModelRegistration.active,"synchronous end closes");
 check(!GscModelRegistrationCurrent(&saved,0)&&!GscModelRegistrationBegin(),"copied window cannot reopen same Session");cases++;
 loads=resolves=0;validModel("xmodel/authored_control");check(!loads&&!resolves,"late repeat remains lookup-only");cases++;
 check(!invoke("xmodel/other")&&!loads&&!resolves,"late miss cannot register");cases++;
 gscTestId++;gscMapItems.id=gscTestId;fixtureView.session_id=gscTestId;fixtureView.state=GSC_SESSION_PREPARED;fixtureView.active_threads=0;
 check(GscModelRegistrationBegin()&&gscModelRegistration.serial!=saved.serial&&!GscModelRegistrationCurrent(&saved,0),"new Session identity receives distinct serial");cases++;
 reset();scope_setup();check(GscModelRegistrationBegin(),"completed setup");scope_running();fixtureView.busy=0;fixtureView.state=GSC_SESSION_COMPLETED;check(GscModelRegistrationEnd()&&!gscModelRegistration.active,"completed synchronous main also closes");cases++;
 reset();scope_setup();check(GscModelRegistrationBegin(),"failed setup");scope_running();fixtureView.error[0]='x';fixtureView.busy=0;check(!GscModelRegistrationEnd()&&!gscModelRegistration.active,"failed start closes permission");cases++;
 for(kind=0;kind<28;kind++){
  reset();scope_setup();check(GscModelRegistrationBegin(),"fault setup");scope_running();saved=gscModelRegistration;
  switch(kind){
   case 0:gscTestSession=(GscSession*)(uintptr_t)0x20000;break;case 1:gscTestId++;break;case 2:owner.epoch++;break;
   case 3:level.time++;break;case 4:gscMapItems.selected=0;break;case 5:gscMapItems.ready=0;break;case 6:gscMapItems.constructing=1;break;
   case 7:gscMapItems.registry.registryRevision++;break;case 8:gscMapItems.registry.descriptorFingerprint++;break;case 9:gscMapItems.registry.metadataFingerprint++;break;
   case 10:gscTestStopRequested=1;break;case 11:gscTestCompleted=1;break;case 12:level.spawning=1;break;case 13:level.restarted=1;break;
   case 14:fixtureView.busy=0;break;case 15:fixtureView.origin_host_ms--;break;case 16:fixtureView.last_host_ms--;break;case 17:fixtureView.logical_ms=50;break;
   case 18:fixtureView.error[0]='x';break;case 19:fixtureView.has_runtime=0;break;case 20:moduleCurrent=0;break;case 21:mapCurrent=0;break;
   case 22:snapshotMutation=1;break;case 23:gscTestBusy=0;break;case 24:gscMapItems.id++;break;case 25:gscMapItems.epoch++;break;
   case 26:GscModelRegistrationCancel();break;case 27:fixtureView.state=GSC_SESSION_PREPARED;fixtureView.busy=0;fixtureView.active_threads=1;break;
  }
  check(!GscModelRegistrationCurrent(&saved,0),"changed map/Session/clock/resource identity refuses saved scope");cases++;
 }
 for(kind=0;kind<8;kind++){
  reset();scope_setup();switch(kind){case 0:level.spawning=1;break;case 1:gscTestBusy=0;break;case 2:gscTestStopRequested=1;break;case 3:gscMapItems.ready=0;break;case 4:fixtureView.busy=1;break;case 5:fixtureView.active_threads=1;break;case 6:gscModelRegistrationSerial=UINT64_MAX;break;case 7:moduleCurrent=0;break;}
  check(!GscModelRegistrationBegin()&&!gscModelRegistration.active,"invalid begin never leaves open registration");cases++;
 }
 for(phase=1;phase<=10;phase++){
  reset();validModel("xmodel/authored_control");eventN=0;scope_setup();check(GscModelRegistrationBegin(),"setmodel cancellation setup");scope_running();gscTestItemInitialization=0;injectStep=phase;mutation=17;if(phase==2)missingB=1;
  check(!invoke("xmodel/other")&&injected&&!gscFactoryTurretBusy,"actual setmodel fences independent scope cancellation at external boundary");
  check(!memcmp(g_entities+owner.slot,&expectedBody,sizeof(expectedBody)),"cancellation cannot overwrite callback body");cases++;
 }
 reset();scope_setup();check(GscModelRegistrationBegin(),"private buffer setup");scope_running();saved=gscModelRegistration;
 check(!G_Cod1TurretFactorySetModel(&owner,"xmodel/other",(char*)&gscModelRegistration,sizeof(gscModelRegistration))&&!memcmp(&saved,&gscModelRegistration,sizeof(saved)),"diagnostic output cannot overwrite registration authority");cases++;
 }

 printf("FACTORY_MODEL_LIFECYCLE_RESULT cases=%d passed genuine_GAME=0 current_pose=0 native_prefix=1\n",cases);return 0;
}

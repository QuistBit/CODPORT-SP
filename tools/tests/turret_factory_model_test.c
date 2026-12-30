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
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int GscTurretPrecachePrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int GscTestItemCurrent(const GscTestItemScene*s){return !memcmp(s,&gscTestItem,sizeof(*s))&&!s->failed;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot==owner.slot&&r->epoch==owner.epoch&&r->generation==generation;}
unsigned CW_RegistryRevision(void){return revision;}
const cwDef_t*CW_Get(int i){return i==0?&definition:NULL;}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static void GscTestError(char*e,size_t n,const char*s){if(e&&n)snprintf(e,n,"%s",s);}
int G_Cod1ScriptModelResolve(const char*,const char**);
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
#include "factory_prefix_production.inc"
static uint64_t gscSoundEpoch=1;static char gscSoundIndices[256][128];
uint64_t G_Cod1EntityMapEpoch(void){return owner.epoch;}
#include "factory_frames_production.inc"
static int current(void*u){(void)u;return 1;}
static gentity_t expectedBody;static GscTurretFactoryRow expectedRow;
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"FAIL case=%d step=%d %s\n",cases,step,what);exit(1);}}
static void callback(void){
 step++;
 if(step!=injectStep)return;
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
 case 13:check(!G_Cod1TurretFactorySetModel(&owner,inputName,NULL,0),"nested owned setmodel refused");break;
 }
 expectedBody=g_entities[owner.slot];expectedRow=gscFactoryTurrets[0];
}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*q){check(q->version==COD1_PRECACHE_VERSION&&q->bytes==sizeof(*q),"real precache request");loads++;callback();if(loadStatus>0)loaded=1;return loadStatus;}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*q,cod1ModelResourceReference_t*out){
 callback();*out=*q;
 if(q->operation==COD1_MODEL_RESOURCE_VALIDATE){if(replyFault==6)out->scene++;if(replyFault==7){((cod1ModelResourceReference_t*)q)->scene++;out->scene++;}return validateStatus;}
 check(q->operation==COD1_MODEL_RESOURCE_QUERY,"typed query");
 if(!loaded)return COD1_PRECACHE_UNAVAILABLE;
 out->scene=77;out->serverId=100;out->slot=5;
 if(replyFault==1)out->slot=6;
 if(replyFault==2)strcpy(out->name,"xmodel/other");
 if(replyFault==3)out->scene=0;
 if(replyFault==4)out->version++;
 if(replyFault==5)out->reserved=1;
 return queryStatus;
}
int G_Cod1ScriptModelResolve(const char*name,const char**out){resolves++;callback();strcpy(stable,resolveStatus==2?"xmodel/other":name);*out=stable;return resolveStatus?3:0;}
static int EntityValidate(void*u,const GscEntityRef*r){(void)u;return G_Cod1EntitySameAllocation(r);}
static void EntityError(char*e,size_t n,const char*s){GscTestError(e,n,s);}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){(void)r;}
static int EntityDiagnosticsEnabled(void){return 0;}
#include "entity_setmodel_production.inc"
static void reset(void){GscTurretFactoryRow*r;gentity_t*e;
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));memset(&gscTestItem,0,sizeof(gscTestItem));memset(&definition,0,sizeof(definition));memset(&level,0,sizeof(level));
 owner.epoch=1;owner.slot=64;owner.generation=generation=2;revision=1;level.time=100;
 gscTestSession=(GscSession*)(uintptr_t)0x10000;gscTestId=7;gscTestItem.session=gscTestSession;gscTestItem.id=gscTestId;gscTestItem.epoch=4;gscTestItem.map_epoch=1;gscTestItem.incarnation=9;gscTestItem.registered[1]=gscTestItem.complete[1]=1;
 r=gscFactoryTurrets;r->present=r->committed=1;r->serial=8;r->program=11;r->session=gscTestSession;r->sessionId=gscTestId;r->owner=owner;r->registry=1;r->resource=&definition;r->definitionBytes=definition;r->itemEpoch=4;r->itemIncarnation=9;
 r->spawn.contents=0x2080;r->spawn.health=1;r->spawn.damage=2;
 e=g_entities+owner.slot;e->classname="misc_turret";e->r.contents=r->spawn.contents;e->r.linked=1;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->takedamage=1;e->health=1;e->damage=2;e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_INTERPOLATE;
 gscFactoryTurretBusy=gscFactoryTurretCancelled=0;gscTestStopRequested=gscTestCompleted=gscTestItemInitialization=0;
 step=injectStep=mutation=loaded=resolves=loads=replyFault=0;queryStatus=loadStatus=resolveStatus=validateStatus=1;loadStatus=5;strcpy(inputName,"xmodel/authored_control");stable[0]=0;
 expectedBody=*e;expectedRow=*r;check(GscTurretFactoryBody(r),"actual constructor phase body");
}
static void success(void){check(EntitySetModel(NULL,&owner,inputName,NULL,0)==1,"actual entry success");check(GscTurretFactoryBody(gscFactoryTurrets),"registered phase body");check(gscFactoryTurrets[0].modelResource.scene==77&&gscFactoryTurrets[0].modelResource.slot==5,"resource receipt");check(g_entities[owner.slot].s.modelindex==3&&!strcmp(g_entities[owner.slot].model,"xmodel/authored_control"),"real model fields");check(!gscFactoryTurretBusy,"busy released");cases++;}
static void refused(void){char error[160]={0};check(EntitySetModel(NULL,&owner,inputName,error,sizeof(error))==0,"actual entry refusal");check(!memcmp(g_entities+owner.slot,&expectedBody,sizeof(expectedBody)),"no partial/reused body publication");check(!memcmp(gscFactoryTurrets,&expectedRow,sizeof(expectedRow)),"no partial/reused row publication");check(!gscFactoryTurretBusy,"busy released");cases++;}
int main(void){int at,kind;
 reset();success();check(loads==1&&resolves==1,"load then publish");
 reset();loaded=1;success();check(!loads,"reuse real bank reference");
 reset();success();step=0;success();check(loads==1,"repeat registered phase");
 reset();success();expectedRow=gscFactoryTurrets[0];expectedBody=g_entities[owner.slot];resolveStatus=0;refused();
 reset();gscFactoryTurrets[0].due=100;gscFactoryTurrets[0].handler=13;check(GscTurretFactoryFrames(100,current,NULL)==1&&gscFactoryTurrets[0].due==150&&gscFactoryTurrets[0].handler==12,"actual no-model firstthink retained");cases++;
 reset();success();gscFactoryTurrets[0].due=100;gscFactoryTurrets[0].handler=13;check(GscTurretFactoryFrames(100,current,NULL)==0&&gscFactoryTurrets[0].due==100&&gscFactoryTurrets[0].handler==13,"registered model cannot skip actual tags or advance schedule");cases++;
 reset();loadStatus=0;refused();
 reset();queryStatus=0;refused();
 reset();resolveStatus=0;refused();
 reset();resolveStatus=2;refused();
 reset();validateStatus=0;refused();
 for(kind=1;kind<=7;kind++){reset();replyFault=kind;refused();}
 /* Each real external boundary must retain the exact allocation, row,
  * Session/item/weapon/time receipt and prior entity body. */
 for(at=1;at<=5;at++)for(kind=1;kind<=13;kind++){reset();injectStep=at;mutation=kind;if(kind==11)success();else refused();}
 reset();owner.generation++;check(EntitySetModel(NULL,&owner,inputName,NULL,0)==0&&!step,"stale entry refuses before lookup");cases++;
 reset();gscFactoryTurrets[0].committed=0;expectedRow=gscFactoryTurrets[0];refused();check(!step,"pending reservation cannot setmodel");
 reset();check(G_Cod1TurretFactorySetModel(&gscFactoryTurrets[0].owner,inputName,NULL,0)==0&&!step,"private reference refused");cases++;
 reset();memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));check(EntitySetModel(NULL,&owner,inputName,NULL,0)==0&&!resolves,"unowned turret cannot impersonate script_model");cases++;
 reset();memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));g_entities[owner.slot].classname="script_model";g_entities[owner.slot].r.contents=0;g_entities[owner.slot].s.density=COD1_SCRIPT_MODEL_NET_MARKER;check(EntitySetModel(NULL,&owner,inputName,NULL,0)==1&&!loads&&resolves==1,"ordinary script_model path unchanged");cases++;
 printf("TURRET_MODEL_RESULT cases=%d passed genuine_GAME=0 topology_pose=0\n",cases);return 0;
}

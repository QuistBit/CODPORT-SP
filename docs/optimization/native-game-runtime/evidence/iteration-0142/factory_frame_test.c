/* Actual GAME constructor/finish/frame + real shared item producer/owner.
 * Metadata, allocation, resources, link and Session providers are authored.
 * Separate model/DObj/pose implementation is not claimed or replaced. */
#include "g_local.h"
#include "cod1_gsc/gsc_session.h"
#include "cod1_gsc/gsc_session_clock_r50.h"
#include "g_cod1_weapon_registration.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_campaign_config47.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
level_locals_t level;vmCvar_t g_gametype;gentity_t g_entities[MAX_GENTITIES];static gitem_t placedItem;
static unsigned slotGeneration[MAX_GENTITIES];
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){memset(out,0,sizeof(*out));out->epoch=17;out->slot=(unsigned)(e-g_entities);out->generation=slotGeneration[out->slot];return e->inuse;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==17&&r->slot<MAX_GENTITIES&&r->generation==slotGeneration[r->slot]&&g_entities[r->slot].inuse;}
void Q_strncpyz(char*d,const char*s,int n){snprintf(d,n,"%s",s);}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
static GscSession*gscTestSession;static uint64_t gscTestId,gscTestMapEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted,gscTestEntityMode,gscTestItemBusy;
static int mapCurrent,moduleCurrent,metadataCurrent,projectCalls,currentCalls,cases,entityOwnerReads;
static GscSessionSnapshot view;
#include "item_scene.inc"
static GscTestItemScene gscTestItem;
static int gscTestItemInitialization;
static cwDef_t weapon;static int profileReads;
static unsigned fixtureRevision=7;
static unsigned resourceScene=77;static char bank[256][MAX_QPATH];
#include "g_cod1_item_registration_owner.inc"
#include "item_transaction.inc"
static void GscTestError(char*,size_t,const char*);
static int ownerFault,resourceFault,resourceCalls,observedPrefix;
static char markerCS[MAX_STRING_CHARS],modelCS[MAX_MODELS][MAX_QPATH];
static void owner_callback(void);
static void boundary(int);
static void factory_inject(int);
static int GscConfigInteger47(unsigned key){profileReads++;return key==C1CP47_F_MODE?43:key==C1CP47_K_SAVE?0:1;}
int trap_Cvar_VariableIntegerValue(const char*n){(void)n;return 2;}
void trap_GetConfigstring(int slot,char*out,int cap){const char*s=slot==CS_COD1_ITEM_PRECACHE?markerCS:modelCS[slot-CS_MODELS];snprintf(out,cap,"%s",s);}
void trap_SetConfigstring(int slot,const char*s){if(slot==CS_COD1_ITEM_PRECACHE)snprintf(markerCS,sizeof(markerCS),"%s",s);else snprintf(modelCS[slot-CS_MODELS],MAX_QPATH,"%s",s);}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*q){int i;resourceCalls++;boundary(3);observedPrefix=(gscTestItem.registered[68]&&!gscTestItem.complete[68])||(gscTestItem.registered[1]&&!gscTestItem.complete[1]);if(resourceFault)return 0;for(i=1;i<256;i++){if(!bank[i][0])strcpy(bank[i],q->name);if(!strcmp(bank[i],q->name))return i+7;}return 0;}
int trap_Cod1FindModelConfigstringR50(const char*name){int i;for(i=1;i<MAX_MODELS&&modelCS[i][0];i++)if(!strcmp(name,modelCS[i]))return i;return 0;}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*q,cod1ModelResourceReference_t*out){int i;for(i=1;i<256&&bank[i][0];i++)if(!strcmp(bank[i],q->name)){*out=*q;if(q->operation==COD1_MODEL_RESOURCE_VALIDATE)return q->scene==resourceScene&&q->slot==(unsigned)(i+7);out->scene=resourceScene;out->serverId=100;out->slot=i+7;return 1;}return COD1_PRECACHE_UNAVAILABLE;}

int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static const char*fieldNames[]={"worldModel","projectileModel","leftArc","rightArc","topArc","bottomArc","convergenceTime","maxRange","accuracy","damage","weaponClass","weaponType","stance","script","loopFireSound","stopFireSound"};
int CW_FieldIndex(const char*s){unsigned i;for(i=0;i<sizeof(fieldNames)/sizeof(fieldNames[0]);i++)if(!strcmp(fieldNames[i],s))return (int)i;return -1;}
double CW_Number(const cwDef_t*d,const char*k){int i=CW_FieldIndex(k);return i>=0?d->number[i]:0;}
int CW_Count(void){return 1;}
const cwDef_t*CW_Get(int n){return n==0?&weapon:NULL;}
const char*CW_String(const cwDef_t*d,const char*k){int i=CW_FieldIndex(k);if(!strcmp(k,"radiantName"))return "weapon_authored_weapon";return i>=0&&d->value[i]?d->value[i]:"";}
unsigned CW_RegistryRevision(void){return fixtureRevision;}
uint64_t G_Cod1EntityMapEpoch(void){return mapCurrent?17:18;}
static int G_Cod1MapEntities(void){return mapCurrent;}
static int GscVehicleMapCurrent(uint64_t e){return mapCurrent&&e==17;}
static int GscTestModuleReadCurrent(void){return moduleCurrent;}
#ifdef C1_FACTORY_REAL_SESSION
static GscSession*realSession;
static int FactorySessionSnapshot(const GscSession*s,GscSessionSnapshot*out){if(s==realSession)return gsc_session_snapshot(s,out);if(s!=gscTestSession)return 0;*out=view;return 1;}
static GscSessionClockR50 FactorySessionClock(const GscSession*s,uint64_t id){GscSessionClockR50 c={0};if(s==realSession)return gsc_session_clock_r50(s,id);if(s==gscTestSession&&id==view.session_id){c.valid=1;c.state=view.state;c.logical_ms=view.logical_ms;}return c;}
#define gsc_session_snapshot FactorySessionSnapshot
#define gsc_session_clock_r50 FactorySessionClock
#else
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){if(s!=gscTestSession)return 0;*out=view;return 1;}
GscSessionClockR50 gsc_session_clock_r50(const GscSession*s,uint64_t id){GscSessionClockR50 c={0};if(s==gscTestSession&&id==view.session_id){c.valid=1;c.state=view.state;c.logical_ms=view.logical_ms;}return c;}
int gsc_session_notify_entity(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*name,int*woken,char*error,size_t cap){(void)s;(void)id;(void)owner;(void)name;if(woken)*woken=0;if(error&&cap)snprintf(error,cap,"authored Session event service unavailable");return 0;}
#endif
#include "map_owner.inc"
#include "registration_state.inc"
#include "item_identity.inc"
static int ProbeCARCurrent(const cod1AmmoRegistryReceipt_t*r){entityOwnerReads++;owner_callback();return metadataCurrent&&r->registryRevision==7;}
#define CAR_Current ProbeCARCurrent
#include "map_storage.inc"
static int gscVehicleFramesSelected;
static uint64_t gscSoundEpoch;static char gscSoundIndices[256][128];static unsigned gscSoundRandom;
#include "g_cod1_map_sound_registry.inc"
#include "map_binding.inc"
#undef CAR_Current
static unsigned char mapSaved[sizeof(gscMapItems)];
static void owner_callback(void){int fault=ownerFault;ownerFault=0;if(fault>=100){factory_inject(fault-100);return;}switch(fault){case 1:GscItemMapBindingCancel();break;case 2:weaponRegistrationGuard.cancelled=1;break;case 3:gscTestItem.operation_id++;break;case 4:gscTestEntityMode=0;break;case 5:level.time++;break;case 6:(void)GscItemMapBindingAdopt();break;case 7:memcpy(mapSaved,&gscMapItems,sizeof(gscMapItems));GscMapItemReset();memcpy(&gscMapItems,mapSaved,sizeof(gscMapItems));break;}}
static int WeaponRegistrationPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}

static void GscTestError(char*out,size_t n,const char*s){if(out&&n)snprintf(out,n,"%s",s);}
#define CAR_Current ProbeCARCurrent
#include "registration_admission.inc"
#undef CAR_Current
static cod1AmmoRegistryReceipt_t input;
static cod1WeaponRegistrationReceipt_t output,before;
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,why);exit(1);}}
static int current(void*u){(void)u;currentCalls++;return 1;}
static int scriptOnNextReset;
static void fixture_weapon_metadata(void){unsigned i;static const double values[]={45,45,45,45,.3,1000,.8,25};static const char*text[]={"45","45","45","45","0.3","1000","0.8","25"};for(i=2;i<=9;i++){weapon.value[i]=text[i-2];weapon.number[i]=values[i-2];}weapon.value[10]="turret";weapon.value[11]="bullet";weapon.value[12]="stand";weapon.value[13]=scriptOnNextReset?"authored_script":"";scriptOnNextReset=0;weapon.value[14]="loop_authored";weapon.value[15]="stop_authored";}
static void reset(void){unsigned k;gscVehicleFramesSelected=0;gscSoundEpoch=0;memset(gscSoundIndices,0,sizeof(gscSoundIndices));fixtureRevision=7;for(k=0;k<MAX_GENTITIES;k++)slotGeneration[k]=3;
 memset(&weapon,0,sizeof(weapon));strcpy(weapon.name,"authored_weapon");weapon.hash=1;weapon.value[0]="xmodel/authored_weapon";fixture_weapon_metadata();memset(bank,0,sizeof(bank));resourceScene=77;profileReads=0;
 memset(&gscItemMapBinding,0,sizeof(gscItemMapBinding));gscItemMapBindingSerial=0;gscItemMapBindingBusy=gscItemMapBindingCancelled=0;gscTestItemInitialization=0;ownerFault=resourceFault=resourceCalls=observedPrefix=0;markerCS[0]=0;memset(modelCS,0,sizeof(modelCS));
 memset(&level,0,sizeof(level));memset(&gscMapItems,0,sizeof(gscMapItems));memset(&gscTestItem,0,sizeof(gscTestItem));memset(&view,0,sizeof(view));
 memset(&weaponRegistrationGuard,0,sizeof(weaponRegistrationGuard));weaponRegistrationSerial=0;
 memset(&input,0,sizeof(input));input.registryRevision=7;input.descriptorFingerprint=CI_Fingerprint();input.weaponCount=1;input.weapons[1].cwIndex=0;strcpy(input.weapons[1].name,"authored_weapon");weaponRegistrationRegistry=input;
 gscTestSession=(GscSession*)(uintptr_t)0x10000;gscTestId=9;gscTestMapEpoch=17;gscTestBusy=mapCurrent=moduleCurrent=metadataCurrent=1;
 gscTestStopRequested=gscTestCompleted=gscTestItemBusy=projectCalls=currentCalls=0;gscTestEntityMode=43;level.time=900;g_gametype.integer=GT_SINGLE_PLAYER;
 view.session_id=9;view.has_runtime=1;view.state=GSC_SESSION_RUNNING;view.busy=1;view.origin_host_ms=view.last_host_ms=900;view.logical_ms=0;
 gscMapItems.selected=gscMapItems.ready=1;gscMapItems.session=gscTestSession;gscMapItems.id=9;gscMapItems.epoch=17;gscMapItems.registry=input;
 gscTestItem.session=gscTestSession;gscTestItem.id=9;gscTestItem.map_epoch=17;gscTestItem.epoch=((uint64_t)2<<32)|1;gscTestItem.incarnation=1;
 gscTestItem.module_id=2;gscTestItem.module_ready=gscTestItem.owned=1;gscTestItem.fingerprint=input.descriptorFingerprint;gscTestItem.registry_revision=7;gscTestItem.mode=43;gscTestItem.operation_id=3;
 memset(&output,0xa5,sizeof(output));before=output;
}
static void unused_reader_refused(const char*why){char error[128]={0};
 check(!G_Cod1ReadWeaponRegistration(&input,1,&output,error,sizeof(error),current,NULL),why);
 check(!projectCalls&&!currentCalls&&!memcmp(&output,&before,sizeof(output))&&!weaponRegistrationGuard.active&&error[0],"admission refuses before projection/callback/public output");cases++;
}

static void initialized(void){char error[128]={0};
 reset();view.state=GSC_SESSION_PREPARED;view.busy=0;GscTestItemReset();
 check(GscTestItemBegin(error,sizeof(error)),"actual empty journal initializer");
}
static void bound(void){initialized();check(GscItemMapBindingAdopt(),"actual map binding adoption");}
static void running(void){if(gscTestItem.owner_kind==C1_ITEM_OWNER_MAP)check(GscItemMapStartupEnterVm(gscTestItem.owner_serial),"actual VM phase entry");view.state=GSC_SESSION_RUNNING;view.busy=1;gscTestItemInitialization=1;}
static int publish(void){GscPrecacheItemEvent event={0};char error[128]={0};strcpy(event.name,"item_health");event.operation_id=gscTestItem.operation_id+1;return GscTestItemPublish(NULL,gscTestId,0,&event,error,sizeof(error));}
static int publish_name(const char*name){GscPrecacheItemEvent event={0};char error[128]={0};strcpy(event.name,name);event.operation_id=gscTestItem.operation_id+1;return GscTestItemPublish(NULL,gscTestId,0,&event,error,sizeof(error));}
static void map_vm(void){bound();running();gscTestEntityMode=0;gscTestItemInitialization=0;profileReads=0;}


#include "bg_cod1_vehicle14.h"
#include "g_cod1_script_sound_core.h"
static int cwCount=1;
#define cwDefs (&weapon)
#include "weapon_find.inc"
#undef cwDefs

static int allocations,freed,links,freeDObjCalls,stringCount,injectStage,injectKind,injected,frameMode,frameCalls;
static GscTurretSpawnRequest request;static GscTurretSpawnTicket ticket;
static char error[128],strings[16][128];
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,g_entities,sizeof(g_entities))||C1V14_Overlap(p,n,&level,sizeof(level))||C1V14_Overlap(p,n,gscSoundIndices,sizeof(gscSoundIndices));}
void QDECL G_DPrintf(const char*fmt,...){(void)fmt;}
qboolean G_EntitiesFree(void){return qtrue;}
gentity_t*G_Spawn(void){int i;for(i=MAX_CLIENTS;i<MAX_CLIENTS+4;i++)if(!g_entities[i].inuse){gentity_t*e=g_entities+i;memset(e,0,sizeof(*e));e->inuse=1;e->s.number=i;if(level.num_entities<=i)level.num_entities=i+1;allocations++;boundary(1);return e;}fprintf(stderr,"fixture allocation exhausted\n");exit(2);}
void*G_Alloc(int n){check(n>0&&n<=128&&stringCount<16,"bounded authored string arena");return strings[stringCount++];}
#include "entity_helpers.inc"
static int fixtureDObjFree;
int trap_Cod1DObjFree(const cod1DObjFree_t*q){freeDObjCalls++;if(fixtureDObjFree){check(q->version==COD1_DOBJ_VERSION&&q->bytes==sizeof(*q)&&q->key.epoch==17&&q->key.slot==MAX_CLIENTS&&q->key.lease,"authored exact resource free leaf");return COD1_DOBJ_OK;}return COD1_DOBJ_UNAVAILABLE;}
#include "g_cod1_turret_precache.inc"
static int fixtureDrops,fixtureFatal,fixtureDonor;
static void GscTestDrop(void){fixtureDrops++;gscTestSession=NULL;gscTestId=0;}
#include "enter_leave_production.inc"

static int nativeEntityFault,nativeEntityPublishes,nativeEntityRetires;
static c1neRequest_t nativeEntityLast;
static void native_entity_after(void);
int trap_Cod1NativeSoundIndex(const c1nsRequest_t*q){return C1NS_Valid(q);}
int trap_Cod1NativeSoundEntity(const c1neRequest_t*q){check(C1NE_Valid(q),"actual request layout/key");nativeEntityLast=*q;if(q->operation==C1NE_RETIRE){nativeEntityRetires++;return nativeEntityFault==7?0:C1NE_STALE;}nativeEntityPublishes++;if(nativeEntityFault==1)return 0;native_entity_after();return C1NE_OK;}
#include "factory_production.inc"
static void native_entity_after(void){if(nativeEntityFault==2)gscTestId++;if(nativeEntityFault==3)slotGeneration[MAX_CLIENTS]++;if(nativeEntityFault==4)g_entities[MAX_CLIENTS].health++;if(nativeEntityFault==5)gscTestItem.owner_serial++;if(nativeEntityFault==6)gscFactoryTurrets[0].serial++;}

void G_FreeEntity(gentity_t*e){GscEntityRef r;check(G_Cod1EntityCapture(e,&r)&&G_Cod1TurretFactoryBeforeFree(&r),"owned free goes through actual before-free hook");memset(e,0,sizeof(*e));slotGeneration[r.slot]++;freed++;}
void trap_LinkEntity(gentity_t*e){e->r.linked=1;e->r.linkcount++;links++;boundary(4);}
static GscTurretFactoryRow afterRow;static gentity_t afterBody;static GscTurretSpawnRequest afterRequest;
static void factory_inject(int kind){GscTurretFactoryRow*r=gscFactoryTurrets;uint64_t token=gscTestItem.owner_serial;injected=1;
 switch(kind){
 case 1:r->serial++;break;case 2:r->controls[0]=7;break;case 3:g_entities[MAX_CLIENTS].health++;break;
 case 4:slotGeneration[MAX_CLIENTS]++;g_entities[MAX_CLIENTS].health=777;break;
 case 5:GscItemMapBindingCancel();break;case 6:gscTestId++;break;case 7:level.time++;break;
 case 8:fixtureRevision++;break;case 9:request.origin[0]=99;break;
 case 10:view.busy=0;check(GscItemMapStartupHost(token),"real VM-to-HOST callback transition");break;
 case 11:gscTestStopRequested=1;break;
 case 12:(void)GscTurretFactoryFrames(level.time,NULL,NULL);break;
 case 13:r->itemOwnerSerial++;break;
 case 14:strcpy(gscSoundIndices[200],"changed_sound");break;
 case 15:view.logical_ms++;break;
 case 16:gscFactoryTurrets[1].controls[0]=9;break;
 }
 afterRow=*r;afterBody=g_entities[MAX_CLIENTS];afterRequest=request;
}
static void boundary(int stage){if(!injected&&injectStage==stage)factory_inject(injectKind);}
static int poseOwnerCalls;
static int current(void*u); /* shared fixture's reader current is not used */
static int factory_current(void*u){int partial=gscFactoryTurrets[0].present&&!gscFactoryTurrets[0].registry;(void)u;poseOwnerCalls++;
 if(frameMode){frameCalls++;if(!injected&&(injectStage==8||(injectStage==10&&frameCalls==2)))factory_inject(injectKind);else if(!injected&&(injectStage==9||(injectStage==11&&frameCalls==2)))ownerFault=100+injectKind;return 1;}
 if(partial&&!injected&&injectStage==2)factory_inject(injectKind);
 else if(partial&&!injected&&injectStage==7)ownerFault=100+injectKind;
 return 1;
}
static void setup(int legacy){
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));
 if(legacy){initialized();gscMapItems.selected=0;running();}else map_vm();
 gscFactoryTurretBusy=gscFactoryTurretCancelled=0;gscFactoryTurretSerial=0;gscSoundEpoch=17;memset(gscSoundIndices,0,sizeof(gscSoundIndices));
 allocations=freed=links=freeDObjCalls=stringCount=injectStage=injectKind=injected=frameMode=frameCalls=0;memset(strings,0,sizeof(strings));level.num_entities=MAX_CLIENTS;
 memset(&request,0,sizeof(request));strcpy(request.classname,"misc_turret");strcpy(request.weapon,"authored_weapon");request.program=11;request.precache_operation=gscTestItem.operation_id+1;request.origin[0]=1;request.origin[1]=2;request.origin[2]=3;request.now_ms=0;memset(&ticket,0,sizeof(ticket));memset(error,0,sizeof(error));
 afterRow=gscFactoryTurrets[0];afterBody=g_entities[MAX_CLIENTS];afterRequest=request;
}
static int prepare(void){return GscTurretFactoryPrepare(NULL,&request,&ticket,error,sizeof(error),factory_current,NULL);}
static int finish(int commit){return GscTurretFactoryFinish(NULL,&ticket,commit,error,sizeof(error),factory_current,NULL);}
static void cancel(void){check(ticket.operation&&finish(0)&&!gscFactoryTurrets[0].present,"actual partial ticket cancels exact row");}
static void accepted(void){check(prepare()&&ticket.operation&&allocations==1&&gscTestItem.complete[1]&&links==1&&GscTurretFactoryBody(gscFactoryTurrets),"whole actual constructor succeeds with shared map owner");check(finish(1)&&gscFactoryTurrets[0].committed,"actual native ticket commits");}
static void preserved(void){check(!memcmp(gscFactoryTurrets,&afterRow,sizeof(afterRow))&&!memcmp(g_entities+MAX_CLIENTS,&afterBody,sizeof(afterBody))&&!memcmp(&request,&afterRequest,sizeof(request)),"failure retains callback row/entity/request mutation");}
static void closed(int now){uint64_t token=gscTestItem.owner_serial;view.busy=0;check(GscItemMapStartupHost(token)&&GscItemMapStartupClose(token,1),"real item startup closes");level.time=view.last_host_ms=now;view.logical_ms=now-900;request.now_ms=(int)view.logical_ms;}

static int poseMode,poseCalls,poseLastOwner,poseTotal,firstThinkMode;
static C1TI14Plan posePlan,poseBefore;
int trap_Cod1DObjPose(const cod1DObjPoseRequest_t*q,cod1DObjPoseResult_t*out){
 GscTurretFactoryRow*r=gscFactoryTurrets;int second=poseCalls!=0;uint32_t nan=0x7fc00000;
 poseCalls++;poseTotal++;poseLastOwner=poseOwnerCalls;
 if(firstThinkMode)check(r->handler==12&&r->due==1050,"scheduling prefix precedes even missing pose tags");
 check(q->query.version==COD1_DOBJ_POSE_QUERY_VERSION&&q->query.bytes==sizeof(*q)&&q->query.phase==COD1_DOBJ_QUERY_POSE&&q->target==level.time,"actual physical frame target and v2 transport");
 check(q->query.key.epoch==r->owner.epoch&&q->query.key.slot==r->owner.slot&&q->query.key.generation==r->owner.generation&&q->query.key.lease==r->serial&&q->query.topologySerial==r->topology.topologySerial&&!memcmp(q->controls,r->controls,12),"actual allocation/key/topology/control source");
 check(!strcmp(q->query.tag,second?"tag_butt":"tag_aim"),"original tag order");
 memset(out,0,sizeof(*out));out->version=COD1_DOBJ_POSE_QUERY_VERSION;out->bytes=sizeof(*out);out->topologySerial=q->query.topologySerial;out->context=7;out->serial=9;out->invocation=11;out->target=q->target;out->boneIndex=second?2:1;out->hasMatrix=1;
 out->matrix[0]=out->matrix[5]=out->matrix[10]=1;out->matrix[12]=1;out->matrix[13]=second?6:2;out->matrix[14]=3;
 if(poseMode>=100){factory_inject(poseMode-100);return COD1_DOBJ_OK;}
 switch(poseMode){
 case 1:case 2:if(poseMode==1||second){out->boneIndex=-1;out->hasMatrix=0;memset(out->matrix,0,64);}break;
 case 3:return COD1_DOBJ_UNAVAILABLE;
 case 4:((cod1DObjPoseRequest_t*)q)->controls[0]++;break;
 case 5:out->version++;break;case 6:out->bytes--;break;
 case 7:out->topologySerial++;break;case 8:out->context=0;break;
 case 9:out->serial=0;break;case 10:out->invocation=0;break;
 case 11:out->target++;break;case 12:out->boneIndex=-2;break;
 case 13:out->boneIndex=4;break;case 14:out->hasMatrix=2;break;
 case 15:memcpy(out->matrix+12,&nan,4);break;
 case 16:out->boneIndex=-1;out->hasMatrix=0;break;
 case 17:memcpy(out->matrix+4,&nan,4);break;
 case 18:if(second)out->serial++;break;
 case 19:if(second)out->context++;break;
 case 20:if(second)out->invocation++;break;
 case 22:check(GscTurretFactoryFrameFence(level.time,factory_current,NULL),"nested same-state frame fence refreshes scratch");break;
 }
 return COD1_DOBJ_OK;
}
static void pose_setup(int mode){GscTurretFactoryRow*r;gentity_t*e;
 setup(0);accepted();closed(1000);r=gscFactoryTurrets;e=g_entities+r->owner.slot;
 r->modelIndex=1;strcpy(r->model,"xmodel/authored_weapon");r->modelPath=r->model;e->model=r->model;e->s.modelindex=1;
 r->modelResource.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;r->modelResource.bytes=sizeof(r->modelResource);r->modelResource.operation=COD1_MODEL_RESOURCE_QUERY;r->modelResource.scene=77;r->modelResource.slot=1;strcpy(r->modelResource.name,r->model);
 r->dobj=1;r->topology.version=COD1_DOBJ_VERSION;r->topology.bytes=sizeof(r->topology);r->topology.topologySerial=123;r->topology.modelCount=1;r->topology.boneCount=4;
 check(GscTurretFactoryBody(r),"authored completed model/DObj phase with real row/allocation/journal owner");
 frameMode=1;gscFactoryTurretBusy=1;poseMode=mode;poseCalls=poseOwnerCalls=0;memset(&posePlan,0xa5,sizeof(posePlan));poseBefore=posePlan;
}
static int pose_read(void){return GscTurretFactoryFirstThinkTags(gscFactoryTurrets,level.time,factory_current,NULL,&posePlan);}

static int traceMode,traceCalls,traceTotal;
static C1TI14Plan traceExpected;
int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){unsigned i;uint32_t nan=0x7fc00000;
 int index=traceCalls++;traceTotal++;
 check(firstThinkMode&&poseOwnerCalls==poseLastOwner,"no GAME owner callback after pose pair or between trace calls");
 check(gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050,"native scheduling prefix precedes all traces");
 check(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==0x11&&q->passEntity[0]==MAX_CLIENTS&&q->passEntity[1]==ENTITYNUM_NONE,"native point trace mask/pass shape");
 for(i=0;i<3;i++)check(q->mins[i]==0&&q->maxs[i]==0,"point has no hull");
 check(!memcmp(q->start,traceExpected.start,12)&&!memcmp(q->end,traceExpected.end[index],12),"original ray order and geometry copied unchanged");
 memset(out,0,sizeof(*out));out->fraction=traceMode>=1&&traceMode<=31&&index==traceMode-1?.5f:1;
 if(traceMode>=100){factory_inject(traceMode-100);return COD1_SPATIAL_OK;}
 switch(traceMode){
 case 32:return COD1_SPATIAL_UNAVAILABLE;
 case 33:memcpy(&out->fraction,&nan,4);break;
 case 34:out->fraction=-.1f;break;case 35:out->fraction=1.1f;break;
 case 36:((cod1SpatialTraceQuery_t*)q)->end[0]++;break;
 case 37:check(GscTurretFactoryFrameFence(level.time,factory_current,NULL),"nested trace scratch refresh");break;
 }
 return COD1_SPATIAL_OK;
}
static void trace_setup(int mode,int pose){float aim[3]={1,2,3},butt[3]={1,6,3};pose_setup(pose);traceMode=mode;traceCalls=0;firstThinkMode=1;gscFactoryTurrets[0].record.restPitch=-17;
 check(C1TI14_Prepare(g_entities[MAX_CLIENTS].r.currentOrigin,g_entities[MAX_CLIENTS].r.currentAngles,aim,butt,&traceExpected),"existing qualified trace geometry fixture");}
static int firstthink(void){return GscTurretFactoryFirstThink(gscFactoryTurrets,level.time,factory_current,NULL);}
static void trace_tests(void){unsigned i;int mode;GscTurretFactoryRow row;const int faults[]={1,2,3,4,5,6,7,8,11,12,13,14,15,16};
 check(offsetof(C1TS14Record,restPitch)==0x4c,"native firstthink record field offset");
 for(mode=0;mode<=31;mode++){trace_setup(mode,0);row=gscFactoryTurrets[0];check(firstthink()&&traceCalls==(mode?mode:31),"all-clear31 or first blocker stops at exact ray");
  check(gscFactoryTurrets[0].record.restPitch==(mode?(float)(-3*(mode-1)):-17)&&gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050,"only native restPitch hit plus scheduling published");
  row.handler=12;row.due=1050;if(mode)row.record.restPitch=traceExpected.pitch[mode-1];check(!memcmp(&row,gscFactoryTurrets,sizeof(row)),"all other native record/controls/row fields preserved");cases++;}
 for(mode=32;mode<=37;mode++){trace_setup(mode,0);check(!firstthink()&&traceCalls==1&&gscFactoryTurrets[0].record.restPitch==-17&&gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050,"trace refusal retains only native scheduling prefix");cases++;}
 for(i=0;i<sizeof(faults)/sizeof(faults[0]);i++){trace_setup(100+faults[i],0);check(!firstthink()&&injected&&traceCalls==1,"trace post-fence detects owner/peer/phase faults");preserved();cases++;}
 for(mode=1;mode<=2;mode++){trace_setup(0,mode);check(firstthink()&&!traceCalls&&poseCalls==mode&&gscFactoryTurrets[0].record.restPitch==-17&&gscFactoryTurrets[0].due==1050&&gscFactoryTurrets[0].handler==12,"missing tag skips traces after scheduling");cases++;}
 trace_setup(0,3);check(!firstthink()&&!traceCalls&&gscFactoryTurrets[0].due==1050&&gscFactoryTurrets[0].handler==12,"pose refusal preserves scheduling prefix");cases++;
 trace_setup(0,0);gscFactoryTurrets[0].due=1100;row=gscFactoryTurrets[0];check(!firstthink()&&!poseCalls&&!traceCalls&&!memcmp(&row,gscFactoryTurrets,sizeof(row)),"future due does not dispatch");cases++;
 trace_setup(0,0);gscFactoryTurrets[0].handler=12;row=gscFactoryTurrets[0];check(!firstthink()&&!poseCalls&&!traceCalls&&!memcmp(&row,gscFactoryTurrets,sizeof(row)),"steady handler is separate");cases++;
 check(traceTotal==547,"finite ordered trace matrix complete");firstThinkMode=0;
}
static void pose_tests(void){unsigned i;int mode;GscTurretFactoryRow row;gentity_t body;const int faults[]={1,2,3,4,5,6,7,8,11,12,13,14,15,16};
 pose_setup(0);row=gscFactoryTurrets[0];body=g_entities[MAX_CLIENTS];check(pose_read()==1&&poseCalls==2&&poseOwnerCalls==poseLastOwner,"two real queries and no owner callback after final trap");
 check(posePlan.start[0]==2&&posePlan.start[1]==4&&posePlan.start[2]==6&&posePlan.end[0][0]==2&&posePlan.end[0][1]==8&&posePlan.end[0][2]==6&&posePlan.pitch[30]==-90,"actual current model points produce world trace plan");
 check(!memcmp(&row,gscFactoryTurrets,sizeof(row))&&!memcmp(&body,g_entities+MAX_CLIENTS,sizeof(body)),"tag preparation does not publish schedule/native state");cases++;
 gscFactoryTurrets[0].handler=12;gscFactoryTurretBusy=0;check(GscTurretFactoryFrames(level.time,factory_current,NULL)&&gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050&&gscFactoryTurrets[0].controls[0]==-10,"qualified quiet model steady frame updates without a pose query");cases++;
 for(mode=1;mode<=20;mode++){pose_setup(mode);check(pose_read()==(mode<=2?0:-1)&&!memcmp(&posePlan,&poseBefore,sizeof(posePlan)),"missing/malformed/changed request or evaluation pair leaves output unchanged");check(poseCalls==(mode==2||mode>=18?2:1),"missing aim stops before butt and coherent pair required");cases++;}
 for(i=0;i<sizeof(faults)/sizeof(faults[0]);i++){pose_setup(100+faults[i]);check(pose_read()==-1&&injected&&!memcmp(&posePlan,&poseBefore,sizeof(posePlan)),"post-trap private row/entity/map/phase fault refuses");preserved();cases++;}
 pose_setup(22);check(pose_read()==-1&&poseCalls==1&&!memcmp(&posePlan,&poseBefore,sizeof(posePlan)),"nested scratch replacement revokes outer receipt even with unchanged row");cases++;
 pose_setup(0);ownerFault=103;check(pose_read()==-1&&injected&&!poseCalls,"last owner callback precedes final row copy fence");preserved();cases++;
 pose_setup(0);gscFactoryTurretBusy=0;check(pose_read()==-1&&!poseCalls,"no invented frame-operation permission");cases++;
 pose_setup(0);gscFactoryTurrets[0].dobj=0;check(pose_read()==-1&&!poseCalls,"registered model alone is no pose");cases++;
 pose_setup(0);check(GscTurretFactoryFirstThinkTags(gscFactoryTurrets,level.time,factory_current,NULL,(C1TI14Plan*)gscFactoryTurrets)==-1&&!poseCalls,"output cannot overwrite private row");cases++;
 check(poseTotal==41,"bounded pose trap matrix complete");trace_tests();
 pose_setup(0);gscFactoryTurretFrameFenceSerial=UINT64_MAX;check(pose_read()==-1&&!poseCalls&&!memcmp(&posePlan,&poseBefore,sizeof(posePlan)),"exhausted frame serial refuses without output or engine call");cases++;
 check(poseTotal==149,"pose calls include complete trace matrix");
}
int main(void){
#ifdef C1_EXPECT_OLD_FACTORY
 setup(0);check(GscTestItemTime(&gscTestItem,0)&&!gscTestItemInitialization,"actual initial map owner valid without legacy flag");check(!prepare()&&ticket.operation&&allocations==1&&!resourceCalls&&!gscTestItem.complete[1],"old constructor allocates but cannot initialize resource via map owner");cancel();check(freed==1,"old control partial ticket remains cancellable");cases=1;
#else
 int i,stage;const int faults[]={1,2,3,4,5,6,7,8,9,10,11,12,13};const int frameFaults[]={2,3,5,10,12,14,15,16};
 setup(0);accepted();check(gscFactoryTurrets[0].itemOwnerSerial==gscTestItem.owner_serial&&gscFactoryTurrets[0].itemOwnerKind==C1_ITEM_OWNER_MAP&&observedPrefix&&resourceCalls==1,"actual reserved owner and registered-before-resource publication");cases++;
 closed(1000);frameMode=1;check(GscTurretFactoryFrames(level.time,factory_current,NULL)&&gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050,"actual no-model firstthink consumes current completed journal");cases++;
 level.time=view.last_host_ms=1050;view.logical_ms=150;check(GscTurretFactoryFrames(level.time,factory_current,NULL)&&gscFactoryTurrets[0].due==1100,"actual unoccupied frame remains admitted");cases++;
 check(G_Cod1TurretFactoryMapCleanup()&&freed==1&&!freeDObjCalls,"actual no-model cleanup owns exact allocation");cases++;
 setup(0);strcpy(request.weapon,"unknown_weapon");check(!prepare()&&ticket.operation&&allocations==1&&!resourceCalls,"allocation/ticket precedes weapon validation");cancel();check(freed==1,"invalid weapon ticket cleans up");cases++;
 scriptOnNextReset=1;setup(0);check(!prepare()&&ticket.operation&&!resourceCalls,"unsupported nonempty script preserves partial reservation");cancel();cases++;
 setup(0);resourceFault=1;check(!prepare()&&ticket.operation&&gscTestItem.registered[1]&&!gscTestItem.complete[1]&&gscTestItem.failed,"resource failure keeps native registration prefix and cancellation ticket");cancel();cases++;
 setup(1);check(prepare()&&gscTestItem.complete[1],"legacy initial registrar behavior remains valid");cancel();cases++;
 setup(0);accepted();closed(950);resourceCalls=0;request.precache_operation++;memset(&ticket,0,sizeof(ticket));check(prepare()&&allocations==2&&!resourceCalls&&gscFactoryTurrets[1].present,"late constructor only reuses completed resource");check(finish(0)&&gscFactoryTurrets[0].present&&!gscFactoryTurrets[1].present&&freed==1,"late cancellation preserves earlier row");cases++;
 setup(0);closed(950);check(!prepare()&&ticket.operation&&!resourceCalls&&!gscTestItem.complete[1],"late missing resource cannot reopen initialization");cancel();cases++;
 setup(0);request.now_ms=50;check(!prepare()&&!ticket.operation&&!allocations,"logical request mismatch refuses before reservation");cases++;
 setup(0);request.program=0;check(!prepare()&&!ticket.operation&&!allocations,"invalid API request never reserves");cases++;
 setup(0);view.state=GSC_SESSION_PREPARED;view.busy=0;check(!prepare()&&!ticket.operation&&!allocations,"PREPARED Session cannot construct");cases++;
 for(stage=2;stage<=7;stage+=5)for(i=0;i<sizeof(faults)/sizeof(faults[0]);i++){
  setup(0);injectStage=stage;injectKind=faults[i];check(!prepare()&&injected&&ticket.operation&&!gscFactoryTurretBusy,"caller/final-owner revocation keeps partial ticket");preserved();
  if(injectKind!=1){cancel();if(injectKind==4)check(!freed&&g_entities[MAX_CLIENTS].health==777,"cancel cannot free reused allocation");else check(freed==1,"partial ticket frees exact generation");}
  else check(!finish(0)&&!freed,"changed ticket serial cannot free a different reservation");cases++;
 }
 setup(0);injectStage=1;injectKind=6;check(!prepare()&&ticket.operation&&allocations==1,"retired Session after allocation still receives partial ticket");cancel();cases++;
 setup(0);injectStage=3;injectKind=2;check(!prepare()&&injected&&ticket.operation&&gscTestItem.complete[1],"resource callback cannot mutate constructor row; completed resource prefix persists");preserved();cancel();cases++;
 setup(0);injectStage=4;injectKind=1;check(!prepare()&&injected&&ticket.operation,"link callback row replacement is fenced");preserved();check(!finish(0)&&!freed,"link replacement cannot redirect cancellation");cases++;
 setup(0);injectStage=4;injectKind=3;check(!prepare()&&injected&&ticket.operation,"link callback entity mutation refuses native body");preserved();cancel();cases++;
 for(stage=8;stage<=9;stage++)for(i=0;i<sizeof(frameFaults)/sizeof(frameFaults[0]);i++){
  setup(0);accepted();/* second real row makes full-pool ownership observable */request.precache_operation++;memset(&ticket,0,sizeof(ticket));check(prepare()&&finish(1),"second completed row commits");
  frameMode=1;injectStage=stage;injectKind=frameFaults[i];check(!GscTurretFactoryFrames(level.time,factory_current,NULL)&&injected&&!gscFactoryTurretBusy,"caller/final-owner frame faults refuse before mutation");preserved();cases++;
 }
 for(stage=10;stage<=11;stage++){setup(0);accepted();closed(1000);frameMode=1;injectStage=stage;injectKind=14;check(!GscTurretFactoryFrames(level.time,factory_current,NULL)&&injected&&gscFactoryTurrets[0].due==1050,"late frame refusal retains native scheduled prefix");preserved();cases++;}
 setup(0);accepted();view.state=GSC_SESSION_PREPARED;view.busy=0;frameMode=1;check(!GscTurretFactoryFrames(level.time,factory_current,NULL),"frame requires actual RUNNING Session");cases++;
 setup(0);{GscItemMapBinding saved=gscItemMapBinding;check(!GscTurretFactoryPrepare(NULL,&request,&ticket,(char*)&gscItemMapBinding,sizeof(saved),factory_current,NULL)&&!memcmp(&saved,&gscItemMapBinding,sizeof(saved))&&!allocations,"diagnostic alias cannot overwrite map authority");}cases++;
 check(cases==63,"finite constructor/frame matrix completed");
 pose_tests();check(cases==162,"105regressions plus57firstthink cases complete");
#endif
 printf("FACTORY_OWNER_RESULT cases=%d passed control=%d actual_constructor=1 genuine_GAME=0\n",cases,
#ifdef C1_EXPECT_OLD_FACTORY
 1
#else
 0
#endif
 );return 0;
}

#include "entity_component_support.inc"

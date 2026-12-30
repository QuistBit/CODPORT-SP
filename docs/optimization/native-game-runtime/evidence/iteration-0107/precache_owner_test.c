/* Actual turret precache + shared producer/map-owner component.
 * Session/map/module/CAR metadata/resource traps and vehicle privacy leaves
 * are authored boundaries; not original-resource or genuine VM acceptance. */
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
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){memset(out,0,sizeof(*out));out->epoch=17;out->slot=(unsigned)(e-g_entities);out->generation=3;return e->inuse;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==17&&r->slot<MAX_GENTITIES&&r->generation==3&&g_entities[r->slot].inuse;}
void Q_strncpyz(char*d,const char*s,int n){snprintf(d,n,"%s",s);}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
static GscSession*gscTestSession;static uint64_t gscTestId,gscTestMapEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted,gscTestEntityMode,gscTestItemBusy;
static int mapCurrent,moduleCurrent,metadataCurrent,projectCalls,currentCalls,cases;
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
static void precache_inject(int);
static int GscConfigInteger47(unsigned key){profileReads++;return key==C1CP47_F_MODE?43:key==C1CP47_K_SAVE?0:1;}
int trap_Cvar_VariableIntegerValue(const char*n){(void)n;return 2;}
void trap_GetConfigstring(int slot,char*out,int cap){const char*s=slot==CS_COD1_ITEM_PRECACHE?markerCS:modelCS[slot-CS_MODELS];snprintf(out,cap,"%s",s);}
void trap_SetConfigstring(int slot,const char*s){if(slot==CS_COD1_ITEM_PRECACHE)snprintf(markerCS,sizeof(markerCS),"%s",s);else snprintf(modelCS[slot-CS_MODELS],MAX_QPATH,"%s",s);}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*q){int i;resourceCalls++;observedPrefix=(gscTestItem.registered[68]&&!gscTestItem.complete[68])||(gscTestItem.registered[1]&&!gscTestItem.complete[1]);if(resourceFault)return 0;for(i=1;i<256;i++){if(!bank[i][0])strcpy(bank[i],q->name);if(!strcmp(bank[i],q->name))return i+7;}return 0;}
int trap_Cod1FindModelConfigstringR50(const char*name){int i;for(i=1;i<MAX_MODELS&&modelCS[i][0];i++)if(!strcmp(name,modelCS[i]))return i;return 0;}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*q,cod1ModelResourceReference_t*out){int i;for(i=1;i<256&&bank[i][0];i++)if(!strcmp(bank[i],q->name)){*out=*q;if(q->operation==COD1_MODEL_RESOURCE_VALIDATE)return q->scene==resourceScene&&q->slot==(unsigned)(i+7);out->scene=resourceScene;out->serverId=100;out->slot=i+7;return 1;}return COD1_PRECACHE_UNAVAILABLE;}

int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
int CW_FieldIndex(const char*s){return !strcmp(s,"worldModel")?0:!strcmp(s,"projectileModel")?1:-1;}
double CW_Number(const cwDef_t*d,const char*k){(void)d;(void)k;return 0;}
int CW_Count(void){return 1;}
const cwDef_t*CW_Get(int n){return n==0?&weapon:NULL;}
const char*CW_String(const cwDef_t*d,const char*k){(void)d;return !strcmp(k,"worldModel")?"xmodel/authored_weapon":!strcmp(k,"radiantName")?"weapon_authored_weapon":"";}
unsigned CW_RegistryRevision(void){return fixtureRevision;}
uint64_t G_Cod1EntityMapEpoch(void){return mapCurrent?17:18;}
static int G_Cod1MapEntities(void){return mapCurrent;}
static int GscVehicleMapCurrent(uint64_t e){return mapCurrent&&e==17;}
static int GscTestModuleReadCurrent(void){return moduleCurrent;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){if(s!=gscTestSession)return 0;*out=view;return 1;}
GscSessionClockR50 gsc_session_clock_r50(const GscSession*s,uint64_t id){GscSessionClockR50 c={0};if(s==gscTestSession&&id==view.session_id){c.valid=1;c.state=view.state;c.logical_ms=view.logical_ms;}return c;}
#include "map_owner.inc"
#include "registration_state.inc"
#include "item_identity.inc"
static int ProbeCARCurrent(const cod1AmmoRegistryReceipt_t*r){owner_callback();return metadataCurrent&&r->registryRevision==7;}
#define CAR_Current ProbeCARCurrent
#include "map_storage.inc"
#include "map_binding.inc"
#undef CAR_Current
static unsigned char mapSaved[sizeof(gscMapItems)];
static void owner_callback(void){int fault=ownerFault;ownerFault=0;if(fault>=100){precache_inject(fault-100);return;}switch(fault){case 1:GscItemMapBindingCancel();break;case 2:weaponRegistrationGuard.cancelled=1;break;case 3:gscTestItem.operation_id++;break;case 4:gscTestEntityMode=0;break;case 5:level.time++;break;case 6:(void)GscItemMapBindingAdopt();break;case 7:memcpy(mapSaved,&gscMapItems,sizeof(gscMapItems));GscMapItemReset();memcpy(&gscMapItems,mapSaved,sizeof(gscMapItems));break;}}
static int WeaponRegistrationPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}

static void GscTestError(char*out,size_t n,const char*s){if(out&&n)snprintf(out,n,"%s",s);}
#define CAR_Current ProbeCARCurrent
#include "registration_admission.inc"
#undef CAR_Current
static cod1AmmoRegistryReceipt_t input;
static cod1WeaponRegistrationReceipt_t output,before;
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,why);exit(1);}}
static int current(void*u){(void)u;currentCalls++;return 1;}
static void reset(void){fixtureRevision=7;
 memset(&weapon,0,sizeof(weapon));strcpy(weapon.name,"authored_weapon");weapon.hash=1;weapon.value[0]="xmodel/authored_weapon";memset(bank,0,sizeof(bank));resourceScene=77;profileReads=0;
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
static void refused(const char*why){char error[128]={0};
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
static int cwCount=1,diagnostics;
#define cwDefs (&weapon)
#include "weapon_find.inc"
#undef cwDefs
void QDECL G_DPrintf(const char*fmt,...){(void)fmt;diagnostics++;}
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,g_entities,sizeof(g_entities))||C1V14_Overlap(p,n,&level,sizeof(level));}
#include "precache_production.inc"
static GscTurretPrecacheRequest request,afterRequest;
static int injected,userFault,lateOwnerFault,userCalls;
static char error[128];
static void precache_inject(int kind){uint64_t token=gscTestItem.owner_serial;injected=1;
 switch(kind){
 case 1:GscItemMapBindingCancel();break;case 2:gscTestItem.owner_serial++;break;
 case 3:gscTestItem.owner_kind=C1_ITEM_OWNER_LEGACY;break;case 4:gscTestItem.incarnation++;break;
 case 5:gscTestId++;break;case 6:fixtureRevision++;break;case 7:level.time++;break;
 case 10:GscTurretPrecacheReset();break;case 11:strcpy(request.name,"changed_request");break;
 case 15:view.busy=0;check(GscItemMapStartupHost(token),"real VM-to-HOST transition during callback");break;
 case 17:view.logical_ms=50;break;case 18:view.busy=0;break;
 case 19:check(GscItemMapStartupClose(token,0),"real failed-start close");break;
 case 20:view.has_runtime=0;break;case 21:moduleCurrent=0;break;case 22:mapCurrent=0;break;
 case 23:weaponRegistrationGuard.cancelled=1;break;
 }
 afterRequest=request;
}
static int precache_current(void*u){int f=userFault;(void)u;userCalls++;userFault=0;
 if(f){if(lateOwnerFault)ownerFault=100+f;else precache_inject(f);}return 1;
}
static void setup(int legacy){
 if(legacy){initialized();gscMapItems.selected=0;running();}else map_vm();
 gscTurretPrecacheBusy=gscTurretPrecacheCancelled=0;diagnostics=injected=userFault=lateOwnerFault=userCalls=0;
 memset(&request,0,sizeof(request));strcpy(request.name,"authored_weapon");request.program=11;request.operation=gscTestItem.operation_id+1;request.now_ms=0;afterRequest=request;memset(error,0,sizeof(error));
}
static int invoke(void){return GscTurretPrecacheInvoke(NULL,&request,error,sizeof(error),precache_current,NULL);}
int main(void){
#ifdef C1_EXPECT_OLD_PRECACHE
 setup(0);check(GscItemRegistrationInitialFlag()&&GscTestItemTime(&gscTestItem,0)&&!gscTestItemInitialization,"actual map initial owner is valid without legacy flag");
 check(!invoke()&&!userCalls&&!resourceCalls&&!gscTestItem.complete[1],"old source refuses before real map precache");cases=1;
#else
 int i,late;const int faults[]={1,2,3,4,5,6,7,10,11,15,17,18,19,20,21,22,23};uint64_t op,token;GscItemMapBinding binding;GscModelRegistrationScope model;
 setup(0);check(invoke()&&userCalls&&resourceCalls==1&&observedPrefix&&gscTestItem.registered[1]&&gscTestItem.complete[1]&&!profileReads,"actual dynamic turret precache uses map owner without mode/legacy flag");cases++;
 resourceCalls=0;request.operation++;check(invoke()&&!resourceCalls&&gscTestItem.operation_id==request.operation,"repeat completed resource uses same journal without loading");cases++;
 setup(0);op=gscTestItem.operation_id;strcpy(request.name,"unknown_weapon");check(invoke()&&diagnostics==1&&!resourceCalls&&gscTestItem.operation_id==op,"unknown loaded-weapon miss keeps native success/no registration");cases++;
 setup(0);op=gscTestItem.operation_id;strcpy(request.name,"NONE");check(invoke()&&!diagnostics&&!resourceCalls&&gscTestItem.operation_id==op,"native none sentinel remains a successful no-registration command");cases++;
 setup(0);strcpy(request.name,"AUTHORED_WEAPON");check(invoke()&&gscTestItem.complete[1],"actual CW lookup retains case-insensitive alias");cases++;
 setup(0);resourceFault=1;check(!invoke()&&observedPrefix&&gscTestItem.registered[1]&&!gscTestItem.complete[1]&&gscTestItem.failed&&!gscTurretPrecacheBusy,"resource refusal preserves actual registered prefix and poison");cases++;
 setup(1);check(invoke()&&gscTestItem.complete[1],"legacy initial registrar behavior remains valid");cases++;
 setup(1);gscTestItemInitialization=0;strcpy(request.name,"none");check(!invoke()&&!userCalls&&!resourceCalls,"legacy phase gate still applies before sentinel");cases++;
 setup(0);token=gscTestItem.owner_serial;view.busy=0;check(GscItemMapStartupHost(token)&&GscItemMapStartupClose(token,1)&&!invoke()&&!resourceCalls,"closed map window cannot register");cases++;
 bound();gscTurretPrecacheBusy=gscTurretPrecacheCancelled=0;memset(error,0,sizeof(error));check(!invoke()&&!resourceCalls,"PREPARED binding is not initialization permission");cases++;
 for(late=0;late<=1;late++)for(i=0;i<sizeof(faults)/sizeof(faults[0]);i++){
  setup(0);userFault=faults[i];lateOwnerFault=late;check(!invoke()&&injected&&!gscTurretPrecacheBusy&&!resourceCalls&&!gscTestItem.complete[1],"caller or final real owner callback cannot retain stale permission");check(!memcmp(&request,&afterRequest,sizeof(request)),"borrowed callback request mutation is not overwritten");cases++;
 }
 setup(0);binding=gscItemMapBinding;check(!GscTurretPrecacheInvoke(NULL,(const GscTurretPrecacheRequest*)&gscItemMapBinding,error,sizeof(error),precache_current,NULL)&&!memcmp(&binding,&gscItemMapBinding,sizeof(binding))&&!userCalls,"private map-binding input refuses before borrowed intent read");cases++;
 setup(0);binding=gscItemMapBinding;check(!GscTurretPrecacheInvoke(NULL,&request,(char*)&gscItemMapBinding,sizeof(binding),precache_current,NULL)&&!memcmp(&binding,&gscItemMapBinding,sizeof(binding))&&!userCalls,"diagnostic buffer cannot overwrite map binding");cases++;
 setup(0);model=gscModelRegistration;check(!GscTurretPrecacheInvoke(NULL,&request,(char*)&gscModelRegistration,sizeof(model),precache_current,NULL)&&!memcmp(&model,&gscModelRegistration,sizeof(model))&&!userCalls,"diagnostic buffer cannot overwrite model scope");cases++;
 for(i=0;i<2;i++){setup(0);request.operation=i?UINT64_MAX:0;check(!invoke()&&!userCalls&&!resourceCalls,"invalid operation never publishes or calls current");cases++;}
 setup(0);afterRequest=request;check(!GscTurretPrecacheInvoke(NULL,&request,(char*)&request,sizeof(request),precache_current,NULL)&&!memcmp(&request,&afterRequest,sizeof(request))&&!userCalls,"request/diagnostic overlap refuses without mutation");cases++;
 setup(1);gscTestEntityMode=0;check(!invoke()&&!resourceCalls,"legacy adapter still requires original mode permission");cases++;
#endif
 printf("PRECACHE_OWNER_RESULT cases=%d passed control=%d actual_journal=1 genuine_GAME=0\n",cases,
#ifdef C1_EXPECT_OLD_PRECACHE
 1
#else
 0
#endif
 );return 0;
}

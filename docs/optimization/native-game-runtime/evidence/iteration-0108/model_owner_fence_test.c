/* Actual journal producer/map owner and model-current callback fence.
 * Snapshot/module/metadata/resource traps and entity/row bytes are authored
 * fixture boundaries; no genuine constructor, pose or campaign acceptance. */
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
static unsigned resourceScene=77;static char bank[256][MAX_QPATH];
#include "g_cod1_item_registration_owner.inc"
#include "item_transaction.inc"
static void GscTestError(char*,size_t,const char*);
static int ownerFault,resourceFault,resourceCalls,observedPrefix;
static char markerCS[MAX_STRING_CHARS],modelCS[MAX_MODELS][MAX_QPATH];
static void owner_callback(void);
static void model_inject(int);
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
unsigned CW_RegistryRevision(void){return 7;}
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
static void owner_callback(void){int fault=ownerFault;ownerFault=0;if(fault>=100){model_inject(fault-100);return;}switch(fault){case 1:GscItemMapBindingCancel();break;case 2:weaponRegistrationGuard.cancelled=1;break;case 3:gscTestItem.operation_id++;break;case 4:gscTestEntityMode=0;break;case 5:level.time++;break;case 6:(void)GscItemMapBindingAdopt();break;case 7:memcpy(mapSaved,&gscMapItems,sizeof(gscMapItems));GscMapItemReset();memcpy(&gscMapItems,mapSaved,sizeof(gscMapItems));break;}}
static int WeaponRegistrationPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}

static void GscTestError(char*out,size_t n,const char*s){if(out&&n)snprintf(out,n,"%s",s);}
#define CAR_Current ProbeCARCurrent
#include "registration_admission.inc"
#undef CAR_Current
static cod1AmmoRegistryReceipt_t input;
static cod1WeaponRegistrationReceipt_t output,before;
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,why);exit(1);}}
static int current(void*u){(void)u;currentCalls++;return 1;}
static void reset(void){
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
static void binding_cases(void){GscTestItemScene saved,expected;uint64_t serial;char cs[MAX_STRING_CHARS];int kind;
 initialized();saved=gscTestItem;strcpy(cs,markerCS);check(GscItemMapBindingAdopt(),"bind prepared initialized journal");expected=saved;expected.owner_kind=C1_ITEM_OWNER_MAP;expected.owner_serial=gscItemMapBinding.serial;
 check(!memcmp(&expected,&gscTestItem,sizeof(expected))&&!strcmp(cs,markerCS)&&!GscTestItemIdentityChecked(&saved,1,input.descriptorFingerprint)&&!GscItemMapBindingAdopt(),"only owner identity changes; old lease and duplicate bind refuse");cases++;
 running();check(GscTestItemCurrent(&gscTestItem),"bound owner is current");{WeaponRegistrationLease l;check(WeaponRegistrationBegin(&l),"actual reader Begin captures bound generation");WeaponRegistrationEnd();}cases++;
 check(publish()&&observedPrefix&&resourceCalls==1&&gscTestItem.registered[68]&&gscTestItem.complete[68],"actual producer orders registered/model/complete under bound owner");cases++;
 resourceCalls=0;check(publish()&&!resourceCalls&&gscTestItem.complete[68],"same completed resource reuses journal without loading");cases++;
 saved=gscTestItem;GscItemMapBindingCancel();check(!GscTestItemCurrent(&saved)&&!publish(),"cancel cannot fall back to valid legacy mode43");cases++;
 initialized();check(GscItemMapBindingAdopt(),"reset setup");serial=gscItemMapBindingSerial;saved=gscTestItem;GscTestItemReset();check(!gscItemMapBinding.active&&gscItemMapBindingSerial==serial&&!GscTestItemIdentityChecked(&saved,1,input.descriptorFingerprint),"actual reset revokes before marker cleanup and preserves serial");
 check(GscTestItemBegin(cs,sizeof(cs))&&GscItemMapBindingAdopt()&&gscItemMapBindingSerial>serial,"new real journal gets a distinct owner binding");cases++;
 bound();running();resourceFault=1;check(!publish()&&observedPrefix&&gscTestItem.registered[68]&&!gscTestItem.complete[68]&&gscTestItem.failed,"actual resource refusal retains prefix and poisons; never invents completion");cases++;
 for(kind=1;kind<=5;kind++){
  bound();running();saved=gscTestItem;
  if(kind==2){WeaponRegistrationLease l;check(WeaponRegistrationBegin(&l),"reader fault setup");ownerFault=kind;check(!WeaponRegistrationScope(&l),"reentrant reader cancellation survives final map-owner fence");WeaponRegistrationEnd();}
  else{ownerFault=kind;if(kind==4)check(GscTestItemCurrent(&saved),"bound map owner is independent of direct legacy mode");else check(!GscTestItemCurrent(&saved),"late callback revocation/op/time change refuses");}
  cases++;
 }
 for(kind=0;kind<16;kind++){
  initialized();switch(kind){case 0:running();break;case 1:gscTestItem.marker_ready=0;break;case 2:gscTestItem.owned=0;break;case 3:gscMapItems.registry.descriptorFingerprint++;break;case 4:metadataCurrent=0;break;case 5:strcpy(markerCS,"other owner");break;case 6:weaponRegistrationGuard.active=1;break;case 7:gscTestItem.operation_id=1;break;case 8:gscTestItem.registered[68]=1;break;case 9:gscTestItem.complete[68]=1;break;case 10:gscItemMapBindingSerial=UINT64_MAX;break;case 11:mapCurrent=0;break;case 12:ownerFault=1;break;case 13:ownerFault=6;break;case 14:ownerFault=5;break;case 15:ownerFault=7;break;}
  saved=gscTestItem;strcpy(cs,markerCS);check(!GscItemMapBindingAdopt()&&!gscItemMapBinding.active&&!gscItemMapBindingBusy&&!memcmp(&saved,&gscTestItem,sizeof(saved))&&!strcmp(cs,markerCS),"invalid/reentrant adoption cannot relabel journal or publish completion");cases++;
 }
 bound();check(GscMapItemStorageProtected(&gscItemMapBinding,sizeof(gscItemMapBinding))&&GscMapItemStorageProtected(&gscItemMapBindingSerial,sizeof(gscItemMapBindingSerial))&&GscMapItemStorageProtected(&gscItemMapBindingBusy,sizeof(gscItemMapBindingBusy)),"binding/serial/guard are protected private extents");cases++;
}


static int publish_name(const char*name){GscPrecacheItemEvent event={0};char error[128]={0};strcpy(event.name,name);event.operation_id=gscTestItem.operation_id+1;return GscTestItemPublish(NULL,gscTestId,0,&event,error,sizeof(error));}
static void map_vm(void){bound();running();gscTestEntityMode=0;gscTestItemInitialization=0;profileReads=0;}
static void map_adapter_cases(void){uint64_t token;int kind;char error[128];
 map_vm();token=gscTestItem.owner_serial;check(GscTestItemTime(&gscTestItem,0)&&!profileReads,"actual bound map VM admission without legacy mode/flag");cases++;
 check(publish_name("authored_weapon")&&observedPrefix&&gscTestItem.complete[1]&&!profileReads,"actual dynamic producer under map VM owner");cases++;
 currentCalls=0;check(G_Cod1ReadWeaponRegistration(&input,1,&output,error,sizeof(error),current,NULL)&&currentCalls==2&&output.count==1&&output.rows[0].models[0].configstringSlot==1&&output.rows[0].models[0].resource.slot==8&&G_Cod1WeaponRegistrationCurrent(&output)&&!profileReads,"actual full Project/Read/Current and distinct CS/resource namespaces");cases++;
 view.busy=0;check(GscItemMapStartupHost(token)&&publish_name("item_health")&&gscTestItem.complete[68]&&G_Cod1ReadWeaponRegistration(&input,1,&output,error,sizeof(error),current,NULL)&&!profileReads,"post-VM host registration stays permitted with legacy flag0");cases++;
 check(GscItemMapStartupClose(token,1)&&gscItemMapBinding.active&&G_Cod1WeaponRegistrationCurrent(&output)&&!publish_name("item_health_large"),"close revokes mutation and preserves real completed reads");cases++;
 level.time=950;view.last_host_ms=950;view.logical_ms=50;check(G_Cod1WeaponRegistrationCurrent(&output)&&!GscTestItemTime(&gscTestItem,50),"late reads survive normal time; initialization stays closed");cases++;
 resourceScene++;check(!G_Cod1WeaponRegistrationCurrent(&output)&&G_Cod1ReadWeaponRegistration(&input,1,&output,error,sizeof(error),current,NULL)&&output.rows[0].models[0].resource.scene==resourceScene,"old resource receipt retires; actual fresh projection reacquires");cases++;
 reset();gscTestItem.owner_kind=C1_ITEM_OWNER_MAP;gscTestItem.owner_serial=1;gscTestEntityMode=0;check(!GscTestItemCurrent(&gscTestItem)&&!publish_name("authored_weapon"),"metadata and guessed map-kind cannot grant an unbound journal");cases++;
 reset();gscMapItems.selected=0;check(GscItemMapStartupToken(&token)&&!token&&GscItemMapStartupEnterVm(0)&&GscItemMapStartupHost(0)&&GscItemMapStartupClose(0,1)&&GscTestItemAdmission(&gscTestItem,0,0)&&profileReads,"legacy owner keeps original profile adapter");cases++;
 map_vm();token=gscTestItem.owner_serial;view.busy=0;check(GscItemMapStartupHost(token),"real placed weapon host setup");
 memset(g_entities,0,sizeof(g_entities));memset(&placedItem,0,sizeof(placedItem));placedItem.giType=IT_WEAPON;level.num_entities=3;
 g_entities[1].inuse=1;g_entities[1].item=&placedItem;g_entities[1].classname="weapon_authored_weapon";g_entities[2]=g_entities[1];g_entities[2].flags=FL_DROPPED_ITEM;
 check(GscTestRegisterPlacedWeapons(error,sizeof(error))&&gscTestItem.complete[1]&&resourceCalls==1&&GscItemMapStartupClose(token,1),"actual placed-entity enumerator and publisher register under the independent host phase");cases++;
 for(kind=0;kind<13;kind++){
  map_vm();token=gscTestItem.owner_serial;
  switch(kind){case 0:view.busy=0;break;case 1:view.origin_host_ms--;break;case 2:view.last_host_ms--;break;case 3:view.logical_ms=50;break;case 4:level.time++;break;case 5:gscTestBusy=0;break;case 6:moduleCurrent=0;break;case 7:mapCurrent=0;break;case 8:view.busy=0;check(!GscItemMapStartupHost(token+1),"stale startup caller token refuses");break;case 9:check(GscItemMapStartupClose(token,0),"failed startup forcibly closes");break;case 10:check(!GscItemMapStartupHost(token),"host transition cannot borrow busy VM");break;case 11:view.busy=0;check(GscItemMapStartupHost(token),"host reentry setup");view.busy=1;break;case 12:view.busy=0;check(GscItemMapStartupHost(token)&&GscItemMapStartupClose(token,1)&&!GscItemMapStartupEnterVm(token),"closed owner cannot reopen initial phase");break;}
  if(kind!=8&&kind!=10)check(!GscTestItemTime(&gscTestItem,0),"phase/clock/owner mismatch cannot initialize");
  cases++;
 }
}


#include "g_cod1_turret_factory.h"
#include "bg_cod1_turret_spawn_resources14.h"
#include "bg_cod1_turret_initial_pose14.h"
#include "bg_cod1_turret_unoccupied14.h"
#include "model_current.inc"
static GscTurretFactoryRow row,afterRow;
static gentity_t afterBody;
static GscTurretFactoryModelLease lease;
static int injected;
static void model_inject(int kind){
 injected=1;
 switch(kind){
 case 1:row.serial++;break;case 2:row.program++;break;
 case 3:g_entities[row.owner.slot].r.linkcount++;break;
 case 4:row.modelChanging=1;break;case 5:GscModelRegistrationCancel();break;
 case 6:gscModelRegistration.serial++;break;case 7:gscModelRegistration.now++;break;
 case 8:gscTestItemInitialization^=1;break;case 9:gscMapItems.selected=0;break;
 case 10:gscFactoryTurretCancelled=1;break;case 11:gscTestItem.operation_id++;break;
 case 12:row.owner.generation++;break;case 13:g_entities[row.owner.slot].health++;break;
 case 14:GscItemMapBindingCancel();break;case 15:row.broken=1;break;
 case 16:g_entities[row.owner.slot+1].health++;break;
 case 17:gscTestSession=(GscSession*)(uintptr_t)0x20000;break;
 case 18:row.definitionBytes.hash++;break;case 19:gscModelRegistration.active=0;break;
 case 20:gscModelRegistration.id++;break;case 21:gscModelRegistration.epoch++;break;
 case 22:gscModelRegistration.revision++;break;case 23:gscModelRegistration.metadata++;break;
 case 24:gscModelRegistration.active=1;break;
 case 25:view.busy=0;break;case 26:view.has_runtime=0;break;
 case 27:view.error[0]='x';break;case 28:view.origin_host_ms--;break;
 case 29:view.last_host_ms--;break;case 30:view.logical_ms=50;break;
 }
 afterRow=row;afterBody=g_entities[MAX_CLIENTS];
}
static void capture_lease(void){
 memset(&lease,0,sizeof(lease));lease.row=&row;lease.before=row;lease.body=g_entities[MAX_CLIENTS];
 lease.items=gscTestItem;lease.time=level.time;lease.independent=!!gscMapItems.selected;
 check(GscModelRegistrationRead(&lease.registrationSerial,&lease.initialization),"actual model permission read");
 injected=0;afterRow=row;afterBody=g_entities[MAX_CLIENTS];
}
static void setup(int legacy){gentity_t*e;
 memset(g_entities,0,sizeof(g_entities));memset(&gscModelRegistration,0,sizeof(gscModelRegistration));gscModelRegistrationSerial=0;
 if(legacy){initialized();gscMapItems.selected=0;running();}
 else{bound();check(GscModelRegistrationBegin(),"actual PREPARED model owner begins");running();gscTestItemInitialization=0;}
 check(publish_name("authored_weapon")&&gscTestItem.complete[1],"real dynamic producer completes weapon");
 memset(&row,0,sizeof(row));e=g_entities+MAX_CLIENTS;e->inuse=1;check(G_Cod1EntityCapture(e,&row.owner),"fixture allocation lease");
 row.present=row.committed=1;row.serial=8;row.program=11;row.session=gscTestSession;row.sessionId=gscTestId;
 row.registry=CW_RegistryRevision();row.resource=&weapon;row.definitionBytes=weapon;row.itemEpoch=gscTestItem.epoch;row.itemIncarnation=gscTestItem.incarnation;row.itemOwnerKind=gscTestItem.owner_kind;row.itemOwnerSerial=gscTestItem.owner_serial;
 row.spawn.contents=0x200004;row.spawn.mins[0]=row.spawn.mins[1]=-32;row.spawn.maxs[0]=row.spawn.maxs[1]=32;row.spawn.maxs[2]=56;row.spawn.health=1;row.spawn.damage=2;
 e->classname="misc_turret";e->r.contents=row.spawn.contents;e->r.linked=1;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->takedamage=1;e->health=1;e->damage=2;
 e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_INTERPOLATE;memcpy(e->r.mins,row.spawn.mins,12);memcpy(e->r.maxs,row.spawn.maxs,12);
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;check(GscTurretFactoryOperationBody(&row),"actual pure body accepts fixture row");capture_lease();
}
static void preserved(void){check(!memcmp(&row,&afterRow,sizeof(row))&&!memcmp(g_entities+MAX_CLIENTS,&afterBody,sizeof(afterBody)),"currentness never overwrites callback row/entity mutation");}
static void late(void){uint64_t token=gscTestItem.owner_serial;view.busy=0;check(GscModelRegistrationEnd()&&GscItemMapStartupHost(token)&&GscItemMapStartupClose(token,1),"real independent startup closes");level.time=view.last_host_ms=950;view.logical_ms=50;capture_lease();}
int main(void){
#ifdef C1_EXPECT_OLD_FENCE
 setup(0);ownerFault=101;check(GscTurretFactoryModelCurrent(&lease)&&injected,"old source accepts serial replacement from final real owner callback");preserved();cases=1;
#else
 int i;const int faults[]={1,2,3,4,5,6,7,9,10,11,12,13,14,15,17,18,19,20,21,22,23,25,26,27,28,29,30};
 setup(0);check(GscTurretFactoryModelCurrent(&lease),"independent initial current uses actual journal");cases++;
 for(i=0;i<sizeof(faults)/sizeof(faults[0]);i++){setup(0);ownerFault=100+faults[i];check(!GscTurretFactoryModelCurrent(&lease)&&injected,"final owner callback revokes model operation");preserved();cases++;}
 setup(0);ownerFault=108;check(GscTurretFactoryModelCurrent(&lease)&&injected,"independent scope does not inherit legacy flag");preserved();cases++;
 setup(0);ownerFault=116;check(GscTurretFactoryModelCurrent(&lease)&&injected&&g_entities[MAX_CLIENTS+1].health==1,"unrelated entity is outside this row's ownership");preserved();cases++;
 setup(0);late();check(!lease.registrationSerial&&!lease.initialization&&GscTurretFactoryModelCurrent(&lease),"completed late read remains current");cases++;
 setup(0);late();ownerFault=101;check(!GscTurretFactoryModelCurrent(&lease)&&injected,"late read also rejects replaced row");preserved();cases++;
 setup(0);late();ownerFault=124;check(!GscTurretFactoryModelCurrent(&lease)&&injected,"late operation cannot acquire reopened model window");preserved();cases++;
 setup(1);check(GscTurretFactoryModelCurrent(&lease),"legacy initial current preserved");cases++;
 gscTestItemInitialization=0;check(!GscTurretFactoryModelCurrent(&lease),"legacy initial flag still fences old lease");cases++;
#endif
 printf("MODEL_OWNER_FENCE_RESULT cases=%d passed control=%d actual_journal=1 genuine_GAME=0\n",cases,
#ifdef C1_EXPECT_OLD_FENCE
 1
#else
 0
#endif
 );return 0;
}

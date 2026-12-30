/* Admission-only diagnostic. Snapshot/map/module and CAR admission are
 * authored leaves. No registry/resource completion or independent owner is
 * manufactured. The post-admission projection leaf must remain unexecuted. */
#include "g_local.h"
#include "cod1_gsc/gsc_session.h"
#include "cod1_gsc/gsc_session_clock_r50.h"
#include "g_cod1_weapon_registration.h"
#include "g_cod1_campaign_config47.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
level_locals_t level;vmCvar_t g_gametype;
static GscSession*gscTestSession;static uint64_t gscTestId,gscTestMapEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted,gscTestEntityMode,gscTestItemBusy;
static int mapCurrent,moduleCurrent,metadataCurrent,projectCalls,currentCalls,cases;
static GscSessionSnapshot view;
#include "item_scene.inc"
static GscTestItemScene gscTestItem;
static int gscTestItemInitialization;
#include "g_cod1_item_registration_owner.inc"
#include "item_transaction.inc"
static void GscTestError(char*,size_t,const char*);
static int ownerFault,resourceFault,resourceCalls,observedPrefix;
static char markerCS[MAX_STRING_CHARS],modelCS[MAX_MODELS][MAX_QPATH];
static void owner_callback(void);
static int GscConfigInteger47(unsigned key){return key==C1CP47_F_MODE?43:key==C1CP47_K_SAVE?0:1;}
int trap_Cvar_VariableIntegerValue(const char*n){(void)n;return 2;}
void trap_GetConfigstring(int slot,char*out,int cap){const char*s=slot==CS_COD1_ITEM_PRECACHE?markerCS:modelCS[slot-CS_MODELS];snprintf(out,cap,"%s",s);}
void trap_SetConfigstring(int slot,const char*s){if(slot==CS_COD1_ITEM_PRECACHE)snprintf(markerCS,sizeof(markerCS),"%s",s);else snprintf(modelCS[slot-CS_MODELS],MAX_QPATH,"%s",s);}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*q){(void)q;resourceCalls++;observedPrefix=gscTestItem.registered[68]&&!gscTestItem.complete[68];if(resourceFault)return 0;return 1;}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
int CW_FieldIndex(const char*s){(void)s;return -1;}
double CW_Number(const cwDef_t*d,const char*k){(void)d;(void)k;return 0;}
int CW_Count(void){return 0;}
const cwDef_t*CW_Get(int n){(void)n;return NULL;}
const char*CW_String(const cwDef_t*d,const char*k){(void)d;(void)k;return NULL;}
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
static void owner_callback(void){int fault=ownerFault;ownerFault=0;switch(fault){case 1:GscItemMapBindingCancel();break;case 2:weaponRegistrationGuard.cancelled=1;break;case 3:gscTestItem.operation_id++;break;case 4:gscTestEntityMode=0;break;case 5:level.time++;break;case 6:(void)GscItemMapBindingAdopt();break;case 7:memcpy(mapSaved,&gscMapItems,sizeof(gscMapItems));GscMapItemReset();memcpy(&gscMapItems,mapSaved,sizeof(gscMapItems));break;}}
static int WeaponRegistrationPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int WeaponRegistrationProject(const WeaponRegistrationLease*l,int i,cod1WeaponRegistrationReceipt_t*out){(void)l;(void)i;(void)out;projectCalls++;fprintf(stderr,"unexpected projection beyond diagnosed admission\n");exit(2);}
static void GscTestError(char*out,size_t n,const char*s){if(out&&n)snprintf(out,n,"%s",s);}
#define CAR_Current ProbeCARCurrent
#include "registration_admission.inc"
#undef CAR_Current
static cod1AmmoRegistryReceipt_t input;
static cod1WeaponRegistrationReceipt_t output,before;
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,why);exit(1);}}
static int current(void*u){(void)u;currentCalls++;return 1;}
static void reset(void){
 memset(&gscItemMapBinding,0,sizeof(gscItemMapBinding));gscItemMapBindingSerial=0;gscItemMapBindingBusy=gscItemMapBindingCancelled=0;gscTestItemInitialization=0;ownerFault=resourceFault=resourceCalls=observedPrefix=0;markerCS[0]=0;memset(modelCS,0,sizeof(modelCS));
 memset(&level,0,sizeof(level));memset(&gscMapItems,0,sizeof(gscMapItems));memset(&gscTestItem,0,sizeof(gscTestItem));memset(&view,0,sizeof(view));
 memset(&weaponRegistrationGuard,0,sizeof(weaponRegistrationGuard));weaponRegistrationSerial=0;
 memset(&input,0,sizeof(input));input.registryRevision=7;input.descriptorFingerprint=CI_Fingerprint();weaponRegistrationRegistry=input;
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
static void running(void){view.state=GSC_SESSION_RUNNING;view.busy=1;gscTestItemInitialization=1;}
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
  else{ownerFault=kind;check(!GscTestItemCurrent(&saved),"late callback revocation/op/mode/time change refuses");}
  cases++;
 }
 for(kind=0;kind<16;kind++){
  initialized();switch(kind){case 0:running();break;case 1:gscTestItem.marker_ready=0;break;case 2:gscTestItem.owned=0;break;case 3:gscMapItems.registry.descriptorFingerprint++;break;case 4:metadataCurrent=0;break;case 5:strcpy(markerCS,"other owner");break;case 6:weaponRegistrationGuard.active=1;break;case 7:gscTestItem.operation_id=1;break;case 8:gscTestItem.registered[68]=1;break;case 9:gscTestItem.complete[68]=1;break;case 10:gscItemMapBindingSerial=UINT64_MAX;break;case 11:mapCurrent=0;break;case 12:ownerFault=1;break;case 13:ownerFault=6;break;case 14:ownerFault=5;break;case 15:ownerFault=7;break;}
  saved=gscTestItem;strcpy(cs,markerCS);check(!GscItemMapBindingAdopt()&&!gscItemMapBinding.active&&!gscItemMapBindingBusy&&!memcmp(&saved,&gscTestItem,sizeof(saved))&&!strcmp(cs,markerCS),"invalid/reentrant adoption cannot relabel journal or publish completion");cases++;
 }
 bound();check(GscMapItemStorageProtected(&gscItemMapBinding,sizeof(gscItemMapBinding))&&GscMapItemStorageProtected(&gscItemMapBindingSerial,sizeof(gscItemMapBindingSerial))&&GscMapItemStorageProtected(&gscItemMapBindingBusy,sizeof(gscItemMapBindingBusy)),"binding/serial/guard are protected private extents");cases++;
}

int main(void){WeaponRegistrationLease lease;GscSessionClockR50 clock;
 reset();check(GscMapItemOwner(0)&&GscTestItemCurrentClockChecked(&gscTestItem,1,input.descriptorFingerprint,&clock),"positive legacy and genuine-source map predicates");check(WeaponRegistrationBegin(&lease),"legacy admission control reaches scope");WeaponRegistrationEnd();cases++;
 reset();gscTestEntityMode=gscTestItem.mode=0;check(GscMapItemOwner(0)&&ProbeCARCurrent(&input),"independent map and authored metadata admission remain positive");refused("independent mode0 cannot use legacy registration reader");
 reset();gscTestEntityMode=0;check(GscMapItemOwner(0),"same map stays current");refused("legacy scene mode alone cannot grant independent host");
 reset();gscTestItem.mode=0;refused("host legacy mode alone cannot replace scene mode");
 reset();gscTestItem.owned=0;refused("metadata does not establish a registered scene owner");
 reset();view.state=GSC_SESSION_PREPARED;view.busy=0;check(GscMapItemOwner(1),"real map owner accepts prepared current state");refused("legacy completed-registration read requires RUNNING");
 reset();mapCurrent=0;refused("retired map still refuses");
 reset();metadataCurrent=0;refused("retired metadata still refuses");
 reset();gscTestStopRequested=1;refused("stopped Session still refuses");
 binding_cases();
 printf("REGISTRATION_ADMISSION_RESULT cases=%d passed independent_map_positive=1 reader_refuses=1 projection_calls=0 genuine_GAME=0\n",cases);return 0;
}

/* Admission-only diagnostic. Snapshot/map/module and CAR admission are
 * authored leaves. No registry/resource completion or independent owner is
 * manufactured. The post-admission projection leaf must remain unexecuted. */
#include "g_local.h"
#include "cod1_gsc/gsc_session.h"
#include "cod1_gsc/gsc_session_clock_r50.h"
#include "g_cod1_weapon_registration.h"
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
#include "item_identity.inc"
#include "registration_state.inc"
static int ProbeCARCurrent(const cod1AmmoRegistryReceipt_t*r){return metadataCurrent&&r->registryRevision==7;}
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
 printf("REGISTRATION_ADMISSION_RESULT cases=%d passed independent_map_positive=1 reader_refuses=1 projection_calls=0 genuine_GAME=0\n",cases);return 0;
}

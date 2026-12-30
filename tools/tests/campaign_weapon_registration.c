/* MSVC x86 isolated registration host. Use run_campaign_weapon_registration_test.py.
 * The private indices exercise separate configstring and resource namespaces. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_local.h"
#include "g_cod1_weapon_registration.h"
#include "cod1_gsc/gsc_session.h"
#include "cod1_gsc/gsc_session_clock_r50.h"
#include "gsc_host/g_cod1_campaign_config47.h"
#include "../qcommon/cod1_model_read.h"
#include "../qcommon/cod1_registration_read.h"
#include "../server/sv_cod1_model_configstring_r50.h"
#define CHECK(v) do { if(!(v)) {fprintf(stderr,"line %d: %s\n",__LINE__,#v);abort();} } while(0)
#include "host_support.inc"

struct GscSession {GscSessionSnapshot view;};
static GscSession session,*gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch,gscTestActorPrefixEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted,gscTestEntityMode;
static int gscTestDeleteTransactionsSelected;
static vmCvar_t gscTestEnabled,gscTestScript,gscTestEntities,gscTestAiArrays;
static vmCvar_t gscTestActorPrefix,gscTestDeleteTransactions;
vmCvar_t g_gametype;
level_locals_t level;
static gclient_t client;
static GscPlayerNativeHost playerHost;
uint64_t G_Cod1EntityMapEpoch(void){return gscTestMapEpoch;}
qboolean G_Cod1MapEntities(void){return qtrue;}
int G_Cod1EntityStorageProtected(const void *p,size_t n){return CAR_Overlap(p,n,&level,sizeof(level));}
const GscPlayerNativeHost *G_Cod1PlayerNativeHost(void){return &playerHost;}
#include "scene.inc"

static int probes,callbacks,reads,tamperAt,badAt,fault,phase,legacyScan,save;
static unsigned bank=77,installed;
static char modelNames[MAX_MODELS][MAX_QPATH],*models[MAX_MODELS];
static cod1AmmoRegistryReceipt_t registry,base;
static cod1WeaponRegistrationReceipt_t result,sentinel,reference;
static GscTestItemScene savedScene;
static int lookup(const char *name){return C1R50_FindModelConfigstring(models,MAX_MODELS,name);}
static int observe(void){
 ++reads;
 if(reads==tamperAt)cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
 return reads==badAt;
}
static int GscConfigInteger47(unsigned key){
 int v=key==C1CP47_F_ENABLE ? 1:key==C1CP47_F_MODE ? gscTestEntityMode:save;
 CHECK(key==C1CP47_F_ENABLE||key==C1CP47_F_MODE||key==C1CP47_K_SAVE);
 return observe()?v+1:v;
}
int trap_Cvar_VariableIntegerValue(const char *name){
 CHECK(!strcmp(name,COD1_AMBIENT_MODULE_CVAR));
 return observe()?0:3;
}
void trap_GetConfigstring(int index,char *text,int cap){
 const char *s;
 if(index==CS_COD1_ITEM_PRECACHE)s=savedScene.published;
 else{
  CHECK(index>CS_MODELS&&index<CS_MODELS+MAX_MODELS);
  s=models[index-CS_MODELS];
 }
 CHECK(s&&strlen(s)<(size_t)cap);
 if(observe())memset(text,'x',cap);
 else strcpy(text,s);
}
int trap_Cod1FindModelConfigstringR50(const char *name){
 if(observe())return MAX_MODELS;
 return legacyScan?-1:lookup(name);
}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t *in,cod1ModelResourceReference_t *out){
 int slot=lookup(in->name);
 CHECK(slot>0&&in->version==COD1_MODEL_RESOURCE_REFERENCE_VERSION&&in->bytes==sizeof(*in));
 if(in->operation==COD1_MODEL_RESOURCE_QUERY){
  CHECK(!in->slot&&!in->scene&&!in->serverId);
  *out=*in;out->slot=MAX_MODELS-slot;out->scene=bank;out->serverId=5;
 }else{
  CHECK(in->operation==COD1_MODEL_RESOURCE_VALIDATE&&in->slot==MAX_MODELS-slot);
  if(in->scene!=bank||in->serverId!=5)return COD1_PRECACHE_STALE;
  *out=*in;
 }
 if(observe())out->reserved=1;
 return 1;
}
static int observeRegistry(const cod1AmmoRegistryReceipt_t *r){
 ++probes;return CAR_Current(r);
}
#define CAR_Current(r) observeRegistry(r)
#include "gsc_host/g_cod1_weapon_registration.inc"
#undef CAR_Current

static int originalRoot,reprimes,revocations;
static const char *originalToken;
static int owner(void *context){
 CHECK(context==&session);++callbacks;
 if(callbacks!=phase)return 1;
 switch(fault){
 case 1:return 0;
 case 2:return 2;
 case 3:++level.time;break;
 case 4:++session.view.logical_ms;break;
 case 5:++gscTestItem.operation_id;break;
 case 6:gscTestItem.complete[1]=0;break;
 case 7:gscTestItem.published[5]^=1;break;
 case 8:++bank;break;
 case 9:cwDefs[47].text[CW_TEXT_SIZE-1]^=1;break;
 case 10:registry.registryRevision++;break;
 case 11:CHECK(!G_Cod1WeaponRegistrationCurrent(&reference));break;
 case 12:gscTestStopRequested=1;break;
 case 13:save=1;break;
 case 14:gscTestMapEpoch++;break;
 case 15:session.view.error[0]='x';break;
 case 16:session.view.session_id++;break;
 case 17:gscTestItem.registered[2]=0;break;
 case 18:gscTestItemBusy=1;break;
 case 19:registry.weapons[1].cwIndex++;break;
 case 20:++gscTestItem.incarnation;break;
 case 21:++gscTestItem.epoch;break;
 case 22:++gscTestItem.module_id;break;
 case 23:++gscTestItem.map_epoch;break;
 case 24:++gscTestItem.registry_revision;break;
 case 25:gscTestItem.session=NULL;break;
 case 26:originalRoot=cwFamilyRoot[47];cwFamilyRoot[47]=(originalRoot+1)%48;break;
 case 27:originalToken=cwDefs[47].value[0];cwDefs[47].value[0]=cwDefs[0].text;break;
 case 28:cwRegistryMutationDepth=1;break;
 case 29:carCurrentCache.receipt.metadataFingerprint^=1;break;
 case 30:carCurrentCache.valid=0;carCurrentCache.owners[47]=CW_Get(0);break;
 case 31:CHECK(G_Cod1AcceptRegistrationReads(0,0,0)==-1);tamperAt=reads+1;break;
 case 32:carCurrentCache.owners[47]=CW_Get(0);break;
 case 33:carCurrentCache.roots[47]^=1;break;
 case 34:carCurrentCache.definitions[47].complement^=1;break;
 case 35:++gscTestItem.id;break;
 case 36:gscTestItem.owned=0;break;
 default:abort();
 }
 return 1;
}
static int ready(void *unused){return 1;}
static void install(void){
 cwTableHost_t reader={NULL,ready,WRList,WRRead};
 cod1ItemState_t state={0};
 load();CHECK(CW_LoadOriginalTable(&reader)==48&&CW_Count()==48&&CAR_Build(&base));
 level.clients=&client;level.maxclients=1;g_gametype.integer=GT_SINGLE_PLAYER;
 savedScene.owned=savedScene.marker_ready=savedScene.module_ready=1;
 savedScene.mode=gscTestEntityMode=43;
 savedScene.epoch=state.epoch=((uint64_t)3<<32)|1;
 savedScene.module_id=3;savedScene.map_epoch=77;savedScene.incarnation=1;
 savedScene.id=gscTestId=55;savedScene.session=gscTestSession=&session;
 savedScene.operation_id=state.operation_id=223;
 savedScene.fingerprint=state.fingerprint=base.descriptorFingerprint;
 savedScene.registry_revision=base.registryRevision;
 for(int k=1;k<=CW_Count();++k){
  cod1ItemDescriptor_t item;
  CHECK(CI_Descriptor(k,&item)&&item.dynamic);
  state.registered[k]=savedScene.complete[k]=savedScene.registered[k]=1;
  for(int m=0;m<2;++m)if(item.model_present[m]&&item.models[m][0]&&!lookup(item.models[m])){
   CHECK(++installed<MAX_MODELS);
   models[installed]=modelNames[installed];
   strcpy(models[installed],item.models[m]);
  }
 }
 CHECK(CI_EncodeState(savedScene.published,sizeof(savedScene.published),&state));
 memset(&sentinel,0x6a,sizeof(sentinel));
}
static int offer(int marker,int version,int bytes){
 return G_Cod1AcceptRegistrationReads(CS_COD1_ITEM_PRECACHE+marker,
  COD1_MODEL_RESOURCE_REFERENCE_VERSION+version,sizeof(cod1ModelResourceReference_t)+bytes);
}
static void reset(int negotiated){
 dllEntry(NULL);
 CHECK(!G_Cod1RegistrationReadsActive());
 if(negotiated){
  CHECK(offer(0,0,0)==COD1_REGISTRATION_READ_API&&!G_Cod1RegistrationReadsActive());
  CHECK(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS,MAX_QPATH)==COD1_MODEL_READ_API);
  CHECK(G_Cod1RegistrationReadsActive());
 }
 gscTestItem=savedScene;registry=base;gscTestMapEpoch=savedScene.map_epoch;
 level.time=690;session.view.logical_ms=590;
 session.view.session_id=gscTestId;session.view.state=GSC_SESSION_RUNNING;session.view.error[0]=0;
 save=gscTestItemBusy=gscTestStopRequested=0;bank=77;
 probes=reads=callbacks=phase=fault=legacyScan=tamperAt=badAt=0;
 result=sentinel;
}
static void run(int index,int accept){
 char error[128]={0};
 int ok=G_Cod1ReadWeaponRegistration(&registry,index,&result,error,sizeof(error),owner,&session);
 CHECK(ok==accept&&!weaponRegistrationGuard.active&&!weaponRegistrationGuard.cancelled);
 CHECK(!!error[0]==!accept);
 if(!accept)CHECK(!memcmp(&sentinel,&result,sizeof(result)));
 else CHECK(callbacks==2&&result.selectedCAPIndex==index&&result.count>=1);
}
int main(void){
 int linked=0,allReads=0,before=0,after=0,chosen=0,negative=0;
 install();reset(1);
 CHECK(offer(1,0,0)==-1&&!G_Cod1RegistrationReadsActive());
 CHECK(offer(0,1,0)==-1&&!G_Cod1RegistrationReadsActive());
 CHECK(offer(0,0,-1)==-1&&!G_Cod1RegistrationReadsActive());
 CHECK(offer(0,0,0)==COD1_REGISTRATION_READ_API&&G_Cod1RegistrationReadsActive());
 CHECK(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS-1,MAX_QPATH)==-1&&!G_Cod1RegistrationReadsActive());
 for(int k=1;k<=CW_Count();++k){
  reset(0);run(k,1);
  int steps=reads;
  before+=probes;reference=result;
  linked+=result.count>1;
  if(!chosen&&result.rows[0].models[0].configstringSlot>0){chosen=k;allReads=steps;}
  reset(1);run(k,1);
  CHECK(reads==steps&&probes==6&&!memcmp(&reference,&result,sizeof(reference)));
  after+=probes;probes=0;reads=0;
  CHECK(G_Cod1WeaponRegistrationCurrent(&result)&&probes==2&&reads*3==steps);
 }
 CHECK(chosen&&linked&&before>after);
 reset(0);legacyScan=1;run(chosen,1);reference=result;
 CHECK(reads>=allReads);
 for(int fast=0;fast<=1;fast++){
  for(int i=1;i<=allReads;i++){
   reset(fast);badAt=i;run(chosen,0);CHECK(reads==i);++negative;
   {
    int per=allReads/3;
    CHECK(per>0&&per*3==allReads);
    reset(fast);tamperAt=i;run(chosen,0);
    /* Even a provider violating the paired read contract cannot get
     * a changed final definition past the exit of a projection. */
    CHECK(reads==(fast?((i+per-1)/per)*per:i));++negative;
    cwDefs[47].text[CW_TEXT_SIZE-1]^=1;CHECK(CAR_Current(&base));
   }
  }
  for(int j=1;j<=2;j++)for(int k=1;k<=19;k++){
   reset(fast);phase=j;fault=k;run(chosen,0);
   CHECK(callbacks==j);++negative;
   if(k==9){cwDefs[47].text[CW_TEXT_SIZE-1]^=1;CHECK(CAR_Current(&base));}
  }
  for(int j=1;j<=2;j++)for(int k=20;k<=36;k++){
   reset(fast);phase=j;fault=k;
   if(k==30||(k>=32&&k<=34)){
    /* Owner can expose an invalid private comparison image. A fresh
     * CAR_Current must rebuild it before the next projection publishes. */
    run(chosen,1);CHECK(!memcmp(&reference,&result,sizeof(reference)));
    CHECK(carCurrentCache.valid&&CAR_CacheMatches()&&carCurrentCache.owners[47]==CW_Get(47));
    ++reprimes;continue;
   }
   run(chosen,0);CHECK(callbacks==j);++negative;
   if(k==26)cwFamilyRoot[47]=originalRoot;
   if(k==27)cwDefs[47].value[0]=originalToken;
   if(k==28)cwRegistryMutationDepth=0;
   if(k==29)carCurrentCache.receipt.metadataFingerprint^=1;
   if(k==31){
    CHECK(!G_Cod1RegistrationReadsActive()&&reads==tamperAt);
    cwDefs[47].text[CW_TEXT_SIZE-1]^=1;++revocations;
   }
   CHECK(CAR_Current(&base));
  }
  reset(fast);run(chosen,1);CHECK(!memcmp(&reference,&result,sizeof(reference)));
  ++bank;CHECK(!G_Cod1WeaponRegistrationCurrent(&reference));
  callbacks=0;run(chosen,1);CHECK(result.rows[0].models[0].resource.scene==bank);
  ++level.time;++session.view.logical_ms;CHECK(G_Cod1WeaponRegistrationCurrent(&result));
  reset(fast);run(0,0);run(49,0);
  CHECK(!G_Cod1WeaponRegistrationCurrent(&weaponRegistrationStage));
  CHECK(!G_Cod1ReadWeaponRegistration(&registry,chosen,&weaponRegistrationFresh,NULL,0,owner,&session));
  CHECK(!G_Cod1ReadWeaponRegistration(&registry,chosen,&result,(char*)&result,1,owner,&session));
  CHECK(!G_Cod1ReadWeaponRegistration(&carCurrentCache.receipt,chosen,&result,NULL,0,owner,&session));
  CHECK(!G_Cod1ReadWeaponRegistration(&registry,chosen,&result,(char*)&carCurrentCache,1,owner,&session));
  CHECK(!memcmp(&sentinel,&result,sizeof(result))&&!callbacks);
 }
 CHECK(reprimes==16&&revocations==4);
 printf("revalidated %d changed images, %d revoked readers\n",reprimes,revocations);
 printf("PASS 48 rows, %d linked, %u models, CAR %d -> %d, %d imports, %d injected failures\n",
        linked,installed,before,after,allReads,negative);
 return 0;
}

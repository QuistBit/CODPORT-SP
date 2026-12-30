/* Actual turret row/thread certificate and shared registration owner.
 * Session/map/module/CAR metadata/resource/privacy and allocation are authored
 * boundaries; not a genuine constructor, posed turret or campaign proof. */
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
static unsigned allocationGeneration=3;
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){memset(out,0,sizeof(*out));out->epoch=17;out->slot=(unsigned)(e-g_entities);out->generation=allocationGeneration;return e->inuse;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==17&&r->slot<MAX_GENTITIES&&r->generation==allocationGeneration&&g_entities[r->slot].inuse;}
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
static void thread_inject(int);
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
static void owner_callback(void){int fault=ownerFault;ownerFault=0;if(fault>=100){thread_inject(fault-100);return;}switch(fault){case 1:GscItemMapBindingCancel();break;case 2:weaponRegistrationGuard.cancelled=1;break;case 3:gscTestItem.operation_id++;break;case 4:gscTestEntityMode=0;break;case 5:level.time++;break;case 6:(void)GscItemMapBindingAdopt();break;case 7:memcpy(mapSaved,&gscMapItems,sizeof(gscMapItems));GscMapItemReset();memcpy(&gscMapItems,mapSaved,sizeof(gscMapItems));break;}}
static int WeaponRegistrationPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}

static void GscTestError(char*out,size_t n,const char*s){if(out&&n)snprintf(out,n,"%s",s);}
#define CAR_Current ProbeCARCurrent
#include "registration_admission.inc"
#undef CAR_Current
static cod1AmmoRegistryReceipt_t input;
static cod1WeaponRegistrationReceipt_t output,before;
static void check(int ok,const char*why){if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,why);exit(1);}}
static int current(void*u){(void)u;currentCalls++;return 1;}
static void reset(void){fixtureRevision=7;allocationGeneration=3;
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

#include "g_cod1_turret_factory.h"
#include "bg_cod1_turret_spawn_resources14.h"
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int GscTurretPrecachePrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int freeCalls;
int trap_Cod1DObjFree(const cod1DObjFree_t*q){(void)q;freeCalls++;return COD1_DOBJ_UNAVAILABLE;}
#include "factory_production.inc"
static GscEntityRef wanted,afterWanted;static GscTurretFactoryRow afterRow;static gentity_t afterBody;
static GscEntityExecutionCertificate certificate,outputCertificate,outputBefore;
static int injected;
static void thread_inject(int kind){GscTurretFactoryRow*r=gscFactoryTurrets;injected=1;
 switch(kind){
 case 1:r->serial++;break;case 2:r->program++;break;case 3:g_entities[MAX_CLIENTS].r.linkcount++;break;
 case 4:GscItemMapBindingCancel();break;case 5:allocationGeneration++;break;case 6:g_entities[MAX_CLIENTS].inuse=0;break;
 case 7:wanted.slot++;g_entities[wanted.slot].inuse=1;break;case 8:r->committed=0;break;
 case 9:r->modelChanging=1;break;case 10:gscTestId++;break;case 11:level.time++;break;case 12:fixtureRevision++;break;
 case 13:gscTestStopRequested=1;break;
#ifndef C1_EXPECT_OLD_THREAD
 case 14:r->itemOwnerSerial++;break;case 15:r->itemOwnerKind=C1_ITEM_OWNER_LEGACY;break;
#endif
 case 16:gscTestItem.incarnation++;break;case 17:r->controls[0]=7;break;case 18:gscTestItem.operation_id++;break;
 case 19:g_entities[MAX_CLIENTS+1].health++;break;
 }
 afterWanted=wanted;afterRow=*r;afterBody=g_entities[MAX_CLIENTS];
}
static void setup(int legacy){GscTurretFactoryRow*r;gentity_t*e;
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));
 if(legacy){initialized();gscMapItems.selected=0;running();}else map_vm();
 check(publish_name("authored_weapon")&&gscTestItem.complete[1],"real dynamic publisher completes row resource");
 r=gscFactoryTurrets;e=g_entities+MAX_CLIENTS;e->inuse=1;e->s.number=MAX_CLIENTS;check(G_Cod1EntityCapture(e,&wanted),"authored allocation lease");
 r->present=r->committed=1;r->serial=8;r->program=11;r->session=gscTestSession;r->sessionId=gscTestId;r->owner=wanted;
 r->registry=CW_RegistryRevision();r->resource=&weapon;r->definitionBytes=weapon;r->itemEpoch=gscTestItem.epoch;r->itemIncarnation=gscTestItem.incarnation;
#ifndef C1_EXPECT_OLD_THREAD
 r->itemOwnerKind=gscTestItem.owner_kind;r->itemOwnerSerial=gscTestItem.owner_serial;
#endif
 r->spawn.contents=0x200004;r->spawn.mins[0]=r->spawn.mins[1]=-32;r->spawn.maxs[0]=r->spawn.maxs[1]=32;r->spawn.maxs[2]=56;r->spawn.health=1;r->spawn.damage=2;
 e->classname="misc_turret";e->r.contents=r->spawn.contents;e->r.linked=1;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->takedamage=1;e->health=1;e->damage=2;
 e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_INTERPOLATE;memcpy(e->r.mins,r->spawn.mins,12);memcpy(e->r.maxs,r->spawn.maxs,12);
 gscFactoryTurretBusy=gscFactoryTurretCancelled=freeCalls=injected=0;check(GscTurretFactoryBody(r),"actual stable body accepts bound fixture row");
 afterWanted=wanted;afterRow=*r;afterBody=*e;memset(&outputCertificate,0xa5,sizeof(outputCertificate));outputBefore=outputCertificate;
}
static void refused(const char*why){check(!G_Cod1TurretFactoryThreadRead(&wanted,&outputCertificate)&&!memcmp(&outputBefore,&outputCertificate,sizeof(outputBefore)),why);check(!freeCalls,"readonly certificate never reaches DObj backend");}
static void preserved(void){check(!memcmp(gscFactoryTurrets,&afterRow,sizeof(afterRow))&&!memcmp(g_entities+MAX_CLIENTS,&afterBody,sizeof(afterBody))&&!memcmp(&wanted,&afterWanted,sizeof(wanted)),"certificate cannot overwrite callback row/body/borrowed-ref mutation");}
int main(void){
#ifdef C1_EXPECT_OLD_THREAD
 setup(0);GscItemMapBindingCancel();check(G_Cod1TurretFactoryThreadRead(&wanted,&certificate),"old pure row grants certificate after actual journal binding cancellation");cases=1;
#else
 int i;uint64_t token;
 setup(0);check(G_Cod1TurretFactoryThreadRead(&wanted,&certificate)&&certificate.serial==8&&!memcmp(&wanted,&certificate.owner,sizeof(wanted))&&certificate.current(&certificate.owner,certificate.serial),"actual map-owned row and thread current certificate");cases++;
 token=gscTestItem.owner_serial;view.busy=0;check(GscItemMapStartupHost(token)&&GscItemMapStartupClose(token,1),"real item startup closes");level.time=view.last_host_ms=950;view.logical_ms=50;check(certificate.current(&certificate.owner,certificate.serial),"normal late readonly certificate survives closed initialization");cases++;
 GscItemMapBindingCancel();check(!certificate.current(&certificate.owner,certificate.serial),"old certificate expires with real owner cancellation");refused("fresh certificate also refuses cancelled binding");cases++;
 setup(0);GscTestItemReset();refused("actual journal reset invalidates row");cases++;
 setup(0);gscFactoryTurrets[0].itemOwnerSerial++;refused("row binding serial must match");cases++;
 setup(0);gscFactoryTurrets[0].itemOwnerKind=C1_ITEM_OWNER_LEGACY;refused("row cannot fall back to a legacy kind");cases++;
 for(i=1;i<=18;i++){setup(0);ownerFault=100+i;refused("final actual owner callback revokes copied row/entity certificate");check(injected,"real CAR callback reached");preserved();cases++;}
 setup(0);ownerFault=119;check(G_Cod1TurretFactoryThreadRead(&wanted,&certificate)&&injected&&g_entities[MAX_CLIENTS+1].health==1,"unrelated entity is outside this certificate owner");preserved();cases++;
 setup(1);check(G_Cod1TurretFactoryThreadRead(&wanted,&certificate),"legacy completed row remains valid");cases++;
 gscTestItemInitialization=0;check(certificate.current(&certificate.owner,certificate.serial),"legacy completed read is independent of initialization flag");cases++;
 setup(0);check(!G_Cod1TurretFactoryThreadRead(&wanted,(GscEntityExecutionCertificate*)gscFactoryTurrets)&&!memcmp(gscFactoryTurrets,&afterRow,sizeof(afterRow)),"certificate output cannot overwrite private row");cases++;
 setup(0);{GscItemMapBinding b=gscItemMapBinding;check(!G_Cod1TurretFactoryThreadRead(&wanted,(GscEntityExecutionCertificate*)&gscItemMapBinding)&&!memcmp(&b,&gscItemMapBinding,sizeof(b)),"certificate output cannot overwrite shared binding");}cases++;
 setup(0);check(G_Cod1TurretFactoryThreadRead(&wanted,&certificate)&&!certificate.current(&certificate.owner,certificate.serial+1),"wrong certificate serial refuses");cases++;
#endif
 printf("THREAD_OWNER_RESULT cases=%d passed control=%d actual_journal=1 genuine_GAME=0 row_bytes=%u entity_bytes=%u journal_bytes=%u\n",cases,
#ifdef C1_EXPECT_OLD_THREAD
 1,
#else
 0,
#endif
 (unsigned)sizeof(GscTurretFactoryRow),(unsigned)sizeof(gentity_t),(unsigned)sizeof(GscTestItemScene));return 0;
}

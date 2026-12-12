/* Active server loaders under a bounded read-only clip source. No level is running. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <io.h>
#include <fcntl.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_actor.h"
#include "cod1_actor_generic_flagged14.h"
#include "cod1_actor_generic_frequency14.h"
#include "cod1_actor_flagged_clock14.h"
#include "bg_cod1_actor_look14.h"
#include "cod1_actor_current_root14.h"
#include "cod1_actor_unmounted_tree14.h"
#define COD1_TOWER_GREETING
#include "cod1_actor_scripted_bank14.h"
#include "g_cod1_campaign_lane47.h"
#define CHECK(v) do{if(!(v)){fprintf(stderr,"%d %s\n",__LINE__,#v);exit(1);}}while(0)
#define Q_stricmp _stricmp
#include "g_cod1_actor_bootstrap.h"
#include "g_cod1_declaration_trees.h"
#include "g_cod1_campaign_config47.h"
static uint64_t cod1EntityEpoch,cod1TurretAnimationReceipt;
static int cod1EntityActive=1,cod1NativeAnimEnabled,cod1NativeDObjEnabled,atrCurrent;
static unsigned char atr[90000];
static void*cod1TurretAnimationATR[]={atr};
static size_t cod1TurretAnimationATRBytes[1];
static int TurretAnimationBanks(void){return atrCurrent;}
static int reads,opens,closed,hook,reading,failAt,selected;
static vmCvar_t gameMode;
level_locals_t level;
#define g_gametype gameMode
#define G_Cod1MapEntities() 1
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
#define ActorOverlap C1ANC14_Overlap
#define ActorJumperReset() ((void)0)
#define ActorFaceFrameReset() ((void)0)
#define ActorFaceTagReset() ((void)0)
#define G_Cod1ActorJumperScriptedResourcesLoad() (abort(),0)
#define TrainingRigPlaybackLoad() (abort(),0)
int trap_Cvar_VariableIntegerValue(const char*key){
 CHECK(!strncmp(key,"g_cod1Native",12));return 1;
}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
static void readHook(void);
static unsigned char *data;
static unsigned length;
int trap_FS_FOpenFile(const char*name,fileHandle_t*f,fsMode_t mode){
 CHECK(!data&&mode==FS_READ&&!strncmp(name,"xanim/",6));
 ++opens;if(failAt==opens){*f=0;return -1;}
 printf("@%s\n",name);fflush(stdout);
 CHECK(fread(&length,4,1,stdin)==1&&length>8&&length<=C1AR14_CLIP_LIMIT);
 data=malloc(length);CHECK(data&&fread(data,1,length,stdin)==length);
 *f=1;return (int)length;
}
void trap_FS_Read(void*b,int n,fileHandle_t f){
 CHECK(f==1&&data&&n==(int)length);memcpy(b,data,n);reads++;
 if(hook&&reads==hook)readHook();
}
void trap_FS_FCloseFile(fileHandle_t f){CHECK(data&&f==1);free(data);data=NULL;++closed;}
#include "base.inc"
#include "banks.inc"
static GscSession*gscTestSession;
static uint64_t gscTestId;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static int GscVehicleMapCurrent(uint64_t epoch){return epoch==77&&!level.spawning;}
static void GscConfigString47(unsigned key,char*out,size_t cap){
 snprintf(out,cap,"%s",key==C1CP47_K_FLOAT32_RANDOMFLOAT?"0":"");
}
#include "routes.inc"
int (*bankCertificate(void))(uint64_t){return GscCampaignProgramCurrent;}
extern GscSession*compileBank(uint64_t*);
extern void replaceBank(GscSession*,uint64_t*);
extern void wrongMap(GscSession*,uint64_t,uint64_t,size_t);
static int live=1,action,reenter,probes;
static int current(void*u,uint64_t epoch,uint64_t receipt){
 ++probes;
 if(reenter&&gscTestSession){
  reenter=0;
  CHECK(!gsc_session_destroy(gscTestSession,NULL,0));
 }
 return live&&epoch==77&&receipt==89;
}
static void readHook(void){
 if(action==1){
  CHECK(!GscLoadPlacedBanks()&&!G_Cod1ActorPlacedCurrentResourcesLoad());
  ++reading;
 }else if(action==2)gscTestStopRequested=1;
 else if(action==3)++cod1TurretAnimationReceipt;
 else if(action==4){
  CHECK(gsc_session_destroy(gscTestSession,NULL,0));
  gscTestSession=NULL;
 }
}
static void reset(void){
 CHECK(!cod1GenericLookBusy&&!cod1GenericOperation.busy&&!cod1LocoResources.busy&&!cod1LocoStage);
 CHECK(!cod1FaceResources.busy&&!cod1ScriptedResources.busy&&!data&&reads==closed);
 ActorLocomotionReset();ActorFaceReset();
 C1AUT14_Free(&cod1GenericUnmountedBank);cod1GenericLookEpoch=0;++cod1GenericLookRevision;
 cod1GenericEpoch=cod1GenericReceipt=0;cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
 cod1GenericMapPeer=0;memset(&cod1GenericMapOwner,0,sizeof(cod1GenericMapOwner));
 memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));memset(cod1GenericNames,0,sizeof(cod1GenericNames));
 cod1NativeAnimEnabled=cod1NativeDObjEnabled=0;level.restarted=gscTestStopRequested=0;failAt=hook=action=0;atrCurrent=1;
}
static void verify(const char*label,int start){
 C1LocoResources*b=&cod1LocoResources;unsigned borrowed=0;
 CHECK(ActorScriptedReady(cod1EntityEpoch)&&b->epoch==cod1EntityEpoch&&!b->busy);
 CHECK(cod1GenericTopology.count==C1GA_COUNT&&b->metadataRanges.count==C1GA_COUNT&&b->count);
 for(unsigned j=0;j<b->count;j++){
  unsigned k=b->ordinals[j];C1LocoLeaf*l=b->leaf+k;
  CHECK(l->metadata&&l->metadata==b->metadata[k]&&C1AGM14_Valid(l->metadata));
  CHECK(l->body&&l->root&&l->body->frames==l->root->frames&&l->metadata->frequency==b->frequency[k]);
  borrowed+=l->borrowed;
  int script=ActorScriptedIndex(k);
  if(script>=0)CHECK(l->borrowed&&l->root==cod1ScriptedResources.bank.root[script]&&l->body==cod1ScriptedResources.bank.body[script]);
 }
 CHECK(b->leaf[899].borrowed&&b->leaf[900].borrowed);
 CHECK(!b->metadata[899]->loop&&b->metadata[900]->loop);
 int old=opens;const void*body=b->leaf[899].body;
 CHECK(GscLoadPlacedBanks()&&opens==old&&body==b->leaf[899].body);
 printf("mode=%s reads=%d cells=%u borrowed=%u owned=%u authored=%u warm=0\n",label,reads-start,b->count,borrowed,b->count-borrowed,b->authored);
}
static void fresh(void){
 memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));
 gscTestEarlyProgram.epoch=77;gscTestEarlyProgram.receipt=89;gscTestEarlyProgram.current=current;
 gscTestEarlyProgram.attempted=1;
 for(unsigned i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++)
  GscConfigString47(gscEarlyKeys[i],gscTestEarlyProgram.values[i],MAX_CVAR_VALUE_STRING);
 cod1TurretAnimationReceipt=atrCurrent=0;
 gscVehicleFramesSelected=gscTestPreparingEarly=1;
 gscTestSession=compileBank(&gscTestId);CHECK(gscTestSession);
 gscTestEarlyProgram.id=gscTestId;gscTestEarlyProgram.prepared=1;gscTestPreparingEarly=0;
 CHECK(GscTestEarlyPending()&&GscTestEarlyCurrent());
}
static void retire(void){
 CHECK(!cod1PlacedBankBusy);
 CHECK(gsc_session_destroy(gscTestSession,NULL,0));gscTestSession=NULL;gscTestId=0;reset();
}
static GscAnimationCatalogEntry reference[C1GA_COUNT];
static c1agt14Definition_t definitions[C1GA_COUNT];
static c1agf14Topology_t topology;
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 FILE*f=fopen("../../iteration-0418/human.atr","rb");CHECK(f);
 cod1TurretAnimationATRBytes[0]=fread(atr,1,sizeof(atr),f);CHECK(feof(f));fclose(f);
 level.spawning=1;gameMode.integer=GT_SINGLE_PLAYER;cod1EntityEpoch=77;
 CHECK(C1CP47_OwnerArm(&gscCampaignOwner47,77,0));
 CHECK(C1CP47_OwnerAdmit(&gscCampaignOwner47,77,"pathfinder","pathfinder",1,1,0,0,0,0,0));
 CHECK(C1CP47_OwnerActivate(&gscCampaignOwner47,77,"pathfinder",1,1,0,0,1)&&GscCampaignLane47()==1);
 CHECK(!G_Cod1GscFeature47(C1CP47_F_RIGS)&&!G_Cod1GscFeature47(C1CP47_F_PLACED_STATE));
 cod1TurretAnimationReceipt=22;atrCurrent=1;
 CHECK(GscLoadPlacedBanks());verify("legacy",0);
 CHECK(cod1GenericEpoch==77&&cod1GenericReceipt==22&&!cod1GenericMapOwner.program);
 memcpy(reference,cod1GenericNames,sizeof(reference));memcpy(definitions,cod1GenericDefinitions,sizeof(definitions));
 topology=cod1GenericTopology;reset();
 /* Keep the peer present at entry, test equal-count but different final name. */
 fresh();
 int start=reads;
 uint64_t token=G_Cod1GscTestEarlyProgramIdentity(77,89);
 cod1ActorBankOwner_t b={77,89,gscTestId,token};
 CHECK(token&&G_Cod1GscPreparedBankCurrent(&b,C1GA_COUNT-1));
 cod1TurretAnimationReceipt=token;atrCurrent=1;
 size_t pos=reference[C1GA_COUNT-1].source_offset;
 CHECK(pos<cod1TurretAnimationATRBytes[0]);
 unsigned char before=atr[pos];atr[pos]=before=='Z'?'Q':'Z';
 char why[256];
 GscAnimationCatalog*other=gsc_animation_catalog_parse("generic_human",atr,cod1TurretAnimationATRBytes[0],why,sizeof(why));
 CHECK(other&&gsc_animation_catalog_count(other)==C1GA_COUNT-1);
 gsc_animation_catalog_free(other);
 CHECK(!GscLoadPlacedBanks()&&!cod1GenericMapOwner.program&&!cod1GenericMapPeer&&start==reads);
 atr[pos]=before;
 CHECK(GscLoadPlacedBanks()&&cod1GenericMapPeer==token);
 verify("joint",start);
 CHECK(G_Cod1ActorPlacedMapDataCurrent(&b,C1GA_COUNT-1)&&!G_Cod1ActorPlacedMapDataCurrent(&b,C1GA_COUNT));
 CHECK(!memcmp(reference,cod1GenericNames,sizeof(reference))&&!memcmp(definitions,cod1GenericDefinitions,sizeof(definitions)));
 CHECK(!memcmp(&topology,&cod1GenericTopology,sizeof(topology))&&!ActorGenericBuild()&&!ActorLocomotionReady(77));
 CHECK(!cod1GenericEpoch&&!cod1GenericReceipt&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
 ++cod1TurretAnimationReceipt;
 CHECK(!GscLoadPlacedBanks()&&!G_Cod1ActorPlacedMapDataCurrent(&b,C1GA_COUNT-1));
 cod1TurretAnimationReceipt=token;atrCurrent=0;
 CHECK(!GscLoadPlacedBanks()&&!G_Cod1ActorPlacedMapDataCurrent(&b,C1GA_COUNT-1));
 atrCurrent=1;
 GscSessionSnapshot snap;CHECK(gsc_session_snapshot(gscTestSession,&snap));
 level.spawning=0;
 CHECK(GscTestEarlyConsume(&snap,gscTestId,0,0)&&G_Cod1ActorPlacedMapDataCurrent(&b,C1GA_COUNT-1));
 CHECK(!G_Cod1GscPreparedBankCurrent(&b,C1GA_COUNT-1)&&reads==start+263);
 level.spawning=1;retire();
 fresh();start=reads;cod1TurretAnimationReceipt=22;atrCurrent=1;hook=reads+1;action=3;
 CHECK(!GscLoadPlacedBanks()&&reads==hook&&reads==closed&&!cod1GenericLookEpoch);
 retire();
 printf("joint=1 mismatch=refused changed=refused consumed=1 equal=1 oldPermit=0\n");
 memset(atr,0xff,sizeof(atr));cod1TurretAnimationATRBytes[0]=0;
 fresh();
 start=reads;
 CHECK(G_Cod1GscTestPreparePlacedResources()&&reads==start&&!cod1GenericMapOwner.program);
 token=G_Cod1GscTestEarlyProgramIdentity(77,89);
 CHECK(token);wrongMap(gscTestSession,gscTestId,token,C1GA_COUNT-1);
 b.id=gscTestId;b.program=token;
 CHECK(G_Cod1GscPreparedBankCurrent(&b,C1GA_COUNT-1));
 cod1TurretAnimationReceipt=token;CHECK(!GscLoadPlacedBanks()&&reads==start);cod1TurretAnimationReceipt=0;
 hook=reads+1;action=1;
 int count=probes;
 CHECK(GscLoadPlacedBanks()&&reading==1);
 int cold=probes-count;count=probes;
 verify("session",start);
 int warm=probes-count;CHECK(warm<cold&&warm>0);
 uint64_t stamp=cod1GenericMapOwner.program;cod1GenericMapOwner.program++;
 CHECK(!GscLoadPlacedBanks());cod1GenericMapOwner.program=stamp;
 CHECK(!memcmp(reference,cod1GenericNames,sizeof(reference))&&!memcmp(definitions,cod1GenericDefinitions,sizeof(definitions)));
 CHECK(!memcmp(&topology,&cod1GenericTopology,sizeof(topology)));
 CHECK(!ActorGenericBuild()&&!ActorLocomotionReady(77)&&!cod1GenericEpoch&&!cod1GenericReceipt&&!cod1TurretAnimationReceipt&&
       ActorGenericMapMatches(&b)&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
 CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad());
 cod1TurretAnimationReceipt=token;atrCurrent=1;
 CHECK(!ActorGenericBuild()&&!GscLoadPlacedBanks());cod1TurretAnimationReceipt=atrCurrent=0;
 CHECK(gsc_session_snapshot(gscTestSession,&snap));
 level.spawning=0;
 CHECK(GscTestEarlyConsume(&snap,gscTestId,0,0));
 CHECK(GscCampaignProgramCurrent(77)&&!G_Cod1GscPreparedBankCurrent(&b,C1GA_COUNT-1));
 level.spawning=1;CHECK(!GscLoadPlacedBanks()&&reads==start+263);retire();
 printf("entries=%u equal=1 collision=refused oldPermit=0 consumed=1 nested=%d coldOwnerCalls=%d warmOwnerCalls=%d\n",C1GA_COUNT-1,reading,cold,warm);
 CHECK(reads==opens&&reads==closed);
 printf("reads=%d closes=%d\n",reads,closed);
 return 0;
}

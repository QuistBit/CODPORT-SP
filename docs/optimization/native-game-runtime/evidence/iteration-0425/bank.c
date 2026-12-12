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
#define GSC_RUNTIME_CALLOC calloc
#define GSC_RUNTIME_FREE free
#define Cod1ModelStringOverlap C1ANC14_Overlap
#define str_copy(b,n,s) snprintf(b,n,"%s",s)
#include "gsc_animation_catalog.inc"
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
#define GscTestEarlyPending() selected
#define GscTestEarlyCurrent() selected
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
#include "routes.inc"
static int action;
static void readHook(void){
 if(action==1){
  CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad());
  ++reading;
 }else if(action==2)++cod1GenericLookRevision;
 else if(action==3)atrCurrent=0;
 else if(action==4)level.restarted=1;
 else if(action==5)++cod1TurretAnimationReceipt;
}
static void reset(void){
 CHECK(!cod1GenericLookBusy&&!cod1GenericOperation.busy&&!cod1LocoResources.busy&&!cod1LocoStage);
 CHECK(!cod1FaceResources.busy&&!cod1ScriptedResources.busy&&!data&&reads==closed);
 ActorLocomotionReset();ActorFaceReset();
 C1AUT14_Free(&cod1GenericUnmountedBank);cod1GenericLookEpoch=0;++cod1GenericLookRevision;
 cod1GenericEpoch=cod1GenericReceipt=0;cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
 level.restarted=0;failAt=hook=action=0;atrCurrent=1;
}
static void route(const char*name,int init){
 uint64_t epoch=++cod1EntityEpoch;
 CHECK(C1CP47_OwnerArm(&gscCampaignOwner47,epoch,0));
 CHECK(C1CP47_OwnerAdmit(&gscCampaignOwner47,epoch,name,name,1,1,0,0,0,0,0));
 CHECK(C1CP47_OwnerActivate(&gscCampaignOwner47,epoch,name,1,1,0,0,1)&&GscCampaignLane47()==1);
 int n=G_Cod1GscFeature47(C1CP47_F_NATIVE_THREADS),i=G_Cod1GscFeature47(C1CP47_F_PLACED_INIT);
 int state=G_Cod1GscFeature47(C1CP47_F_PLACED_STATE),cohort=G_Cod1GscFeature47(C1CP47_F_PLACED_COHORT);
 int prefix=G_Cod1GscFeature47(C1CP47_F_ACTOR_PREFIX);
 CHECK(n==init&&i==init&&state==init&&cohort==init);
 selected=0;int old=opens;
 CHECK(G_Cod1GscTestPreparePlacedResources()==!init&&old==opens&&!ActorScriptedReady(epoch));
 printf("profile=%s prefix=%d threads=%d init=%d state=%d cohort=%d noEarly=%d opens=0\n",name,prefix,n,i,state,cohort,!init);
}
static void verify(const char*label,int start){
 C1LocoResources*b=&cod1LocoResources;unsigned borrowed=0;
 CHECK(ActorScriptedReady(cod1EntityEpoch)&&ActorLocomotionReady(cod1EntityEpoch));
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
 CHECK(G_Cod1ActorPlacedCurrentResourcesLoad()&&opens==old&&body==b->leaf[899].body);
 printf("mode=%s reads=%d cells=%u borrowed=%u owned=%u authored=%u warm=0\n",label,reads-start,b->count,borrowed,b->count-borrowed,b->authored);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 FILE*f=fopen("../iteration-0418/human.atr","rb");CHECK(f);
 cod1TurretAnimationATRBytes[0]=fread(atr,1,sizeof(atr),f);CHECK(feof(f));fclose(f);
 level.spawning=1;gameMode.integer=GT_SINGLE_PLAYER;
 route("training",1);route("us_intro",0);route("pathfinder",0);
 CHECK(G_Cod1GscFeature47(C1CP47_F_RIGS)==0);
 /* Direct component calls below do not change the descriptor. */
 CHECK(!previousAdmission()&&!opens);
 CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!opens);
 cod1TurretAnimationReceipt=22;atrCurrent=1;
 CHECK(!previousAdmission()&&!opens);
 level.spawning=0;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!opens);level.spawning=1;
 hook=reads+1;action=2;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!cod1GenericLookEpoch);reset();
 failAt=opens+2;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!cod1GenericLookEpoch);reset();
 hook=reads+1;action=4;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!cod1FaceResources.epoch);reset();
 hook=reads+1;action=5;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&!cod1FaceResources.epoch);reset();
 int start=reads;
 hook=reads+3;action=1;
 CHECK(G_Cod1ActorPlacedCurrentResourcesLoad()&&reading==1);
 verify("cold",start);
 int full=reads-start;
 atrCurrent=0;CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad());reset();
 start=reads;CHECK(ActorGenericLookLoad());CHECK(previousAdmission());
 verify("prior",start);CHECK(reads-start==full);reset();
 start=reads;hook=reads+full;action=3;
 CHECK(!G_Cod1ActorPlacedCurrentResourcesLoad()&&reads==start+full&&!atrCurrent);reset();
 printf("reads=%d closes=%d failedOpen=%d nested=%d\n",reads,closed,opens-closed,reading);
 return 0;
}

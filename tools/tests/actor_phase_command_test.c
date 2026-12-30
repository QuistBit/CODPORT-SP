/* Actual command transaction/owner validator with authored Session receipt
 * and resource-version/controller/classification boundary services. */
#include "phase_fixture.inc"
#include "bg_cod1_actor_look14.h"
#include "phase_look.inc"
static struct {uint64_t revision;} cod1FaceResources,cod1ScriptedResources,cod1JumperResources;
static cod1ActorReadPhase_t commandPhase;static int commandLive;
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){if(!commandLive||!out)return 0;*out=commandPhase;return 1;}
#include "phase_command_actual.inc"
static c1anm14Metadata_t commandMetadata[42];static unsigned commandCases,callbacks,fault,fired;
static GscActorAnimationRequest commandRequest;
static c1atl14Node_t beforeNodes[C1GA_COUNT],expectedNodes[C1GA_COUNT];
static C1GANotifyState beforeNotify,expectedNotify;static C1FaceFrame beforeFace;
static int CommandCurrent(void*ctx){C1GARecord*r=cod1GenericActors;(void)ctx;++callbacks;
 if(cod1GenericOperation.proposalStage)CHECK(ActorGenericPrivate(cod1GenericOperation.proposalStage,cod1GenericOperation.proposalBytes));
 if(callbacks==2&&fault){fired=1;switch(fault){
  case 1:commandRequest.scalar_bits[0]^=1;break;case 2:cod1EntityGeneration[commandRequest.entity.slot]++;break;
  case 3:r->revision++;break;case 4:return 0;case 5:cod1FaceFrames[0].open=1;break;
  case 6:cod1FaceFrames[0].count=1;break;case 7:cod1FaceFrames[0].poisoned=1;break;
  case 8:cod1FaceFrames[0].done^=1;break;case 9:commandPhase.generation++;break;
  case 10:commandLive=0;break;case 11:commandPhase.session++;break;
  case 12:cod1GenericLookRevision++;break;case 13:cod1FaceResources.revision++;break;
  case 14:cod1ScriptedResources.revision++;break;case 15:cod1JumperResources.revision++;break;
  case 16:cod1LocoResources.revision++;break;case 17:r->notify=NULL;break;case 18:level.time++;break;
  case 19:{GscActorAnimationRequest nested=commandRequest;CHECK(!ActorGenericInvoke(NULL,&nested,saError,sizeof(saError),CommandCurrent,NULL));break;}
  default:CHECK(0);
 }}return 1;
}
static void CommandAssets(void){unsigned i;SAAssets();
 for(i=0;i<42;i++){char path[32];size_t bytes;void*p;sprintf(path,"%u.clip",i+5);p=SAReadFile(path,&bytes);CHECK(C1AUT14_Add(&cod1GenericUnmountedBank,i,p,bytes));free(p);}
 CHECK(C1AUT14_Ready(&cod1GenericUnmountedBank));cod1GenericLookEpoch=77;
 for(i=0;i<42;i++){unsigned n=ActorGenericOrdinal(c1aut14Names[i]);const c1ar14Root_t*root=i<2?cod1GenericUnmountedBank.root[i]:cod1GenericLookBank.root[i-2];
  CHECK(n&&C1AGM14_Build(root,commandMetadata+i));cod1LocoResources.leaf[n].root=(c1ar14Root_t*)root;cod1LocoResources.metadata[n]=commandMetadata+i;}
}
static void CommandWorld(unsigned mode,unsigned method,int now){C1GARecord*r;C1FaceFrame*f;unsigned n;
 SAWorld(1,mode);r=cod1GenericActors;r->tick=950;level.time=now;level.previousTime=950;level.framenum=11;
 memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));f=cod1FaceFrames;f->selected=1;f->scripted=1;f->gameFrame=10;f->frame=2;f->tick=950;f->lease=r->lease;f->runtime=r->runtime;f->catalog=r->catalog;f->identity=r->notify->ownerIdentity;
 r->nodes[2044].currentWeight=.125f;r->nodes[2044].goalWeight=.25f;r->nodes[2044].remaining=.25f;
 n=saTargets[0];r->nodes[n].currentWeight=.375f;r->nodes[n].goalWeight=.5f;r->nodes[n].remaining=.25f;r->nodes[n].phase=.3f;r->nodes[n].oldPhase=.2f;
 ActorXAnimRetire(0);++r->revision;
 commandRequest=SARequest(0,2044,.75f);commandRequest.method=method;commandRequest.animation[1]=SARequest(0,2040,1).animation[0];
 if(method==GSC_ACTOR_ANIMATION_CLEAR){float blend=.125f;memcpy(commandRequest.scalar_bits,&blend,4);}
 memset(&commandPhase,0,sizeof(commandPhase));commandPhase.instance=&commandLive;commandPhase.epoch=77;commandPhase.session=9;commandPhase.generation=3;commandPhase.origin=950;commandPhase.now=now;commandPhase.previousTime=950;commandPhase.gameFrame=11;commandPhase.logical=now-950;commandLive=1;
 cod1FaceResources.revision=11;cod1ScriptedResources.revision=13;cod1JumperResources.revision=17;
 callbacks=fault=fired=0;saError[0]=0;memcpy(beforeNodes,r->nodes,sizeof(beforeNodes));beforeNotify=*r->notify;beforeFace=*f;
}
static int CommandInvoke(void){int ok=ActorGenericInvoke(NULL,&commandRequest,saError,sizeof(saError),CommandCurrent,NULL);
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage&&!cod1GenericOperation.proposalBytes);return ok;
}
static void CommandExpected(void){C1GARecord stage={0};CHECK(ActorGenericClone(&stage,cod1GenericActors)&&ActorGenericMutate(&stage,&commandRequest));
 CHECK(stage.tick==950);memcpy(expectedNodes,stage.nodes,sizeof(expectedNodes));expectedNotify=*stage.notify;ActorGenericFreeOwned(&stage);
}
int main(void){unsigned mode,i,kind;const unsigned methods[]={GSC_ACTOR_ANIMATION_SET,GSC_ACTOR_ANIMATION_KNOB,GSC_ACTOR_ANIMATION_KNOB_ALL,GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART,GSC_ACTOR_ANIMATION_CLEAR};CommandAssets();
 for(mode=0;mode<3;mode++)for(i=0;i<5;i++){
  C1GARecord*r;uint64_t revision;CommandWorld(mode,methods[i],1000);r=cod1GenericActors;revision=r->revision;CommandExpected();
  CHECK(CommandInvoke()&&callbacks==2&&r->tick==950&&level.time==1000&&r->revision==revision+1);
  CHECK(!memcmp(r->nodes,expectedNodes,sizeof(expectedNodes))&&!memcmp(r->notify,&expectedNotify,sizeof(expectedNotify))&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));
  CHECK(!memcmp(r->nodes+saTargets[0],beforeNodes+saTargets[0],sizeof(*r->nodes)));commandCases++;
 }
 for(kind=1;kind<=19;kind++){
  C1GANotifyState*notify;CommandWorld(1,GSC_ACTOR_ANIMATION_KNOB_ALL,1000);notify=cod1GenericActors[0].notify;fault=kind;
  if(kind==19)CHECK(CommandInvoke()&&fired);else{CHECK(!CommandInvoke()&&fired);if(kind==17)cod1GenericActors[0].notify=notify;CHECK(!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));}commandCases++;
 }
 for(kind=0;kind<6;kind++){
  CommandWorld(1,GSC_ACTOR_ANIMATION_KNOB_ALL,1000);
  if(kind==0)commandLive=0;else if(kind==1)commandPhase.previousTime=900;else if(kind==2)cod1FaceFrames[0].open=1;
  else if(kind==3)cod1FaceFrames[0].frame=1;else if(kind==4)cod1GenericActors[0].detachedMG=1;else{commandRequest.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;strcpy(commandRequest.notify,"new");}
  CHECK(!CommandInvoke()&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes)));commandCases++;
 }
 for(mode=0;mode<3;mode++){CommandWorld(mode,GSC_ACTOR_ANIMATION_KNOB_ALL,950);commandLive=0;CHECK(CommandInvoke()&&cod1GenericActors[0].tick==950);commandCases++;}
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("PHASE_COMMAND_RESULT cases=%u methods=5 host_now=1000 tree_tick=950 no_extra_step=1\n",commandCases);return 0;
}

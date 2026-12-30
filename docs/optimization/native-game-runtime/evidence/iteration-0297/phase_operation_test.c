/* Actual typed Invoke/Core/command kernels over original ATR and clips.
 * Session/controller/selection services remain explicit fixture leaves. */
#include "phase_retained.inc"
#include "phase_face_invoke.inc"
static c1ar14Root_t *operationRoots[11];
static c1anm14Metadata_t operationMetadata[11];
static unsigned operationCases,operationRefusals;
static void OperationAssets(void){unsigned i;CommandAssets();
 for(i=0;i<11;++i){char path[32];size_t bytes;void*p;sprintf(path,"run-%u.clip",166+i);p=SAReadFile(path,&bytes);
  CHECK(C1AR14_Decode(p,bytes,operationRoots+i)&&C1AGM14_Build(operationRoots[i],operationMetadata+i));free(p);
  cod1LocoResources.leaf[166+i].root=operationRoots[i];cod1LocoResources.metadata[166+i]=operationMetadata+i;
 }
 for(i=0;i<5;++i)cod1FaceResources.byOrdinal[saTargets[i]]=saMetadata+i;
}
static void OperationWorld(unsigned mode,unsigned method,unsigned target,int now,int previous){
 CommandWorld(mode,method,now);saAdmission=saClosureReady=1;saPostClosureReject=0;
 if(!previous){C1GARecord*r=cod1GenericActors;r->tick=now;cod1FaceFrames[0].tick=now;commandLive=0;}
 commandRequest=SARequest(0,target,.75f);commandRequest.method=method;
 commandRequest.animation[1]=SARequest(0,149,1).animation[0];
 if(method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||
    method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB)strcpy(commandRequest.notify,"runanim");
 if(method==GSC_ACTOR_ANIMATION_CLEAR){float blend=.125f;memcpy(commandRequest.scalar_bits,&blend,4);}
 /* Use the actual setter to construct a live child under the selected branch. */
 CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,cod1GenericActors[0].nodes,C1GA_COUNT,166,1,.125f,1,0));
 ActorXAnimRetire(0);++cod1GenericActors[0].revision;
 memcpy(beforeNodes,cod1GenericActors[0].nodes,sizeof(beforeNodes));beforeNotify=*cod1GenericActors[0].notify;beforeFace=cod1FaceFrames[0];
}
static void OperationCheck(int expected){C1GARecord*r=cod1GenericActors;uint64_t revision=r->revision;int tick=r->tick;
 CommandExpected();CHECK(CommandInvoke()==expected);
 if(expected){CHECK(r->tick==tick&&r->revision==revision+1&&!memcmp(r->nodes,expectedNodes,sizeof(expectedNodes))&&!memcmp(r->notify,&expectedNotify,sizeof(expectedNotify))&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));}
 else{CHECK(r->tick==tick&&r->revision==revision&&!memcmp(r->nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(r->notify,&beforeNotify,sizeof(beforeNotify)));++operationRefusals;}
 ++operationCases;
}
static int OperationClockOnly(C1GARecord*r,void*p){(void)r;(void)p;return 1;}
int main(void){
 const unsigned methods[]={GSC_ACTOR_ANIMATION_CLEAR,GSC_ACTOR_ANIMATION_SET,GSC_ACTOR_ANIMATION_KNOB,GSC_ACTOR_ANIMATION_KNOB_ALL,GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART,GSC_ACTOR_ANIMATION_FLAGGED_RESTART,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,GSC_ACTOR_ANIMATION_FLAGGED_ALL,GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART};
 unsigned mode,i,k;OperationAssets();
 for(mode=0;mode<3;++mode)for(i=0;i<9;++i){unsigned target=(i>=7)?164:166;
  int added=i>=7;
  OperationWorld(mode,methods[i],target,1000,1);OperationCheck(PHASE_EXPECT_ACCEPT||!added);
  OperationWorld(mode,methods[i],target,1000,0);OperationCheck(1);
 }
 /* Keep the same future clock ready in two different global frame states. */
 for(k=0;k<2;++k){OperationWorld(1,GSC_ACTOR_ANIMATION_FLAGGED_ALL,164,1000,0);cod1FaceFrames[0].open=(int)k;beforeFace=cod1FaceFrames[0];OperationCheck(1);}
 /* The same global time contains both a prepared and a previous-tick actor. */
 for(mode=0;mode<3;++mode){C1GARecord other;C1GANotifyState otherNotify;static c1atl14Node_t otherNodes[C1GA_COUNT];
  OperationWorld(mode,GSC_ACTOR_ANIMATION_KNOB_ALL,166,1000,1);cod1GenericActors[1].tick=1000;
  other=cod1GenericActors[1];otherNotify=*other.notify;memcpy(otherNodes,other.nodes,sizeof(otherNodes));
  OperationCheck(1);CHECK(!memcmp(&other,cod1GenericActors+1,sizeof(other))&&!memcmp(&otherNotify,other.notify,sizeof(otherNotify))&&!memcmp(otherNodes,other.nodes,sizeof(otherNodes)));
 }
 /* Actual facial Invoke/mutator is another typed provider, not Generic fallback. */
 for(i=0;i<2;++i){int ok;OperationWorld(1,i?GSC_ACTOR_ANIMATION_FLAGGED_KNOB:GSC_ACTOR_ANIMATION_FLAGGED_RESTART,saTargets[0],1000,1);
  ok=ActorFaceInvoke(NULL,&commandRequest,saError,sizeof(saError),CommandCurrent,NULL);CHECK(ok==PHASE_EXPECT_ACCEPT&&cod1GenericActors[0].tick==950);++operationCases;if(!ok)++operationRefusals;
 }
 if(PHASE_EXPECT_ACCEPT){
  for(k=1;k<=19;++k){C1GANotifyState*notify;OperationWorld(1,GSC_ACTOR_ANIMATION_FLAGGED_ALL,164,1000,1);notify=cod1GenericActors[0].notify;fault=k;
   if(k==19)CHECK(CommandInvoke()&&fired);else{CHECK(!CommandInvoke()&&fired);if(k==17)cod1GenericActors[0].notify=notify;CHECK(!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));}++operationCases;
  }
  for(k=0;k<9;++k){OperationWorld(1,GSC_ACTOR_ANIMATION_FLAGGED_ALL,164,1000,1);
   if(k==0)commandLive=0;else if(k==1)commandPhase.previousTime=900;else if(k==2)cod1FaceFrames[0].open=1;else if(k==3)cod1FaceFrames[0].count=1;else if(k==4)cod1GenericActors[0].detachedMG=1;else if(k==5)saClosureReady=0;else if(k==6)cod1GenericActors[0].tick=1050;else if(k==7)saAdmission=0;else commandRequest.precision_bits=24;
   CHECK(!CommandInvoke()&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes)));++operationCases;
  }
  OperationWorld(1,GSC_ACTOR_ANIMATION_FLAGGED_ALL,164,1000,1);
  CHECK(!ActorGenericTransactionCore(&commandRequest.entity,71,73,1000,&commandRequest,sizeof(commandRequest),saError,sizeof(saError),CommandCurrent,NULL,OperationClockOnly,NULL));++operationCases;
  OperationWorld(1,GSC_ACTOR_ANIMATION_FLAGGED_ALL,164,1000,1);saPostClosureReject=1;CHECK(!CommandInvoke()&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));++operationCases;
 }
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);for(i=0;i<11;++i)C1AR14_Free(operationRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("PHASE_OPERATION_RESULT cases=%u expected=%d added_refusals=%u methods=9 typed_providers=2 no_extra_clock=1\n",operationCases,PHASE_EXPECT_ACCEPT,operationRefusals);return 0;
}

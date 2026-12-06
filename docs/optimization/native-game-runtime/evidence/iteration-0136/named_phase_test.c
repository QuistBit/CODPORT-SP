/* Existing actual phase/Core/general command/resource fixture. Session phase,
 * controller classification and outer selected-frame closure remain leaves. */
#include "named_phase_base.inc"
#ifndef NAMED_EXPECT_ACCEPT
#define NAMED_EXPECT_ACCEPT 1
#endif
static c1ar14Root_t*namedRoot;static c1anm14Metadata_t namedMetadata;
static unsigned namedOrdinal,namedCases;
static void NamedAssets(void){void*p;size_t n;CommandAssets();p=SAReadFile("named-face.clip",&n);CHECK(C1AR14_Decode(p,n,&namedRoot)&&C1ANM14_Build(namedRoot,&namedMetadata));free(p);
 namedOrdinal=ActorGenericOrdinal("Training_facial_Foley_01_listenup");CHECK(namedOrdinal==1647&&namedRoot->frames==167&&namedRoot->noteCount==1&&namedMetadata.authoredCount==1&&namedMetadata.count==2);
 cod1LocoResources.leaf[namedOrdinal].root=namedRoot;cod1LocoResources.metadata[namedOrdinal]=&namedMetadata;
}
static void NamedWorld(unsigned mode,unsigned method,unsigned target){C1GARecord*r;CommandWorld(mode,method,3800);r=cod1GenericActors;r->tick=3750;level.previousTime=3750;cod1FaceFrames[0].tick=3750;cod1FaceFrames[0].done=1;
 commandPhase.previousTime=3750;commandPhase.origin=750;commandPhase.logical=3050;
 commandRequest=SARequest(0,target,.75f);commandRequest.method=method;strcpy(commandRequest.notify,"animscript faceanim");
 namedGeneralClock=1;callbacks=fault=fired=0;saError[0]=0;memcpy(beforeNodes,r->nodes,sizeof(beforeNodes));beforeNotify=*r->notify;beforeFace=cod1FaceFrames[0];
}
static void NamedExpected(C1GARecord*stage){CHECK(ActorGenericClone(stage,cod1GenericActors)&&ActorGenericMutate(stage,&commandRequest));CHECK(stage->tick==3750);}
static void NamedMatch(const C1GARecord*expected){C1GARecord*r=cod1GenericActors;CHECK(r->tick==3750&&level.time==3800&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));
 CHECK(!memcmp(r->nodes,expected->nodes,C1GA_COUNT*sizeof(*r->nodes))&&!memcmp(r->notify,expected->notify,sizeof(*r->notify))&&!memcmp(r->names,expected->names,r->notify->nameCount*sizeof(*r->names)));
}
int main(void){unsigned mode,method,target,kind;const unsigned methods[]={GSC_ACTOR_ANIMATION_FLAGGED_RESTART,GSC_ACTOR_ANIMATION_FLAGGED_KNOB};NamedAssets();
 for(mode=0;mode<3;mode++)for(method=0;method<2;method++)for(target=0;target<2;target++){
  C1GARecord expected={0};uint64_t revision;NamedWorld(mode,methods[method],target?saTargets[0]:namedOrdinal);revision=cod1GenericActors[0].revision;NamedExpected(&expected);
  if(NAMED_EXPECT_ACCEPT){CHECK(CommandInvoke()&&callbacks==2&&cod1GenericActors[0].revision==revision+1);NamedMatch(&expected);}
  else{CHECK(!CommandInvoke()&&strstr(saError,"generic core line=")&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));}
  ActorGenericFreeOwned(&expected);namedCases++;
 }
 if(NAMED_EXPECT_ACCEPT){
  for(kind=1;kind<=19;kind++){C1GANotifyState*notify;NamedWorld(0,GSC_ACTOR_ANIMATION_FLAGGED_RESTART,namedOrdinal);notify=cod1GenericActors[0].notify;fault=kind;
   if(kind==19){CHECK(CommandInvoke()&&fired&&cod1GenericActors[0].tick==3750);}else{CHECK(!CommandInvoke()&&fired);if(kind==17)cod1GenericActors[0].notify=notify;CHECK(!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));}namedCases++;
  }
  for(kind=0;kind<7;kind++){
   NamedWorld(0,GSC_ACTOR_ANIMATION_FLAGGED_RESTART,namedOrdinal);
   if(kind==0)commandLive=0;if(kind==1)commandPhase.previousTime=3700;if(kind==2)cod1FaceFrames[0].open=1;if(kind==3)cod1GenericActors[0].detachedMG=1;if(kind==4)memset(commandRequest.notify,'x',sizeof(commandRequest.notify));if(kind==5){cod1GenericActors[0].notify->pending[namedOrdinal]=1;cod1GenericActors[0].notify->pendingTick[namedOrdinal]=3750;beforeNotify=*cod1GenericActors[0].notify;}
   if(kind==6)namedGeneralClock=0;
   CHECK(!CommandInvoke()&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));namedCases++;
  }
 }
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);for(mode=0;mode<5;mode++)C1AR14_Free(saRoots[mode]);C1AR14_Free(namedRoot);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("NAMED_PHASE_RESULT cases=%u methods=2 expected=%u host=3800 tree=3750 actual_ordinal=1647 notes=1\n",namedCases,NAMED_EXPECT_ACCEPT);return 0;
}

/* Actual scripted catalog/dispatch/mutator plus existing transaction/phase
 * owner. VM/controller, resource lifecycle and outer closure remain leaves. */
#include "scripted_phase_base.inc"
static unsigned scriptCases,faceFallback;
static int ActorFaceInvoke(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*f)(void*),void*c){(void)u;(void)q;(void)e;(void)n;(void)f;(void)c;++faceFallback;return 0;}
#include "scripted_invoke_actual.inc"
static void ScriptedAssets(void){unsigned i;CommandAssets();
 for(i=0;i<C1ASB14_COUNT;i++){char path[160];size_t bytes;void*p;unsigned n=c1asb14Additional[2+i].ordinal;
  snprintf(path,sizeof(path),"scripted-%s.clip",c1asb14Names[i]);p=SAReadFile(path,&bytes);
  CHECK(C1AR14_Decode(p,bytes,cod1ScriptedResources.bank.root+i)&&C1ANM14_Build(cod1ScriptedResources.bank.root[i],cod1ScriptedResources.bank.metadata+i));free(p);
  CHECK(ActorScriptedIndex(n)==(int)i);
  cod1LocoResources.leaf[n].root=cod1ScriptedResources.bank.root[i];cod1LocoResources.metadata[n]=cod1ScriptedResources.bank.metadata+i;
 }
}
static void ScriptedWorld(unsigned mode,unsigned n){CommandWorld(mode,GSC_ACTOR_ANIMATION_FLAGGED_RESTART,3800);
 cod1GenericActors[0].tick=3750;level.previousTime=3750;cod1FaceFrames[0].tick=3750;cod1FaceFrames[0].done=1;
 commandPhase.previousTime=3750;commandPhase.origin=750;commandPhase.logical=3050;
 cod1ScriptedResources.epoch=77;cod1ScriptedResources.busy=0;
 commandRequest=SARequest(0,n,.75f);commandRequest.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;strcpy(commandRequest.notify,"animscript faceanim");
 CHECK(!ActorOrdinaryClockOwner(cod1GenericActors)&&!ActorGeneralClockActive(cod1GenericActors));
 callbacks=fault=fired=faceFallback=0;saError[0]=0;memcpy(beforeNodes,cod1GenericActors[0].nodes,sizeof(beforeNodes));beforeNotify=*cod1GenericActors[0].notify;beforeFace=cod1FaceFrames[0];
}
static int ScriptedInvoke(void){int ok=ActorScriptedInvoke(NULL,&commandRequest,saError,sizeof(saError),CommandCurrent,NULL);CHECK(!faceFallback&&!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);return ok;}
int main(void){unsigned mode,i,kind;ScriptedAssets();
 for(mode=0;mode<3;mode++)for(i=0;i<C1ASB14_COUNT;i++)if(!C1ASB14_Body(i)&&!C1ASB14_Standing(c1asb14Additional[2+i].ordinal)){
  C1GARecord expected={0};uint64_t revision;ScriptedWorld(mode,c1asb14Additional[2+i].ordinal);revision=cod1GenericActors[0].revision;
  CHECK(ActorGenericClone(&expected,cod1GenericActors)&&ActorScriptedMutate(&expected,&commandRequest));
  if(SCRIPTED_EXPECT_ACCEPT){CHECK(ScriptedInvoke()&&callbacks==2&&cod1GenericActors[0].revision==revision+1);
   CHECK(!memcmp(cod1GenericActors[0].nodes,expected.nodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,expected.notify,sizeof(beforeNotify))&&!memcmp(cod1GenericActors[0].names,expected.names,expected.notify->nameCount*sizeof(*expected.names)));
  }else CHECK(!ScriptedInvoke()&&strstr(saError,"generic core line=")&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));
  CHECK(cod1GenericActors[0].tick==3750&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));ActorGenericFreeOwned(&expected);scriptCases++;
 }
 if(SCRIPTED_EXPECT_ACCEPT){
  for(kind=1;kind<=19;kind++){C1GANotifyState*notify;ScriptedWorld(0,1647);notify=cod1GenericActors[0].notify;fault=kind;
   if(kind==19)CHECK(ScriptedInvoke()&&fired);else{CHECK(!ScriptedInvoke()&&fired);if(kind==17)cod1GenericActors[0].notify=notify;CHECK(!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));}scriptCases++;
  }
  for(kind=0;kind<12;kind++){ScriptedWorld(0,1647);
   if(kind==0)commandLive=0;if(kind==1)commandPhase.previousTime=3700;if(kind==2)cod1FaceFrames[0].open=1;if(kind==3)cod1GenericActors[0].detachedMG=1;
   if(kind==4)memset(commandRequest.notify,'x',sizeof(commandRequest.notify));if(kind==5)cod1ScriptedResources.busy=1;
   if(kind==6)commandRequest.method=GSC_ACTOR_ANIMATION_FLAGGED_KNOB;if(kind==7)cod1FaceFrames[0].scripted=0;
   if(kind==8)cod1ScriptedResources.epoch=0;if(kind==9){cod1GenericActors[0].notify->pending[1647]=1;cod1GenericActors[0].notify->pendingTick[1647]=3750;beforeNotify=*cod1GenericActors[0].notify;}
   if(kind==10)commandRequest.animation[0].name[0]^=1;if(kind==11){cod1GenericActors[0].notify->serial=UINT64_MAX;beforeNotify=*cod1GenericActors[0].notify;}
   CHECK(!ScriptedInvoke()&&!memcmp(cod1GenericActors[0].nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(cod1GenericActors[0].notify,&beforeNotify,sizeof(beforeNotify)));scriptCases++;
  }
 }
 SACleanup();C1ASB14_Free(&cod1ScriptedResources.bank);C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("SCRIPTED_PHASE_RESULT cases=%u expected=%u actual_dispatch=ScriptedInvoke->ScriptedMutate catalog=60 host=3800 tree=3750 general_clock=0 passed\n",scriptCases,SCRIPTED_EXPECT_ACCEPT);return 0;
}

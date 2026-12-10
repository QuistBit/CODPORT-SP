/* Original-resource partial clock/drain -> real command -> same-tree resume.
 * Actual extracted functions in partial_actual.inc; authored outer scheduler. */
#include "partial_operation_support.inc"
#include "partial_actual.inc"
static unsigned pcases,pdeliveries,paccepted,preentry,pcurrent,prefuseCurrent;
static uint64_t pgeneration[16];static char pevent[16][64],ppayload[16][128];
static int PCurrent(void*u){(void)u;++pcurrent;return !prefuseCurrent||pcurrent!=prefuseCurrent;}
static int PDeliver(void*u,const cod1ActorFaceNote_t*note){(void)u;CHECK(note&&note->entity.slot==commandRequest.entity.slot&&note->frame_generation==3);
 ++pdeliveries;if(preentry){CHECK(cod1GenericOperation.busy);CHECK(!ActorGenericInvoke(NULL,&commandRequest,saError,sizeof(saError),CommandCurrent,NULL));CHECK(cod1GenericOperation.busy);}
 CHECK(paccepted<16);pgeneration[paccepted]=note->generation;strcpy(pevent[paccepted],note->event);strcpy(ppayload[paccepted],note->payload);++paccepted;return 1;
}
static void PIdle(void){CHECK(!cod1GenericOperation.busy&&!cod1FaceFrameOperation&&!actorFaceActive45);}
static int PClock(int begin){C1FaceFrameCall*c;C1FaceFrame next;int ok;
 c=ActorFaceFrameRead(&commandRequest.entity,1000,PCurrent,NULL);if(!c)return 0;next=c->frame;
 if(begin){next.open=1;next.done=0;next.tick=1000;next.frame=3;next.gameFrame=11;}
 ok=ActorXAnimRunFrame(c,&next,.05f,begin?0:1);ActorFaceFrameLeave(c);PIdle();return ok;
}
static int PDrain(void){int ok=G_Cod1ActorFaceFrameDrain(&commandRequest.entity,1000,3,PCurrent,PDeliver,NULL);PIdle();return ok;}
static void PSetup(unsigned mode){unsigned i;C1GARecord*r;const c1anm14Metadata_t*m;float phase;
 OperationWorld(mode,GSC_ACTOR_ANIMATION_FLAGGED_RESTART,166,1000,1);r=cod1GenericActors;
 CHECK(CommandInvoke());for(i=166;i;i=cod1GenericDefinitions[i].parent)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,i,1,0,1,0));
 m=cod1LocoResources.metadata[166];CHECK(m&&m->count&&m->frequency>0);
 /* Recorded component input near the first real metadata crossing. */
 phase=m->notes[0].phase-.025f*m->frequency;if(phase<0)phase=0;
 r->nodes[166].phase=r->nodes[166].oldPhase=phase;r->nodes[166].cycle=r->nodes[166].oldCycle=0;
 for(i=cod1GenericDefinitions[166].parent;i;i=cod1GenericDefinitions[i].parent)if(cod1GenericDefinitions[i].flags&3){r->nodes[i].phase=r->nodes[i].oldPhase=phase;r->nodes[i].cycle=r->nodes[i].oldCycle=0;}
 for(i=0;i<C1GA_COUNT;++i)if(cod1LocoResources.metadata[i])cod1LocoResources.frequency[i]=cod1LocoResources.metadata[i]->frequency;
 CHECK(C1AGC46_Prepare(cod1LocoResources.metadata,C1GA_COUNT,&cod1LocoResources.metadataRanges));
 ActorXAnimRetire(0);++r->revision;pdeliveries=paccepted=preentry=pcurrent=prefuseCurrent=0;
 CHECK(ActorLocomotionClosure(r));CHECK(PClock(1)&&PClock(0));CHECK(cod1FaceFrames[0].open&&!cod1FaceFrames[0].done&&cod1FaceFrames[0].count);
 CHECK(r->tick==1000&&cod1FaceFrames[0].count==1&&cod1FaceFrames[0].notes[0].ordinal==166&&!strcmp(cod1FaceFrames[0].notes[0].event,"runanim")&&!strcmp(cod1FaceFrames[0].notes[0].payload,m->payload[0]));memcpy(beforeNodes,r->nodes,sizeof(beforeNodes));beforeNotify=*r->notify;
 CHECK(!CommandInvoke()&&!memcmp(beforeNodes,r->nodes,sizeof(beforeNodes))&&!memcmp(&beforeNotify,r->notify,sizeof(beforeNotify)));
}
int main(void){unsigned i,mode,kind;OperationAssets();
 for(mode=0;mode<2;++mode)for(kind=0;kind<3;++kind){C1GARecord*r;C1FaceFrame frame;uint64_t oldGeneration;float oldPhase;
  PSetup(mode);r=cod1GenericActors;oldGeneration=r->notify->generation[166];preentry=1;CHECK(PDrain()&&paccepted>0);preentry=0;
  CHECK(pdeliveries==paccepted&&!cod1FaceFrames[0].count&&cod1FaceFrames[0].open);frame=cod1FaceFrames[0];oldPhase=r->nodes[166].phase;
  commandRequest.method=kind==0?GSC_ACTOR_ANIMATION_CLEAR:kind==1?GSC_ACTOR_ANIMATION_FLAGGED_RESTART:GSC_ACTOR_ANIMATION_FLAGGED_KNOB;
  if(kind==0){float blend=0;memcpy(commandRequest.scalar_bits,&blend,4);commandRequest.notify[0]=0;}else strcpy(commandRequest.notify,"replacement");
  CHECK(CommandInvoke()&&r->tick==1000&&!memcmp(&frame,cod1FaceFrames,sizeof(frame)));
  if(kind==0)CHECK(!r->notify->flags[166].token);else CHECK(r->notify->generation[166]>oldGeneration&&!strcmp(ActorGenericName(r,166),"replacement"));
  if(kind==1)CHECK(r->nodes[166].phase==0&&r->nodes[166].oldPhase==0);if(kind==2)CHECK(r->nodes[166].phase==oldPhase);
  {unsigned delivered=paccepted;CHECK(PClock(0));if(cod1FaceFrames[0].count)CHECK(PDrain());CHECK(delivered==1&&paccepted==delivered&&pdeliveries==delivered&&r->tick==1000&&cod1FaceFrames[0].frame==3&&cod1FaceFrames[0].done&&!cod1FaceFrames[0].open);CHECK(!strcmp(pevent[0],"runanim")&&pgeneration[0]==oldGeneration&&!strcmp(ppayload[0],cod1LocoResources.metadata[166]->payload[0]));if(kind==1)CHECK(r->nodes[166].phase<cod1LocoResources.metadata[166]->notes[0].phase&&r->notify->flags[166].cursor==0);else CHECK(r->nodes[166].phase>oldPhase&&r->notify->flags[166].cursor==(kind==0?-1:1));printf("PARTIAL_CASE mode=%u command=%u accepted_before=%u accepted_after=%u phase=%.9g cursor=%d open=%d done=%d\n",mode,kind,delivered,paccepted,r->nodes[166].phase,(int)r->notify->flags[166].cursor,cod1FaceFrames[0].open,cod1FaceFrames[0].done);}
  for(i=0;i<paccepted;++i)CHECK(strcmp(pevent[i],"runanim")==0||strcmp(pevent[i],"replacement")==0);PIdle();++pcases;
 }
 for(mode=0;mode<2;++mode){unsigned delivered;PSetup(mode);pcurrent=0;prefuseCurrent=3;CHECK(!PDrain()&&paccepted>0);delivered=paccepted;CHECK(cod1FaceFrames[0].nextNote==cod1FaceFrames[0].count&&!CommandInvoke());prefuseCurrent=pcurrent=0;CHECK(PDrain()&&paccepted==delivered&&pdeliveries==delivered);CHECK(CommandInvoke()&&PClock(0));if(cod1FaceFrames[0].count)CHECK(PDrain());CHECK(delivered==1&&paccepted==delivered&&pdeliveries==delivered&&cod1FaceFrames[0].done&&!cod1FaceFrames[0].open);printf("PARTIAL_RETRY mode=%u accepted=%u deliveries=%u next_note_once=1\n",mode,paccepted,pdeliveries);++pcases;}
 SACleanup();ActorFaceFrameWorkspaceClear();C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);for(i=0;i<11;++i)C1AR14_Free(operationRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);PIdle();
 printf("PARTIAL_COMMAND_RESULT cases=%u modes=2 commands=3 actual_clock_and_drain=1 full_GAME=0\n",pcases);return 0;
}

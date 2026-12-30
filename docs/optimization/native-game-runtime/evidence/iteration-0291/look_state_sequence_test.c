/* Actual named registration and Look Apply/Core; outer VM/Session/resource
 * classifiers remain the declared E0292 component boundary services. */
#include "look_state_base.inc"
static GscActorLookRequest seqRequest;
static C1ALMutation seqMutation;
static unsigned seqCases,seqCallbacks,seqFault,seqFired;
static int SeqCurrent(void*ctx){C1GARecord*r=cod1GenericActors;(void)ctx;++seqCallbacks;
 if(seqCallbacks==2&&seqFault){seqFired=1;switch(seqFault){
  case 1:seqRequest.scalar_bits[0]^=1;break;
  case 2:cod1EntityGeneration[seqRequest.entity.slot]++;break;
  case 3:cod1FaceFrames[0].poisoned=1;break;
  case 4:cod1FaceFrames[0].count=1;break;
  case 5:cod1FaceFrames[0].tick++;break;
  case 6:level.time++;break;
  case 7:return 0;
  case 8:r->revision++;break;
  case 9:cod1EntityEpoch++;break;
  case 10:CHECK(!ActorGenericTransaction(&seqRequest.entity,seqRequest.runtime_identity,seqRequest.catalog_identity,seqRequest.now_ms,&seqRequest,sizeof(seqRequest),saError,sizeof(saError),SeqCurrent,NULL,ActorLookApply,&seqMutation));break;
  default:CHECK(0);
 }}return level.time==seqRequest.now_ms&&cod1EntityEpoch==seqRequest.entity.epoch;
}
static void SeqRequest(unsigned method,float speed){C1GARecord*r=cod1GenericActors;float vector[3]={10,20,30};unsigned i;
 memset(&seqRequest,0,sizeof(seqRequest));seqRequest.entity=r->lease.entity;seqRequest.runtime_identity=r->runtime;seqRequest.catalog_identity=r->catalog;seqRequest.precision_bits=53;seqRequest.now_ms=level.time;seqRequest.method=method;
 memcpy(seqRequest.scalar_bits,&speed,4);memcpy(seqRequest.vector_bits,vector,12);
 for(i=0;i<3;i++){static const char*names[]={"look_straight","look_left","look_right"};seqRequest.animation[i]=SARequest(0,ActorGenericOrdinal(names[i]),1).animation[0];}
 seqCallbacks=seqFault=seqFired=0;saError[0]=0;
}
static int SeqInvoke(void){int ok;memset(&seqMutation,0,sizeof(seqMutation));seqMutation.q=seqRequest;
 ok=ActorGenericTransaction(&seqRequest.entity,seqRequest.runtime_identity,seqRequest.catalog_identity,seqRequest.now_ms,&seqRequest,sizeof(seqRequest),saError,sizeof(saError),SeqCurrent,NULL,ActorLookApply,&seqMutation);
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage&&!cod1GenericOperation.stage);return ok;
}
static void SeqWorld(unsigned mode){ScriptedWorld(mode,1647);CHECK(ScriptedInvoke());level.time=3750;
 SeqRequest(GSC_ACTOR_LOOK_NODES,0);CHECK(SeqInvoke());CHECK(((c1al14State_t*)cod1GenericActors[0].lookCells)->ready);
 level.time=3800;SeqRequest(GSC_ACTOR_LOOK_TARGET,45);CHECK(SeqInvoke());
}
static void SeqSave(void){C1GARecord*r=cod1GenericActors;memcpy(familyBefore,r->nodes,sizeof(familyBefore));familyNotify=*r->notify;memcpy(familyNames,r->names,(size_t)familyNotify.nameCount*sizeof(*r->names));beforeFace=cod1FaceFrames[0];}
static void SeqStable(void){C1GARecord*r=cod1GenericActors;
 CHECK(!memcmp(r->nodes,familyBefore,sizeof(familyBefore))&&!memcmp(r->notify,&familyNotify,sizeof(familyNotify))&&!memcmp(r->names,familyNames,(size_t)familyNotify.nameCount*sizeof(*r->names))&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace))&&r->tick==3750);
}
static void SeqStop(float speed,int expected){C1GARecord*r=cod1GenericActors;c1al14State_t before;c1al14Result_t out;uint64_t revision=r->revision;c1atl14Node_t*nodes=r->nodes;C1GANotifyState*notify=r->notify;C1GANameEntry*names=r->names;int ok;
 SeqRequest(GSC_ACTOR_LOOK_STOP,speed);memcpy(&before,r->lookCells,64);CHECK(C1AL14_Stop(&before,speed,&out)&&out.count==0);SeqSave();ok=SeqInvoke();CHECK(ok==expected);SeqStable();
 CHECK(r->revision==revision+(ok?1:0)&&!memcmp(r->lookCells,ok?&out.state:&before,64));if(ok&&SCRIPTED_EXPECT_ACCEPT)CHECK(r->nodes==nodes&&r->notify==notify&&r->names==names);seqCases++;
}
int main(void){unsigned mode,i,phase;const float speeds[]={-1,0,1,20,20.5f,45,100,1000};ScriptedAssets();
 for(mode=0;mode<3;mode++){
  SeqWorld(mode);SeqSave();SeqRequest(GSC_ACTOR_LOOK_YAW_LIMITS,30);{float limits[3]={30,60,.25f};memcpy(seqRequest.scalar_bits,limits,12);}CHECK(SeqInvoke());SeqStable();seqCases++;
  SeqStop(45,SCRIPTED_EXPECT_ACCEPT);SeqRequest(GSC_ACTOR_LOOK_TARGET,45);CHECK(SeqInvoke()&&((c1al14State_t*)cod1GenericActors[0].lookCells)->active);SeqStable();seqCases++;
  for(phase=0;phase<2;phase++)for(i=0;i<sizeof(speeds)/sizeof(*speeds);i++){
   SeqWorld(mode);if(phase)level.time=3750;SeqStop(speeds[i],phase?1:SCRIPTED_EXPECT_ACCEPT);
  }
 }
 if(SCRIPTED_EXPECT_ACCEPT){
  for(i=1;i<=10;i++){
   c1al14State_t before;int ok;SeqWorld(1);SeqRequest(GSC_ACTOR_LOOK_STOP,45);SeqSave();memcpy(&before,cod1GenericActors[0].lookCells,64);seqFault=i;ok=SeqInvoke();if(!seqFired||ok!=(i==10))fprintf(stderr,"seq fault=%u fired=%u accepted=%d callbacks=%u\n",i,seqFired,ok,seqCallbacks);CHECK(seqFired&&ok==(i==10));
   CHECK(!memcmp(cod1GenericActors[0].nodes,familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify))&&!memcmp(cod1GenericActors[0].names,familyNames,(size_t)familyNotify.nameCount*sizeof(*cod1GenericActors[0].names)));if(!ok)CHECK(!memcmp(cod1GenericActors[0].lookCells,&before,64));seqCases++;
  }
  for(i=0;i<6;i++){
   c1al14State_t before;SeqWorld(1);SeqRequest(GSC_ACTOR_LOOK_STOP,45);
   if(i==0){cod1GenericActors[0].notify->pending[1647]=1;cod1GenericActors[0].notify->pendingTick[1647]=3750;}
   if(i==1){cod1GenericActors[0].tick=3850;}
   if(i==2){seqRequest.scalar_bits[0]=0x7f800000u;}
   if(i==3){((c1al14State_t*)cod1GenericActors[0].lookCells)->active=2;}
   if(i==4){seqRequest.runtime_identity++;}
   if(i==5){seqRequest.catalog_identity++;}
   memcpy(&before,cod1GenericActors[0].lookCells,64);SeqSave();CHECK(!SeqInvoke()&&!memcmp(cod1GenericActors[0].lookCells,&before,64));CHECK(!memcmp(cod1GenericActors[0].nodes,familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify)));seqCases++;
  }
  SeqWorld(1);SeqRequest(GSC_ACTOR_LOOK_STOP,45);((c1al14State_t*)cod1GenericActors[0].lookCells)->ready=0;CHECK(SeqInvoke());seqCases++;
  SeqWorld(1);SeqRequest(GSC_ACTOR_LOOK_NODES,0);SeqSave();CHECK(!SeqInvoke());SeqStable();seqCases++;
  SeqWorld(1);SeqRequest(GSC_ACTOR_LOOK_STOP,45);seqMutation.q=seqRequest;seqMutation.frame=1;CHECK(!ActorLookStateOnlyProposal(ActorLookApply,&seqMutation));seqMutation.frame=0;seqMutation.q.method=GSC_ACTOR_LOOK_NODES;CHECK(!ActorLookStateOnlyProposal(ActorLookApply,&seqMutation));seqCases++;
 }
 SACleanup();C1ASB14_Free(&cod1ScriptedResources.bank);C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("LOOK_STATE_SEQUENCE_RESULT cases=%u expected=%u actual_named_registration=1 stop_commands=0 nodes_prephase_refused=1 no_clock_step=1\n",seqCases,SCRIPTED_EXPECT_ACCEPT);return 0;
}

/* Actual named registration, NODES Apply/Core and phase lease. Inherited
 * Session/controller/resource lifecycle classifiers remain boundary leaves. */
#include "nodes_state_base.inc"
static unsigned nodeCases,nodeCallbacks,nodeFault,nodeFired;
static GscActorLookRequest nodeRequest;
static C1GARecord nodeExpected;
static int NodeCurrent(void*ctx){C1GARecord*r=cod1GenericActors;(void)ctx;++nodeCallbacks;
 if(nodeCallbacks==2&&nodeFault){nodeFired=1;switch(nodeFault){
  case 1:nodeRequest.scalar_bits[0]^=1;break;case 2:cod1EntityGeneration[nodeRequest.entity.slot]++;break;
  case 3:r->revision++;break;case 4:return 0;case 5:cod1FaceFrames[0].open=1;break;
  case 6:cod1FaceFrames[0].count=1;break;case 7:cod1FaceFrames[0].poisoned=1;break;
  case 8:cod1FaceFrames[0].done^=1;break;case 9:commandPhase.generation++;break;
  case 10:commandLive=0;break;case 11:commandPhase.session++;break;
  case 12:cod1GenericLookRevision++;break;case 13:cod1FaceResources.revision++;break;
  case 14:cod1ScriptedResources.revision++;break;case 15:cod1JumperResources.revision++;break;
  case 16:cod1LocoResources.revision++;break;case 17:r->notify=NULL;break;case 18:level.time++;break;
  case 19:{C1ALMutation nested={0};nested.q=nodeRequest;CHECK(!ActorGenericTransaction(&nodeRequest.entity,nodeRequest.runtime_identity,nodeRequest.catalog_identity,nodeRequest.now_ms,&nodeRequest,sizeof(nodeRequest),saError,sizeof(saError),NodeCurrent,NULL,ActorLookApply,&nested));break;}
  default:CHECK(0);
 }}return level.time==nodeRequest.now_ms&&cod1EntityEpoch==nodeRequest.entity.epoch;
}
static void NodePrepare(void){
 SeqRequest(GSC_ACTOR_LOOK_NODES,0);nodeRequest=seqRequest;nodeCallbacks=nodeFault=nodeFired=0;SeqSave();
 CHECK(ActorGenericClone(&nodeExpected,cod1GenericActors));{C1ALMutation m={0};m.q=nodeRequest;CHECK(ActorLookApply(&nodeExpected,&m));}
}
static void NodeWorld(unsigned mode,int post){SeqWorld(mode);if(post)level.time=3750;NodePrepare();}
static int NodeInvoke(void){C1ALMutation m={0};int ok;m.q=nodeRequest;
 CHECK(!ActorLookStateOnlyProposal(ActorLookApply,&m));ok=ActorGenericTransaction(&nodeRequest.entity,nodeRequest.runtime_identity,nodeRequest.catalog_identity,nodeRequest.now_ms,&nodeRequest,sizeof(nodeRequest),saError,sizeof(saError),NodeCurrent,NULL,ActorLookApply,&m);
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.proposalStage);return ok;
}
static void NodeMatch(int ok,const uint32_t*oldLook){C1GARecord*r=cod1GenericActors;unsigned i,p;
 CHECK(r->tick==3750&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace))&&!memcmp(r->notify,&familyNotify,sizeof(familyNotify))&&!memcmp(r->names,familyNames,(size_t)familyNotify.nameCount*sizeof(*r->names)));
 CHECK(!memcmp(r->nodes,ok?nodeExpected.nodes:familyBefore,sizeof(familyBefore))&&!memcmp(r->lookCells,ok?nodeExpected.lookCells:oldLook,64));
 for(i=0;i<C1GA_COUNT;i++)if(familyNotify.flags[i].token)for(p=i;;p=cod1GenericDefinitions[p].parent){if(memcmp(r->nodes+p,familyBefore+p,sizeof(*r->nodes)))fprintf(stderr,"named=%u ancestor=%u current=%.9g/%.9g goal=%.9g/%.9g remaining=%.9g/%.9g phase=%.9g/%.9g rate=%.9g/%.9g\n",i,p,r->nodes[p].currentWeight,familyBefore[p].currentWeight,r->nodes[p].goalWeight,familyBefore[p].goalWeight,r->nodes[p].remaining,familyBefore[p].remaining,r->nodes[p].phase,familyBefore[p].phase,r->nodes[p].rate,familyBefore[p].rate);CHECK(!memcmp(r->nodes+p,familyBefore+p,sizeof(*r->nodes)));if(!p)break;}
}
int main(void){unsigned mode,phase,i;ScriptedAssets();
 for(mode=0;mode<3;mode++)for(phase=0;phase<2;phase++){
  C1GARecord*r;uint32_t cells[16];uint64_t revision;int ok;NodeWorld(mode,phase);r=cod1GenericActors;memcpy(cells,r->lookCells,64);revision=r->revision;if(phase)commandLive=0;
  ok=NodeInvoke();CHECK(ok==(phase?1:SCRIPTED_EXPECT_ACCEPT));NodeMatch(ok,cells);CHECK(r->revision==revision+(ok?1:0));nodeCases++;ActorGenericFreeOwned(&nodeExpected);
 }
#if SCRIPTED_EXPECT_ACCEPT
 for(mode=0;mode<3;mode++){uint32_t cells[16];ScriptedWorld(mode,1647);NodePrepare();CHECK(!ActorGenericNamedActive(cod1GenericActors));memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(NodeInvoke());NodeMatch(1,cells);nodeCases++;ActorGenericFreeOwned(&nodeExpected);}
 for(mode=0;mode<3;mode++){
  NodeWorld(mode,0);CHECK(NodeInvoke());ActorGenericFreeOwned(&nodeExpected);
  SeqRequest(GSC_ACTOR_LOOK_TARGET,45);CHECK(SeqInvoke());SeqRequest(GSC_ACTOR_LOOK_YAW_LIMITS,30);{float limits[3]={30,60,.25f};memcpy(seqRequest.scalar_bits,limits,12);}CHECK(SeqInvoke());SeqStop(1000,1);SeqRequest(GSC_ACTOR_LOOK_TARGET,45);CHECK(SeqInvoke());CHECK(((c1al14State_t*)cod1GenericActors[0].lookCells)->ready&&((c1al14State_t*)cod1GenericActors[0].lookCells)->active&&cod1GenericActors[0].tick==3750);nodeCases++;
 }
 for(i=1;i<=19;i++){
  C1GANotifyState*owned;uint32_t cells[16];int ok;NodeWorld(1,0);owned=cod1GenericActors[0].notify;memcpy(cells,cod1GenericActors[0].lookCells,64);nodeFault=i;ok=NodeInvoke();CHECK(nodeFired&&ok==(i==19));if(i==17)cod1GenericActors[0].notify=owned;
  CHECK(!memcmp(cod1GenericActors[0].nodes,ok?nodeExpected.nodes:familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify))&&!memcmp(cod1GenericActors[0].lookCells,ok?nodeExpected.lookCells:cells,64));nodeCases++;ActorGenericFreeOwned(&nodeExpected);
 }
 for(i=0;i<9;i++){
  uint32_t cells[16];NodeWorld(1,0);
  if(i==0)nodeRequest.animation[1].runtime_identity++;
  if(i==1)nodeRequest.animation[1].name[0]^=1;
  if(i==2)nodeRequest.animation[1]=nodeRequest.animation[0];
  if(i==3)nodeRequest.catalog_identity++;
  if(i==4)commandPhase.previousTime=3700;
  if(i==5)commandLive=0;
  if(i==6){cod1GenericActors[0].notify->pending[1647]=1;cod1GenericActors[0].notify->pendingTick[1647]=3750;}
  if(i==7)cod1GenericActors[0].detachedMG=1;
  if(i==8)nodeRequest.now_ms++;
  SeqSave();memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(!NodeInvoke());NodeMatch(0,cells);nodeCases++;ActorGenericFreeOwned(&nodeExpected);
 }
 /* A real named registration with a still-blending shared straight ancestor
   * is not independent: do not snap that ancestor to admit a prephase reset. */
 ScriptedWorld(1,1647);CHECK(ScriptedInvoke());SeqRequest(GSC_ACTOR_LOOK_NODES,0);nodeRequest=seqRequest;nodeCallbacks=nodeFault=nodeFired=0;SeqSave();{uint32_t cells[16];memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(ActorGenericClone(&nodeExpected,cod1GenericActors));{C1ALMutation m={0};m.q=nodeRequest;CHECK(ActorLookApply(&nodeExpected,&m));}CHECK(!NodeInvoke());NodeMatch(0,cells);ActorGenericFreeOwned(&nodeExpected);nodeCases++;}
 for(i=0;i<4;i++){
  NodeWorld(1,0);CHECK(ActorLookCommandPreservesNamed(cod1GenericActors,&nodeExpected));
  if(i==0)nodeExpected.nodes[1647].rate+=1;if(i==1)nodeExpected.nodes[0].currentWeight=.5f;if(i==2)nodeExpected.names[0].text[0]^=1;if(i==3)nodeExpected.notify->serial++;
  CHECK(!ActorLookCommandPreservesNamed(cod1GenericActors,&nodeExpected));nodeCases++;ActorGenericFreeOwned(&nodeExpected);
 }
#endif
 SACleanup();C1ASB14_Free(&cod1ScriptedResources.bank);C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("LOOK_NODES_COMMAND_RESULT cases=%u expected=%u actual_named_registration=1 deep_clone=1 no_clock_step=1 named_ancestors_preserved=1\n",nodeCases,SCRIPTED_EXPECT_ACCEPT);return 0;
}

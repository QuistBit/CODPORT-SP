/* Typed original binding/resource domain, plus actual original-script eye
 * command consumers under a genuinely registered named clip. */
#include "typed_nodes_base.inc"
static unsigned typedCases,eyeCases;
static void TypedPrepare(unsigned mode,unsigned post,unsigned group){unsigned i;uint32_t ids[3];c1al14State_t state;c1al14Result_t result;
 static const unsigned permutation[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
 ScriptedWorld(mode,1647);if(post)level.time=3750;SeqRequest(GSC_ACTOR_LOOK_NODES,0);nodeRequest=seqRequest;nodeCallbacks=nodeFault=nodeFired=0;
 if(group<6)for(i=0;i<3;i++)nodeRequest.animation[i]=seqRequest.animation[permutation[group][i]];
 else for(i=0;i<3;i++){static const unsigned index[2][3]={{0,1,2},{7,25,11}};unsigned n=ActorGenericOrdinal(c1al14Names[index[group-6][i]]);CHECK(n);nodeRequest.animation[i]=SARequest(0,n,1).animation[0];}
 SeqSave();CHECK(ActorGenericClone(&nodeExpected,cod1GenericActors));memcpy(&state,nodeExpected.lookCells,64);for(i=0;i<3;i++)ids[i]=nodeRequest.animation[i].ordinal;
 CHECK(C1AL14_Nodes(&state,ids,nodeRequest.now_ms,&result)&&result.count==3);
 CHECK(result.command[0].kind==97&&result.command[0].node==ids[1]&&result.command[1].kind==97&&result.command[1].node==ids[2]&&result.command[2].kind==109&&result.command[2].node==ids[0]);
 for(i=0;i<3;i++){c1al14Command_t*q=result.command+i;if(q->kind==97)CHECK(C1AGT14_Clear(cod1GenericDefinitions,nodeExpected.nodes,C1GA_COUNT,q->node,q->blend));else CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,nodeExpected.nodes,C1GA_COUNT,q->node,q->weight,q->blend,q->rate,0));}
 memcpy(nodeExpected.lookCells,&result.state,64);
}
int main(void){unsigned mode,phase,group,i;ScriptedAssets();
 for(mode=0;mode<3;mode++)for(phase=0;phase<2;phase++)for(group=0;group<8;group++){
  uint32_t cells[16];uint64_t revision;int ok;TypedPrepare(mode,phase,group);memcpy(cells,cod1GenericActors[0].lookCells,64);revision=cod1GenericActors[0].revision;ok=NodeInvoke();CHECK(ok==(SCRIPTED_EXPECT_ACCEPT||group==0));NodeMatch(ok,cells);CHECK(cod1GenericActors[0].revision==revision+(ok?1:0));ActorGenericFreeOwned(&nodeExpected);typedCases++;
 }
#if SCRIPTED_EXPECT_ACCEPT
 for(i=0;i<9;i++){
  uint32_t cells[16];TypedPrepare(1,0,6);
  if(i==0)nodeRequest.animation[1].runtime_identity++;
  if(i==1)nodeRequest.animation[1].flags^=1;
  if(i==2)nodeRequest.animation[1].name[0]^=1;
  if(i==3)strcpy(nodeRequest.animation[1].tree,"wrong");
  if(i==4)nodeRequest.animation[1].ordinal=C1GA_COUNT;
  if(i==5)memset(nodeRequest.animation[1].name,'x',sizeof(nodeRequest.animation[1].name));
  if(i==6)nodeRequest.animation[1]=nodeRequest.animation[0];
  if(i==7)nodeRequest.animation[1]=SARequest(0,0,1).animation[0];
  if(i==8)saResourceReady=0;
  SeqSave();memcpy(cells,cod1GenericActors[0].lookCells,64);{int ok=NodeInvoke();if(ok)fprintf(stderr,"typed refusal i=%u general=%d epoch=%llu\n",i,ActorGeneralClockActiveView(cod1GenericActors,NULL),(unsigned long long)cod1GenericLookEpoch);CHECK(!ok);}NodeMatch(0,cells);ActorGenericFreeOwned(&nodeExpected);typedCases++;
 }
 /* Preserve the qualified named domain, including refusal of new bindings. */
 for(mode=0;mode<3;mode++)for(phase=0;phase<2;phase++){
  uint32_t cells[16];NodeWorld(mode,phase);memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(NodeInvoke());NodeMatch(1,cells);ActorGenericFreeOwned(&nodeExpected);typedCases++;
  NodeWorld(mode,phase);{GscAnimationLengthRequest a=nodeRequest.animation[1];nodeRequest.animation[1]=nodeRequest.animation[2];nodeRequest.animation[2]=a;}memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(!NodeInvoke());NodeMatch(0,cells);ActorGenericFreeOwned(&nodeExpected);typedCases++;
 }
 ScriptedWorld(1,1647);CHECK(ScriptedInvoke());SeqRequest(GSC_ACTOR_LOOK_NODES,0);nodeRequest=seqRequest;nodeCallbacks=nodeFault=nodeFired=0;SeqSave();CHECK(ActorGenericClone(&nodeExpected,cod1GenericActors));{C1ALMutation m={0};m.q=nodeRequest;CHECK(ActorLookApply(&nodeExpected,&m));}{uint32_t cells[16];memcpy(cells,cod1GenericActors[0].lookCells,64);CHECK(!NodeInvoke());NodeMatch(0,cells);}ActorGenericFreeOwned(&nodeExpected);typedCases++;
 for(i=0;i<5;i++){
  NodeWorld(1,0);ActorGenericFreeOwned(&nodeExpected);SeqSave();commandRequest=SARequest(0,ActorGenericOrdinal("eyes_straight"),1);commandRequest.method=GSC_ACTOR_ANIMATION_SET;{float blend=.1f;memcpy(commandRequest.scalar_bits+1,&blend,4);}
  if(i==0){float w=.5f;memcpy(commandRequest.scalar_bits,&w,4);}if(i==1){float rate=2;memcpy(commandRequest.scalar_bits+2,&rate,4);}if(i==2){float blend=0;memcpy(commandRequest.scalar_bits+1,&blend,4);}
  if(i==3){cod1GenericActors[0].notify->pending[1647]=1;cod1GenericActors[0].notify->pendingTick[1647]=3750;SeqSave();}if(i==4){commandRequest=SARequest(0,1647,cod1GenericActors[0].nodes[1647].goalWeight);commandRequest.method=GSC_ACTOR_ANIMATION_SET;{float blend=.1f;memcpy(commandRequest.scalar_bits+1,&blend,4);}}
  callbacks=fault=fired=0;CHECK(!CommandInvoke());CHECK(!memcmp(cod1GenericActors[0].nodes,familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify))&&!memcmp(cod1GenericActors[0].names,familyNames,(size_t)familyNotify.nameCount*sizeof(*cod1GenericActors[0].names)));eyeCases++;
 }
 /* Real lookAtTarget/finishLookAt SetAnim consumers; numerical kernels and
  * named ownership are production. This is not script/notify execution. */
 for(mode=0;mode<3;mode++)for(phase=0;phase<2;phase++)for(group=0;group<13;group++){
  C1GARecord expected={0};uint32_t cells[16];unsigned n;float weight;int mutationOK;NodeWorld(mode,phase);ActorGenericFreeOwned(&nodeExpected);
  n=ActorGenericOrdinal(group<12?c1al14Names[group/3]:"eyes_straight");CHECK(n);weight=group<12?(group%3==0?0:group%3==1?.25f:1):1;
  commandRequest=SARequest(0,n,weight);commandRequest.method=GSC_ACTOR_ANIMATION_SET;{float blend=.1f;memcpy(commandRequest.scalar_bits+1,&blend,4);}callbacks=fault=fired=0;SeqSave();memcpy(cells,cod1GenericActors[0].lookCells,64);
  CHECK(ActorGenericClone(&expected,cod1GenericActors));mutationOK=ActorGenericMutate(&expected,&commandRequest);if(!mutationOK)fprintf(stderr,"eye mutation node=%u name=%s weight=%.9g phase=%u mode=%u\n",n,cod1GenericNames[n].name,weight,phase,mode);CHECK(mutationOK);CHECK(CommandInvoke());
  CHECK(!memcmp(cod1GenericActors[0].nodes,expected.nodes,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify))&&!memcmp(cod1GenericActors[0].names,familyNames,(size_t)familyNotify.nameCount*sizeof(*cod1GenericActors[0].names))&&!memcmp(cod1GenericActors[0].lookCells,cells,64)&&cod1GenericActors[0].tick==3750&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));
  ActorGenericFreeOwned(&expected);eyeCases++;
 }
#else
 for(mode=0;mode<3;mode++)for(phase=0;phase<2;phase++){
  C1GARecord expected={0};int ok,want=phase&&mode!=2;NodeWorld(mode,phase);ActorGenericFreeOwned(&nodeExpected);SeqSave();commandRequest=SARequest(0,ActorGenericOrdinal("eyes_straight"),1);commandRequest.method=GSC_ACTOR_ANIMATION_SET;{float blend=.1f;memcpy(commandRequest.scalar_bits+1,&blend,4);}callbacks=fault=fired=0;
  CHECK(ActorGenericClone(&expected,cod1GenericActors)&&C1AGT14_SetAnim(cod1GenericDefinitions,expected.nodes,C1GA_COUNT,ActorGenericOrdinal("eyes_straight"),1,.1f,1,0));ok=CommandInvoke();
  if(ok!=want)fprintf(stderr,"eyecontrol mode=%u phase=%u ok=%d wanted=%d\n",mode,phase,ok,want);
  CHECK(ok==want&&!memcmp(cod1GenericActors[0].nodes,ok?expected.nodes:familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify)));ActorGenericFreeOwned(&expected);eyeCases++;
 }
#endif
 SACleanup();C1ASB14_Free(&cod1ScriptedResources.bank);C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("LOOK_TYPED_NODES_RESULT cases=%u typed_cases=%u eye_cases=%u expected=%u actual_resources=1 no_clock_step=1 named_domain_retained=1\n",typedCases+eyeCases,typedCases,eyeCases,SCRIPTED_EXPECT_ACCEPT);return 0;
}

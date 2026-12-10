/* Real Scripted registration followed by the real Generic transaction.
 * Resource/VM/controller lifecycle boundary services are inherited from E0185. */
static unsigned familyNamedBranch;
#include "family_scripted_base.inc"
static unsigned familyCases;
static c1atl14Node_t familyBefore[C1GA_COUNT],familyExpected[C1GA_COUNT];
static C1GANotifyState familyNotify;
static unsigned char familyNames[C1GA_COUNT*sizeof(*((C1GARecord*)0)->names)],familyLook[64];
static void FamilyWorld(unsigned mode,unsigned method,unsigned target,unsigned stop){
 ScriptedWorld(mode,1647);CHECK(ScriptedInvoke());
 CHECK(ActorGenericNamedActive(cod1GenericActors)&&cod1GenericActors[0].notify->flags[1647].token);
 commandRequest=SARequest(0,target,.75f);commandRequest.method=method;
 commandRequest.animation[1]=SARequest(0,stop,1).animation[0];callbacks=fault=fired=familyNamedBranch=0;saError[0]=0;
 memcpy(familyBefore,cod1GenericActors[0].nodes,sizeof(familyBefore));familyNotify=*cod1GenericActors[0].notify;beforeFace=cod1FaceFrames[0];memcpy(familyNames,cod1GenericActors[0].names,(size_t)familyNotify.nameCount*sizeof(*cod1GenericActors[0].names));memcpy(familyLook,cod1GenericActors[0].lookCells,64);
}
static void FamilyProtected(void){unsigned i,p;C1GARecord*r=cod1GenericActors;
 CHECK(!memcmp(r->notify,&familyNotify,sizeof(familyNotify))&&!memcmp(r->names,familyNames,(size_t)familyNotify.nameCount*sizeof(*r->names))&&!memcmp(r->lookCells,familyLook,64)&&!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace))&&r->tick==3750);
 for(i=0;i<C1GA_COUNT;i++)if(familyNotify.flags[i].token)for(p=i;;p=cod1GenericDefinitions[p].parent){
  CHECK(!memcmp(r->nodes+p,familyBefore+p,sizeof(*r->nodes)));if(!p)break;
 }
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
}
static int FamilyExpected(unsigned target,unsigned stop,int restart){unsigned i,p,sync;float f[3];
 memcpy(familyExpected,familyBefore,sizeof(familyBefore));memcpy(f,commandRequest.scalar_bits,sizeof(f));
 sync=target;while(sync&&(!cod1GenericDefinitions[sync].children||!(cod1GenericDefinitions[sync].flags&4)))sync=cod1GenericDefinitions[sync].parent;
 for(i=0;i<C1GA_COUNT;i++)if(familyNotify.flags[i].token)if(C1AGT14_Descendant(cod1GenericDefinitions,i,stop)||(sync&&C1AGT14_Descendant(cod1GenericDefinitions,i,sync)))return 0;
 if(!C1AKR14_Select(cod1GenericDefinitions,familyExpected,C1GA_COUNT,target,stop,f[0],f[1],f[2],restart))return 0;
 for(i=0;i<C1GA_COUNT;i++)if(familyNotify.flags[i].token)for(p=i;;p=cod1GenericDefinitions[p].parent){if(memcmp(familyBefore+p,familyExpected+p,sizeof(*familyBefore)))return 0;if(!p)break;}
 return 1;
}
int main(void){unsigned mode,i,force,rootDepth,accepted=0,refused=0;ScriptedAssets();
 for(mode=0;mode<3;mode++){
  int ok;uint64_t revision;float f[3];FamilyWorld(mode,GSC_ACTOR_ANIMATION_KNOB_ALL,2044,2040);revision=cod1GenericActors[0].revision;
  memcpy(familyExpected,familyBefore,sizeof(familyBefore));memcpy(f,commandRequest.scalar_bits,sizeof(f));
  CHECK(C1AKR14_Select(cod1GenericDefinitions,familyExpected,C1GA_COUNT,2044,2040,f[0],f[1],f[2],0));
  ok=CommandInvoke();CHECK(familyNamedBranch==1);CHECK(ok==SCRIPTED_EXPECT_ACCEPT);FamilyProtected();
  CHECK(cod1GenericActors[0].revision==revision+(ok?1:0));CHECK(!memcmp(cod1GenericActors[0].nodes,ok?familyExpected:familyBefore,sizeof(familyBefore)));familyCases++;
 }
 if(SCRIPTED_EXPECT_ACCEPT){
  /* Actual standing/crouched/corner/sniper resource variants and both stop depths. */
  const unsigned leaves[]={4,7,8,12,21,22,25,26,30,39};
  for(mode=0;mode<3;mode++)for(i=0;i<sizeof(leaves)/sizeof(*leaves);i++)for(force=0;force<2;force++)for(rootDepth=0;rootDepth<2;rootDepth++){
   unsigned n=ActorGenericOrdinal(c1al14Names[leaves[i]]),stop=cod1GenericDefinitions[n].parent;int expected,ok;uint64_t revision;
   if(rootDepth)stop=cod1GenericDefinitions[stop].parent;
   FamilyWorld(mode,force?GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART:GSC_ACTOR_ANIMATION_KNOB_ALL,n,stop);revision=cod1GenericActors[0].revision;expected=FamilyExpected(n,stop,force);
   ok=CommandInvoke();CHECK(familyNamedBranch==1&&ok==expected);FamilyProtected();CHECK(cod1GenericActors[0].revision==revision+(ok?1:0));CHECK(!memcmp(cod1GenericActors[0].nodes,ok?familyExpected:familyBefore,sizeof(familyBefore)));if(ok)accepted++;else refused++;familyCases++;
  }
  for(i=1;i<=19;i++){
   C1GANotifyState*owned;int ok;FamilyWorld(1,GSC_ACTOR_ANIMATION_KNOB_ALL,2044,2040);CHECK(FamilyExpected(2044,2040,0));owned=cod1GenericActors[0].notify;fault=i;
   ok=CommandInvoke();CHECK(fired&&ok==(i==19));if(i==17)cod1GenericActors[0].notify=owned;
   CHECK(!memcmp(cod1GenericActors[0].nodes,ok?familyExpected:familyBefore,sizeof(familyBefore))&&!memcmp(cod1GenericActors[0].notify,&familyNotify,sizeof(familyNotify))&&!memcmp(cod1GenericActors[0].names,familyNames,(size_t)familyNotify.nameCount*sizeof(*cod1GenericActors[0].names))&&!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);familyCases++;
  }
  for(i=0;i<7;i++){
   FamilyWorld(1,GSC_ACTOR_ANIMATION_KNOB_ALL,2044,2040);
   if(i==0)commandRequest.animation[1]=commandRequest.animation[0];
   if(i==1)commandRequest.animation[1]=SARequest(0,1647,1).animation[0];
   if(i==2)commandRequest.animation[1]=SARequest(0,0,1).animation[0];
   if(i==3)commandRequest.animation[1].runtime_identity++;
   if(i==4)commandRequest.animation[1].name[0]^=1;
   if(i==5){cod1GenericActors[0].notify->pending[1647]=1;cod1GenericActors[0].notify->pendingTick[1647]=3750;familyNotify=*cod1GenericActors[0].notify;}
   if(i==6)commandPhase.previousTime=3700;
   CHECK(!CommandInvoke());FamilyProtected();CHECK(!memcmp(cod1GenericActors[0].nodes,familyBefore,sizeof(familyBefore)));familyCases++;
  }
 }
 SACleanup();C1ASB14_Free(&cod1ScriptedResources.bank);C1AUT14_Free(&cod1GenericUnmountedBank);for(mode=0;mode<5;mode++)C1AR14_Free(saRoots[mode]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("LOOK_FAMILY_RESULT cases=%u expected=%u variant_accept=%u variant_refuse=%u actual_named_registration=1 generic_transaction=1 protected_named_ancestors=1\n",familyCases,SCRIPTED_EXPECT_ACCEPT,accepted,refused);return 0;
}

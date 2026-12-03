/* E0032 actual-source private sampling candidate plus unchanged E31 workload. */
static void FSFunctional(void);
#include "face_sampling_primary.inc"
static unsigned fsCalls,fsAt,fsAction,fsFired,fsAllocCalls,fsAllocFail;
static void*FSAlloc(size_t n){++fsAllocCalls;return fsAllocCalls==fsAllocFail?NULL:BFBMalloc(n);}
#define malloc FSAlloc
#define free BFBFree
#include "face_sampling_alloc_public.inc"
#undef malloc
#undef free
static cod1ActorRecord_t fsActor;
static gentity_t fsEntity;
static C1GARecord fsHeader;
static SASnapshot fsGeneric;
static uint64_t fsEpoch,fsReady;
static uint32_t fsGeneration;
static int FSCurrent(void*ctx){unsigned a=*(unsigned*)ctx;C1GARecord*r=cod1GenericActors+a;++fsCalls;
 if(fsAction&&fsCalls==fsAt){fsFired=1;switch(fsAction){
 case 1:return 0;case 2:cod1Actors[a].defaults.lifeWords[0]^=1;break;
 case 3:++g_entities[r->lease.entity.slot].health;break;case 4:++r->revision;break;
 case 5:r->notify=NULL;break;case 6:++cod1EntityGeneration[r->lease.entity.slot];break;
 case 7:++cod1EntityEpoch;break;case 8:cod1GenericOperation.cancelled=1;break;
 case 9:cod1FaceResources.epoch=0;break;case 10:bfbRequests[a].receiver.generation^=1;break;
 case 11:++r->notify->ownerIdentity;break;case 12:++level.time;break;
 case 13:ActorXAnimRetire(a);ActorGenericFreeOwned(r);memset(r,0,sizeof(*r));break;
 }}return 1;
}
static void FSSave(void){C1GARecord*r=cod1GenericActors;fsActor=cod1Actors[0];fsEntity=g_entities[r->lease.entity.slot];fsHeader=*r;
 CHECK(r->notify->nameCount<=C1GA_COUNT);memcpy(fsGeneric.nodes,r->nodes,sizeof(fsGeneric.nodes));fsGeneric.notify=*r->notify;memset(fsGeneric.names,0,sizeof(fsGeneric.names));memcpy(fsGeneric.names,r->names,r->notify->nameCount*sizeof(*r->names));fsEpoch=cod1EntityEpoch;fsReady=cod1FaceResources.epoch;fsGeneration=cod1EntityGeneration[r->lease.entity.slot];}
static void FSUndoFault(void){C1GARecord*r=cod1GenericActors;switch(fsAction){case 2:cod1Actors[0].defaults.lifeWords[0]^=1;break;case 3:--g_entities[fsHeader.lease.entity.slot].health;break;case 4:--r->revision;break;case 5:r->notify=fsHeader.notify;break;case 6:--cod1EntityGeneration[fsHeader.lease.entity.slot];break;case 7:--cod1EntityEpoch;break;case 9:cod1FaceResources.epoch=fsReady;break;case 10:bfbRequests[0].receiver.generation^=1;break;case 11:--r->notify->ownerIdentity;break;case 12:--level.time;break;}}
static void FSStateSame(void){C1GARecord*r=cod1GenericActors;CHECK(!memcmp(&fsActor,cod1Actors,sizeof(fsActor))&&!memcmp(&fsEntity,g_entities+fsHeader.lease.entity.slot,sizeof(fsEntity))&&!memcmp(&fsHeader,r,sizeof(*r))&&!memcmp(fsGeneric.nodes,r->nodes,sizeof(fsGeneric.nodes))&&!memcmp(&fsGeneric.notify,r->notify,sizeof(fsGeneric.notify))&&!memcmp(fsGeneric.names,r->names,r->notify->nameCount*sizeof(*r->names))&&cod1EntityEpoch==fsEpoch&&cod1FaceResources.epoch==fsReady&&cod1EntityGeneration[fsHeader.lease.entity.slot]==fsGeneration);}
static void FSProjection(unsigned a,float w[98],float p[2][21]){unsigned i;memset(w,0,98*sizeof(float));memset(p,0,42*sizeof(float));for(i=0;i<C1AFU14_NODES;++i){const c1afu14Definition_t*d=c1afu14Definitions+i;w[i]=cod1GenericActors[a].nodes[d->ordinal].currentWeight;if(d->phase>=0)p[0][d->phase]=cod1GenericActors[a].nodes[d->ordinal].phase;}}
static void FSFunctional(void){unsigned k,a=0,i,j,leaf=0;static const char*names[]={"public_owner1","public_owner32","refuse_first","refuse_second","actor_first","actor_second","entity_first","entity_second","revision_first","revision_second","notify_first","generation_first","epoch_first","cancel_first","ready_first","uncovered_weighted_leaf","native_off_projection","name_fault","parent_fault","busy_refusal","input_first","identity_first","time_first","tick_mismatch","alias_outputs","malloc_first","malloc_second","null_input","lease_admission","owner_payload_teardown_fresh_world"};
 for(k=0;k<30;++k){float w[98],p[2][21],ew[98],ep[2][21],beforeW[98],beforeP[2][21];unsigned accepted=k<2||k==16,owners=k==1?32:1,projected=0,observedCalls,observedFired;uint64_t wh=0,ph=0;unsigned oldParent=0,ordinal=0;char oldName=0;c1atl14Node_t oldNode;uint64_t oldRevision=0;int oldTick=0;
  BFBWorld(owners,1);fsCalls=fsFired=fsAction=0;fsAt=1;
  if(k>=2&&k<=14){fsAction=k<=3?1:k<=5?2:k<=7?3:k<=9?4:k==10?5:k==11?6:k==12?7:k==13?8:9;fsAt=(k==3||k==5||k==7||k==9)?2:1;}
  if(k==15){for(i=1;i<C1GA_COUNT&&!leaf;++i)if(!cod1GenericDefinitions[i].children){int covered=0;for(j=0;j<C1AFU14_NODES;++j)if(c1afu14Definitions[j].ordinal==i&&c1afu14Definitions[j].leaf>=0)covered=1;if(!covered)leaf=i;}CHECK(leaf);oldNode=cod1GenericActors[0].nodes[leaf];oldRevision=cod1GenericActors[0].revision;cod1GenericActors[0].nodes[leaf].currentWeight=cod1GenericActors[0].nodes[leaf].goalWeight=1;++cod1GenericActors[0].revision;}
  if(k==16||k==17||k==18)cod1NativeAnimEnabled=0;
  if(k==17){for(i=0;i<C1AFU14_NODES;++i)if(c1afu14Definitions[i].leaf>=0){ordinal=c1afu14Definitions[i].ordinal;break;}oldName=cod1GenericNames[ordinal].name[0];cod1GenericNames[ordinal].name[0]^=1;}
  if(k==18){ordinal=c1afu14Definitions[1].ordinal;oldParent=cod1GenericDefinitions[ordinal].parent;cod1GenericDefinitions[ordinal].parent^=1;}
  if(k==19)cod1GenericOperation.busy=1;
  if(k>=20&&k<=22)fsAction=k-10;
  if(k==23){oldTick=cod1GenericActors[0].tick;++cod1GenericActors[0].tick;}
  fsAllocCalls=fsAllocFail=0;if(k==25||k==26)fsAllocFail=k-24;
  if(k==28)++cod1EntityGeneration[bfbRequests[0].receiver.slot];
  if(k==29)fsAction=13;
  FSSave();
  for(a=0;a<owners;++a){int ok;memset(w,0x6d,sizeof(w));memset(p,0x6d,sizeof(p));memcpy(beforeW,w,sizeof(w));memcpy(beforeP,p,sizeof(p));FSProjection(a,ew,ep);
   if(k==25||k==26)ok=FSAllocationPublicSample(&bfbRequests[a].receiver,level.time,w,p,FSCurrent,&a);
   else ok=G_Cod1ActorFaceUnmountedSample(k==27?NULL:&bfbRequests[a].receiver,level.time,w,k==24?(float(*)[21])w:p,FSCurrent,&a);CHECK(ok==(int)accepted);
   if(accepted){CHECK(!memcmp(w,ew,sizeof(w))&&!memcmp(p,ep,sizeof(p)));++projected;}else CHECK(!memcmp(w,beforeW,sizeof(w))&&!memcmp(p,beforeP,sizeof(p)));
   wh=wh*UINT64_C(16777619)^BFBHashBytes(w,sizeof(w))^a;ph=ph*UINT64_C(16777619)^BFBHashBytes(p,sizeof(p))^a;}
  CHECK(fsCalls==(k==19||(k>=23&&k<=28)?0:accepted?2*owners:k==15||k==17||k==18||k>=20?1:k==11||k==14?2:fsAt));CHECK(fsFired==((k>=2&&k<=14)||(k>=20&&k<=22)||k==29));if(k==25||k==26)CHECK(fsAllocCalls==2);
  if(k==19)cod1GenericOperation.busy=0;
  CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.bytes&&!cod1GenericOperation.notifyStage&&!cod1GenericOperation.notifyBytes&&!cod1GenericOperation.nameStage&&!cod1GenericOperation.nameBytes);
  observedCalls=fsCalls;observedFired=fsFired;if(k==29){CHECK(!cod1GenericActors[0].used&&!cod1GenericActors[0].nodes&&!cod1GenericActors[0].notify&&!cod1ActorXAnim[0].identity);BFBWorld(1,1);}else{FSUndoFault();FSStateSame();}
  if(k==15){cod1GenericActors[0].nodes[leaf]=oldNode;cod1GenericActors[0].revision=oldRevision;}
  if(k==16||k==17||k==18)cod1NativeAnimEnabled=1;if(k==17)cod1GenericNames[ordinal].name[0]=oldName;if(k==18)cod1GenericDefinitions[ordinal].parent=oldParent;if(k==23)cod1GenericActors[0].tick=oldTick;if(k==28)--cod1EntityGeneration[bfbRequests[0].receiver.slot];
  fsCalls=fsFired=fsAction=0;fsAt=0;a=0;FSProjection(0,ew,ep);CHECK(G_Cod1ActorFaceUnmountedSample(&bfbRequests[0].receiver,level.time,w,p,FSCurrent,&a)&&fsCalls==2&&!memcmp(w,ew,sizeof(w))&&!memcmp(p,ep,sizeof(p)));
  printf("FACE_SAMPLING_CASE {\"case\":%u,\"name\":\"%s\",\"accepted\":%s,\"owners\":%u,\"projected\":%u,\"callbacks\":%u,\"fault_fired\":%u,\"weights_hash\":\"%016" PRIx64 "\",\"phases_hash\":\"%016" PRIx64 "\",\"owner0_full_owned_state_restored\":%s,\"owner0_payload_cleared_world_rebuilt\":%s,\"recovery\":true}\n",k,names[k],accepted?"true":"false",owners,projected,observedCalls,observedFired,wh,ph,k==29?"false":"true",k==29?"true":"false");
 }
 puts("FACE_SAMPLING_RESULT {\"schema\":1,\"cases\":30,\"same_world_recoveries\":29,\"fresh_world_recoveries\":1,\"public_callbacks_preserved\":true,\"whole_game_acceptance\":false}");
}

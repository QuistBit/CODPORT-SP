/* Proof-only Core commit integration. Both sides disable the E0027 outside
 * capture wrapper. Only the declared generated Core candidate calls helper. */
#include <stdint.h>
#include <inttypes.h>
static unsigned lcmCurrentSeen,lcmCurrentAtHelper,lcmPending,lcmHook;
static uint64_t lcmCalls,lcmForwards,lcmReturns,lcmLastCalls,lcmLastForwards,lcmLastReturns;
static void LCMCurrent(unsigned,unsigned);
static void LCMCoreReturned(void);
static void LCMLegacyPath(const char*);
static void LCMPreparePacket(unsigned);
static void LCMValidatePacket(void*,const void*);
#include "core_metadata_base.inc"
#include "core_metadata_build.inc"
static unsigned lcmCases;
static cod1ActorAnimationNotify_t lcmExpectedPacket;static int lcmHaveExpectedPacket;
static void LCMPreparePacket(unsigned actor){C1GARecord*r=cod1GenericActors+actor;unsigned n;lcmHaveExpectedPacket=0;memset(&lcmExpectedPacket,0,sizeof(lcmExpectedPacket));
 if(!r->used||!r->notify)return;
 for(n=1;n<C1GA_COUNT;++n)if(r->notify->pending[n]){
  if(r->notify->pending[n]!=r->notify->generation[n]||r->notify->flags[n].token!=n+1||!ActorGenericName(r,n)[0]||r->notify->pendingTick[n]>level.time)return;
  CHECK(!lcmHaveExpectedPacket);lcmHaveExpectedPacket=1;lcmExpectedPacket.entity=cod1Actors[actor].owner;lcmExpectedPacket.runtime=r->runtime;lcmExpectedPacket.catalog=r->catalog;lcmExpectedPacket.owner_identity=r->notify->ownerIdentity;lcmExpectedPacket.generation=r->notify->pending[n];lcmExpectedPacket.ordinal=n;lcmExpectedPacket.produced_ms=r->notify->pendingTick[n];memcpy(lcmExpectedPacket.event,ActorGenericName(r,n),64);strcpy(lcmExpectedPacket.payload,"end");
 }
}
static void LCMValidatePacket(void*ctx,const void*input){const cod1ActorAnimationNotify_t*packet=input;uint64_t expected,actual;(void)ctx;CHECK(packet&&lcmHaveExpectedPacket&&!memcmp(packet,&lcmExpectedPacket,sizeof(*packet)));lcmHaveExpectedPacket=0;
 expected=LMHash(&lcmExpectedPacket,sizeof(lcmExpectedPacket),UINT64_C(14695981039346656037));actual=LMHash(packet,sizeof(*packet),UINT64_C(14695981039346656037));
 printf("LOOK_CORE_METADATA_PACKET {\"entity_slot\":%u,\"entity_generation\":%u,\"entity_epoch\":%" PRIu64 ",\"owner_identity\":%" PRIu64 ",\"generation\":%" PRIu64 ",\"ordinal\":%u,\"produced_ms\":%d,\"runtime\":%" PRIu64 ",\"catalog\":%" PRIu64 ",\"expected_hash\":\"%016" PRIx64 "\",\"actual_hash\":\"%016" PRIx64 "\"}\n",packet->entity.slot,packet->entity.generation,packet->entity.epoch,packet->owner_identity,packet->generation,packet->ordinal,packet->produced_ms,packet->runtime,packet->catalog,expected,actual);
}
static void LCMCurrent(unsigned actor,unsigned callback){++lcmCurrentSeen;
 if((lcmHook==1&&callback==2)||(lcmHook==3&&callback==1))CHECK(ActorXAnimAcquire(cod1GenericActors+actor));
 else if(lcmHook==2&&callback==2){ActorXAnimRetire(actor);CHECK(ActorXAnimAcquire(cod1GenericActors+actor));}
}
static void LCMCoreReturned(void){if(lcmPending){CHECK(lcmCurrentSeen==lcmCurrentAtHelper);++lcmReturns;lcmPending=0;}}
static void LCMLegacyPath(const char*name){CHECK(!lcmPending&&lcmReturns-lcmLastReturns==lcmCalls-lcmLastCalls);
 printf("LOOK_CORE_METADATA_PATH {\"name\":\"%s\",\"calls\":%" PRIu64 ",\"forwarded\":%" PRIu64 ",\"callback_free_returns\":%" PRIu64 "}\n",name,lcmCalls-lcmLastCalls,lcmForwards-lcmLastForwards,lcmReturns-lcmLastReturns);
 lcmLastCalls=lcmCalls;lcmLastForwards=lcmForwards;lcmLastReturns=lcmReturns;
}
static void LCMCase(const char*name){CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.proposalStage&&!lookBorrowed&&!lcmPending);
 printf("LOOK_CORE_METADATA_CASE {\"case\":%u,\"name\":\"%s\",\"look\":%s,\"acquired\":%s,\"digest\":\"%016" PRIx64 "\",\"active\":%d,\"pending\":%d,\"drain\":%d,\"current\":%u,\"deliver\":%u,\"trace\":\"%s\",\"closure\":%s,\"command\":%s}\n",lcmCases++,name,lmLook?"true":"false",lmAcquire?"true":"false",LMDigest(0),lmActive,lmPending,lmDrain,lmCurrents,lmDeliveries,lmTrace,cod1ActorXAnim[0].closureBaseValid?"true":"false",cod1ActorXAnim[0].commandBaseValid?"true":"false");LCMLegacyPath(name);
}
static void LCMNumeric(unsigned kind){C1GARecord*r=cod1GenericActors;unsigned n=saTargets[0];
 if(kind==0)r->nodes[n].rate=2;else{r->notify->generation[n]=++r->notify->serial;}++r->revision;
}
static void LCMExtra(void){unsigned k;uint64_t saved;static const char*names[]={"stale_numeric","stale_registration","stale_numeric_callback_acquire","stale_registration_callback_acquire","cold_callback_acquire","callback1_revision_acquire","tree_max_minus1","serial_max","pose_max","both_negative_flags","metadata_node_sequence"};
 for(k=0;k<11;++k){LMWorld(1);lcmHook=0;saved=0;
  if(k<4)LCMNumeric(k&1);if(k==2||k==3)lcmHook=1;
  if(k==4){ActorXAnimRetire(0);lcmHook=1;}
  if(k==5){lookInject=1;lookFault=LF_REVISION;lcmHook=3;}
  if(k==6){saved=cod1ActorXAnim[0].tree.revision;cod1ActorXAnim[0].tree.revision=UINT64_MAX-1;}
  if(k==7){saved=cod1ActorXAnim[0].tree.serial;cod1ActorXAnim[0].tree.serial=UINT64_MAX;}
  if(k==8){saved=cod1ActorXAnim[0].tree.serverPoseRevision;cod1ActorXAnim[0].tree.serverPoseRevision=UINT64_MAX;}
  if(k==9){unsigned n=saTargets[0];cod1GenericActors[0].notify->pending[n]=cod1GenericActors[0].notify->generation[n]+1;cod1GenericActors[0].notify->pendingTick[n]=level.time;CHECK(ActorGenericNameSet(cod1GenericActors,n,NULL,0));++cod1GenericActors[0].revision;CHECK(ActorXAnimAcquire(cod1GenericActors)&&!cod1ActorXAnim[0].closureBaseValid&&!cod1ActorXAnim[0].commandBaseValid);}
  LookSave(0);LMSave(0);
  if(k==10){uint64_t revision=cod1GenericActors[0].revision;CHECK(LookInvoke(0,30,60,0));CHECK(LookInvoke(0,60,30,0));CHECK(SAInvoke(0,saTargets[0],.5f));CHECK(cod1GenericActors[0].nodes[saTargets[0]].goalWeight==.5f);CHECK(LMOnce(0,30,60,1));CHECK(cod1GenericActors[0].revision==revision+4);}
  else{uint32_t expected[16];CHECK(LMOnce(0,30,60,1));memcpy(expected,lookBefore[0].header.lookCells,64);expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(0,k==5?2:1,expected);}
  LMDenseSparse(0);if(k==6||k==7||k==8||k==9)LMNoSparseChange(0);if(k==9)CHECK(!cod1ActorXAnim[0].closureBaseValid&&!cod1ActorXAnim[0].commandBaseValid);LCMCase(names[k]);
  /* Saturation is the asserted result above. Restore the injected private
   * counter only for teardown/next independent world, never for comparison. */
  if(k==6)cod1ActorXAnim[0].tree.revision=saved;if(k==7)cod1ActorXAnim[0].tree.serial=saved;if(k==8)cod1ActorXAnim[0].tree.serverPoseRevision=saved;
 }
}
int main(int argc,char**argv){unsigned i;if(argc!=1)return 2;CHECK(LCMInheritedEdgesMain(argc,argv)==0);
 memset(saRoots,0,sizeof(saRoots));memset(saMetadata,0,sizeof(saMetadata));SAAssets();LCMExtra();lcmHook=0;LMFunctional();
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!actorClonePool[0].nodes&&!actorClonePool[1].nodes&&!cod1GenericOperation.busy&&!lcmPending&&lcmCalls==lcmReturns);
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)CHECK(!cod1GenericActors[i].used&&!cod1GenericActors[i].nodes&&!cod1GenericActors[i].notify&&!cod1GenericActors[i].names&&!cod1ActorXAnim[i].identity);
 printf("LOOK_CORE_METADATA_RESULT {\"schema\":1,\"integrated\":%s,\"build_id\":\"%s\",\"primary_cases\":18,\"edge_cases\":4,\"seam_cases\":%u,\"calls\":%" PRIu64 ",\"forwarded\":%" PRIu64 ",\"callback_free_returns\":%" PRIu64 ",\"outside_wrapper\":false,\"production_changed\":false,\"performance_claim\":false}\n",LCM_INTEGRATED?"true":"false",LCM_BUILD_ID,lcmCases,lcmCalls,lcmForwards,lcmReturns);puts("LOOK_CORE_METADATA_CLEANUP PASS");return 0;
}

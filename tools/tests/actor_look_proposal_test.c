/* Differential owner-thread GAME proposal proof. No alternate GAME/math.
 * Exact E0024 component is retained; only a reversible Core overlay differs. */
#include <stdint.h>
#include <inttypes.h>
static void LPFence(unsigned,unsigned);
static unsigned lpProbe,lpFault,lpProbes,lpSeen,lpFallback;
static unsigned lpMethod,lpFrame;
#include "look_proposal_parent.inc"
#include "proposal_build.inc"
#include "proposal_helper.inc"
/* Selected Face provider state is absent in the inherited E15 fixture. */
static void ActorFaceFrameRetire(unsigned index,const GscEntityRef*owner){(void)index;(void)owner;}
static void ActorFaceBonesRetire(unsigned index){(void)index;}
#include "proposal_retire.inc"
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define LP_TIMING 1
#else
#define LP_TIMING 0
#endif

static unsigned lpCases;
static c1atl14Node_t *lpNodes;
static C1GANotifyState *lpNotify;
static C1GANameEntry *lpNames;
static uint64_t lpHash(const void*p,size_t n,uint64_t hash){const unsigned char*b=p;while(n--){hash^=*b++;hash*=UINT64_C(1099511628211);}return hash;}
static uint64_t LPDigest(unsigned actor){C1GARecord r=cod1GenericActors[actor];uint64_t h=UINT64_C(14695981039346656037);unsigned i;
 r.nodes=NULL;r.notify=NULL;r.names=NULL;h=lpHash(&r,sizeof(r),h);
 if(cod1GenericActors[actor].used){h=lpHash(cod1GenericActors[actor].nodes,C1GA_COUNT*sizeof(c1atl14Node_t),h);h=lpHash(cod1GenericActors[actor].notify,sizeof(C1GANotifyState),h);
  for(i=0;i<C1GA_COUNT;++i)h=lpHash(ActorGenericName(cod1GenericActors+actor,i),64,h);}
 return h;
}
static void LPWorld(unsigned actors){LookWorld(actors);lpProbe=lpFault=lpProbes=lpSeen=lpFallback=0;lpMethod=GSC_ACTOR_LOOK_YAW_LIMITS;lpFrame=0;
 lpNodes=cod1GenericActors[0].nodes;lpNotify=cod1GenericActors[0].notify;lpNames=cod1GenericActors[0].names;
}
static void LPRange(const void*p,size_t bytes){CHECK(p&&bytes&&!ActorGoalBuffers(p,bytes,NULL,0,NULL,0));++lpProbes;}
static void LPFence(unsigned actor,unsigned callback){
 if(lpFault==6&&callback==1){mutation=REUSE_SLOT;Mutate();mutation=0;return;}
 if(!lpProbe||callback!=2)return;
 ++lpSeen;
 /* Exact live header/revision, all owned bytes and GAME records are still
  * the pre-call values before the external lifecycle/fault action below. */
 LookRefused(actor,0);
 LPRange(cod1GenericOperation.stage,cod1GenericOperation.bytes);
 LPRange(cod1GenericOperation.notifyStage,cod1GenericOperation.notifyBytes);
 LPRange(cod1GenericOperation.nameStage,cod1GenericOperation.nameBytes);
#if LP_PROPOSED
 if(cod1NativeAnimEnabled&&lpMethod==GSC_ACTOR_LOOK_YAW_LIMITS&&!lpFrame){
  CHECK(cod1GenericOperation.proposalStage&&cod1GenericOperation.proposalBytes==sizeof(C1GARecord));
  LPRange(cod1GenericOperation.proposalStage,cod1GenericOperation.proposalBytes);
 }
#endif
 if(lpFault==1||lpFault==2){
  const void*n=cod1GenericOperation.stage,*notify=cod1GenericOperation.notifyStage,*names=cod1GenericOperation.nameStage;
  size_t nb=cod1GenericOperation.bytes,tb=cod1GenericOperation.notifyBytes,sb=cod1GenericOperation.nameBytes;
#if LP_PROPOSED
  const void*proposal=cod1GenericOperation.proposalStage;size_t pb=cod1GenericOperation.proposalBytes;
#endif
  if(lpFault==1)ActorGenericRetire(actor,&cod1Actors[actor].owner);else ActorGenericReset();
  CHECK(cod1GenericOperation.cancelled);LPRange(n,nb);LPRange(notify,tb);LPRange(names,sb);
#if LP_PROPOSED
  LPRange(proposal,pb);
#endif
 }else if(lpFault==3){
  GscEntityRef ref=cod1Actors[actor].owner;C1GARecord *r=cod1GenericActors+actor;
  CHECK(!ActorGenericTransaction(&ref,71,73,level.time,&ref,sizeof(ref),NULL,0,LookCurrent,&actor,ActorLookApply,NULL));
#if LP_PROPOSED
  CHECK(cod1GenericOperation.proposalStage&&cod1GenericOperation.proposalBytes==sizeof(*r));
#endif
  CHECK(cod1GenericOperation.busy&&!cod1GenericOperation.cancelled);
 }else if(lpFault==4){unsigned map[2][25];CHECK(ActorGenericMGMap(map));cod1GenericActors[actor].nodes[map[0][0]].phase=.25f;}
 else if(lpFault==5){mutation=REUSE_SLOT;Mutate();mutation=0;}
}
static int LPInvoke(unsigned actor,float a,float b,float blend,uint64_t runtime,uint64_t catalog){C1ALMutation m;GscActorLookRequest borrowed;int ok;memset(&m,0,sizeof(m));
 m.q.entity=cod1Actors[actor].owner;m.q.runtime_identity=runtime;m.q.catalog_identity=catalog;m.q.now_ms=level.time;
 m.q.precision_bits=53;m.q.method=lpMethod;m.frame=lpFrame;memcpy(m.q.scalar_bits,&a,4);memcpy(m.q.scalar_bits+1,&b,4);memcpy(m.q.scalar_bits+2,&blend,4);
 borrowed=m.q;lookObserve=1;lookCallback=0;lookBorrowed=&borrowed;
 ok=ActorGenericTransaction(&m.q.entity,runtime,catalog,level.time,&borrowed,sizeof(borrowed),saError,sizeof(saError),LookCurrent,&actor,ActorLookApply,&m);
 lookBorrowed=NULL;return ok;
}
static void LPOutput(const char*name,int ok,uint64_t clones){int stable=cod1GenericActors[0].nodes==lpNodes&&cod1GenericActors[0].notify==lpNotify&&cod1GenericActors[0].names==lpNames;
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.bytes&&!cod1GenericOperation.notifyStage&&!cod1GenericOperation.notifyBytes&&!cod1GenericOperation.nameStage&&!cod1GenericOperation.nameBytes&&!cod1GenericOperation.commandGuard);
#if LP_PROPOSED
 CHECK(!cod1GenericOperation.proposalStage&&!cod1GenericOperation.proposalBytes);
#endif
 printf("LOOK_PROPOSAL_CASE {\"case\":%u,\"name\":\"%s\",\"accepted\":%s,\"callbacks\":%u,\"digest\":\"%016" PRIx64 "\",\"pointer_stable\":%s,\"clones\":%" PRIu64 ",\"prepublication_checks\":%u,\"privacy_probes\":%u}\n",lpCases++,name,ok?"true":"false",lookCallback,LPDigest(0),stable?"true":"false",saCounts.clones-clones,lpSeen,lpProbes);
}
static void LPNumeric(const char*name,float a,float b,float blend,int ready,uint64_t revision){C1GARecord*r;c1al14State_t in;c1al14Result_t out;uint64_t clones;int expected,ok;
 LPWorld(1);r=cod1GenericActors;r->revision=revision;if(ready){r->lookCells[7]=1;r->lookCells[10]=1;r->lookCells[11]=2;r->lookCells[12]=65535;}
 LookSave(0);memcpy(&in,r->lookCells,64);expected=C1AL14_Limits(&in,a,b,blend,level.time,&out)&&revision!=UINT64_MAX;
 lpProbe=1;clones=saCounts.clones;ok=LPInvoke(0,a,b,blend,71,73);CHECK(ok==expected);
 if(ok){CHECK(out.count==0);LookMatch(0,1,(const uint32_t*)&out.state);CHECK((r->nodes==lpNodes)==LP_PROPOSED);CHECK(cod1ActorXAnim[0].importedRevision!=r->revision);CHECK(ActorXAnimAcquire(r)&&cod1ActorXAnim[0].importedRevision==r->revision);}
 else LookRefused(0,0);
 LPOutput(name,ok,clones);
}
static void LPFunctional(void){unsigned i;int ok;uint64_t clones;C1GARecord*r;
 LPNumeric("ready0",30,60,0,0,10);LPNumeric("ready1",30,60,0,1,10);LPNumeric("limits180_blend600",180,180,600,1,10);
 LPNumeric("negative_blend",30,60,-.1f,0,10);{float n;uint32_t bits=0x7fc00001;memcpy(&n,&bits,4);LPNumeric("nan_blend",30,60,n,0,10);}
 {float tiny;uint32_t bits=1;memcpy(&tiny,&bits,4);LPNumeric("tiny_blend",30,60,tiny,1,10);}
 LPNumeric("revision_max_minus1",30,60,0,0,UINT64_MAX-1);LPNumeric("revision_max",30,60,0,0,UINT64_MAX);
 for(i=1;i<=3;++i){LPWorld(1);LookSave(0);lpProbe=1;lpFault=i;clones=saCounts.clones;ok=LPInvoke(0,30,60,0,71,73);CHECK(ok==(i==3));
  if(i<3)CHECK(!cod1GenericActors[0].used);else{uint32_t expected[16]={0};expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(0,1,expected);}
  LPOutput(i==1?"callback2_retire":i==2?"callback2_reset_ranges":"callback2_reentry",ok,clones);}
 for(i=2;i>=1;--i){LPWorld(1);LookSave(0);lookInject=i;lookFault=LF_REVISION;clones=saCounts.clones;ok=LPInvoke(0,30,60,0,71,73);CHECK(ok==(i==1));
  if(i==2)LookRefused(0,1);LPOutput(i==2?"callback2_revision":"callback1_revision",ok,clones);}
 for(i=0;i<3;++i){LPWorld(1);LookSave(0);if(i==2)cod1GenericActors[0].lease.serial++;clones=saCounts.clones;ok=LPInvoke(0,30,60,0,i==0?72:71,i==1?74:73);CHECK(!ok);LPOutput(i==0?"wrong_runtime":i==1?"wrong_catalog":"wrong_lease",ok,clones);}
 for(i=0;i<4;++i){LPWorld(1);r=cod1GenericActors;clones=saCounts.clones;
  if(i==0)r->notify->nameCount=C1GA_COUNT+1;else if(i==1)r->nodes=NULL;else if(i==2)r->notify=NULL;else r->names=NULL;
  ok=LPInvoke(0,30,60,0,71,73);CHECK(!ok);
  if(i==0)r->notify->nameCount=2;else{r->nodes=lpNodes;r->notify=lpNotify;r->names=lpNames;}
  LPOutput(i==0?"bad_name_count":i==1?"missing_nodes":i==2?"missing_notify":"missing_names",ok,clones);}
 for(i=0;i<3;++i){LPWorld(1);if(i==0)cod1GenericActors[0].nodes[17].rate=-1;if(i==1)saFrameReady=0;if(i==2)saResourceReady=0;LookSave(0);clones=saCounts.clones;
  ok=LPInvoke(0,30,60,0,71,73);CHECK(!ok);LookRefused(0,0);LPOutput(i==0?"invalid_tree":i==1?"frame_guard":"resource_guard",ok,clones);}
 for(i=0;i<4;++i){LPWorld(1);if(i==0)cod1NativeAnimEnabled=0;if(i==1)lpMethod=GSC_ACTOR_LOOK_STOP;if(i==2)lpFrame=1;if(i==3)cod1GenericActors[0].tick-=50;LookSave(0);clones=saCounts.clones;
  /* The inherited dense-shape assertion is valid for each fallback. */
  lpFallback=1;ok=LPInvoke(0,30,60,0,71,73);CHECK(LP_TIMING||saCounts.clones-clones==1);LPOutput(i==0?"fallback_native_off":i==1?"fallback_stop":i==2?"fallback_frame":"fallback_advance",ok,clones);}
 LPWorld(32);for(i=0;i<32;++i)LookSave(i);clones=saCounts.clones;for(i=0;i<32;++i)CHECK(LPInvoke(i,30,60,0,71,73));
 {uint32_t expected[16]={0};expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;for(i=0;i<32;++i){LookMatch(i,1,expected);CHECK((cod1GenericActors[i].nodes==lookBefore[i].header.nodes)==LP_PROPOSED);CHECK(cod1ActorXAnim[i].importedRevision!=cod1GenericActors[i].revision);}}
 LPOutput("all32",1,clones);
 for(i=5;i<=6;++i){LPWorld(1);LookSave(0);lpProbe=1;lpFault=i;clones=saCounts.clones;ok=LPInvoke(0,30,60,0,71,73);CHECK(!ok);++lookBefore[0].actor.serial;++lookBefore[0].actor.owner.generation;++lookBefore[0].sentient.serial;++lookBefore[0].sentient.owner.generation;LookRefused(0,0);LPOutput(i==5?"callback2_slot_reuse":"callback1_slot_reuse",ok,clones);}
 LPNumeric("zero_limits",0,0,0,0,10);
 LPWorld(1);LookSave(0);lpProbe=1;lpFault=4;clones=saCounts.clones;ok=LPInvoke(0,30,60,0,71,73);CHECK(ok==LP_PROPOSED);LPOutput("raw_private_writer_counterexample",ok,clones);
}
int main(int argc,char**argv){unsigned i;int result;if(argc!=1)return 2;result=LPInheritedMain(argc,argv);CHECK(!result);memset(saRoots,0,sizeof(saRoots));memset(saMetadata,0,sizeof(saMetadata));SAAssets();LPFunctional();
 SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);
 CHECK(!actorClonePool[0].nodes&&!actorClonePool[1].nodes&&!cod1GenericOperation.busy);
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)CHECK(!cod1GenericActors[i].used&&!cod1GenericActors[i].nodes&&!cod1GenericActors[i].notify&&!cod1GenericActors[i].names&&!cod1ActorXAnim[i].identity);
 printf("LOOK_PROPOSAL_RESULT {\"schema\":1,\"proposed\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"production_changed\":false,\"performance_claim\":false}\n",LP_PROPOSED?"true":"false",LOOK_CONFIGURATION,LP_BUILD_ID,lpCases);
 puts("LOOK_PROPOSAL_CLEANUP PASS");return 0;
}

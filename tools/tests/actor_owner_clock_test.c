/* Override include search with archived baseline headers when compiling the
 * reference translation unit. See run_actor_owner_clock_test.py. */
#include <assert.h>
#include <stdio.h>
#include "cod1_actor_frame_weights14.h"
#include "cod1_actor_generic_clock14.h"

#define N 72
typedef struct {
 c1agt14Definition_t d[N];
 c1atl14Node_t n[N];
 c1afl14State_t f[N];
 c1agf14Topology_t topology;
 const c1anm14Metadata_t *metadata[N];
 float frequency[N];
} Fixture;

int ReferenceBegin(Fixture *a,float dt);
int ReferenceStep(Fixture *a,float dt,int owner,int notify,c1agc14Step_t *out);

#ifdef CLOCK_REFERENCE
int ReferenceBegin(Fixture *a,float dt){
 return C1AFW601_Private(a->d,a->n,N,dt);
}
int ReferenceStep(Fixture *a,float dt,int owner,int notify,c1agc14Step_t *out){
 return C1AGC14_AdvanceDisposable(a->d,a->n,a->f,&a->topology,a->metadata,a->frequency,dt,owner,notify,out);
}
#else
static c1anm14Metadata_t metadata;
static Fixture live,reference,before;
static c1agc14Step_t direct,projected;
static unsigned passes,events,partial,refusals,grown;
static void Init(unsigned scenario){
 unsigned order[N],i;
 memset(&live,0,sizeof(live));
 memset(&metadata,0,sizeof(metadata));
 metadata.magic=C1ANM14_MAGIC;metadata.count=3;metadata.authoredCount=2;
 metadata.loop=(scenario>>1)&1;metadata.frequency=1;
 metadata.notes[0].phase=.14f;metadata.notes[1].phase=.145f;metadata.notes[2].phase=1;
 for(i=0;i<3;i++)metadata.notes[i].token=(uint16_t)(i+1);
 strcpy(metadata.payload[0],"left");strcpy(metadata.payload[1],"right");strcpy(metadata.payload[2],"end");
 for(i=0;i<N;i++){
  unsigned branch=scenario&1?N-1:1;
  unsigned p=!i||i==branch?0:branch;
  live.d[i].parent=p;
  if(i)live.d[p].children++;
  order[i]=N-1-i;
  live.n[i].rate=1;
  if(!i||i==branch||i%3){live.n[i].currentWeight=live.n[i].goalWeight=1;}
  live.n[i].phase=(scenario&4)?.97f:.125f;
  live.n[i].oldPhase=.09f;live.n[i].cycle=live.n[i].oldCycle=(scenario&4)?65535u:0u;
  if(i!=branch&&i){
   live.frequency[i]=1;
   live.metadata[i]=&metadata;
   if(i%5==0){live.f[i].token=(uint16_t)(i+1);live.f[i].cursor=(int16_t)(scenario&4?2:0);}
   if(i%7==0){live.n[i].goalWeight=.2f;live.n[i].remaining=.4f;}
  }
 }
 if(scenario&8){
  unsigned branch=scenario&1?N-1:1;
  live.d[branch].flags=metadata.loop?1:2;
  live.f[branch].descendant=2;live.f[branch].token=107;live.f[branch].cursor=(int16_t)(scenario&4?2:0);
 }
 if(scenario&16)live.n[0].goalWeight=live.n[0].currentWeight=0;
 assert(C1AGF14_Build(live.d,N,order,&live.topology));
 reference=live;
}
static void CompareExchange(c1ClockChanges_t *c){
 assert(!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
 if(c->count>16)grown++;
 C1ClockExchange(c,live.n,live.f);
 assert(!memcmp(reference.n,live.n,sizeof(live.n))&&!memcmp(reference.f,live.f,sizeof(live.f)));
 C1ClockExchange(c,live.n,live.f);
 assert(!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
 C1ClockExchange(c,live.n,live.f);
 C1ClockDispose(c);passes++;
}
static void Run(unsigned scenario){
 unsigned repeat;
 int a,b,send=!(scenario&32),owner=!(scenario&64);
 float dt=.05f;
 c1ClockChanges_t weights={0};
 Init(scenario);
 before=live;
 a=ReferenceBegin(&reference,dt);
 b=C1AFW601_Project(live.d,live.n,N,dt,&weights);
 assert(a&&b);CompareExchange(&weights);
 for(repeat=0;repeat<8;repeat++){
  c1ClockChanges_t clock={0};before=live;
  memset(&direct,0xa5,sizeof(direct));memset(&projected,0xa5,sizeof(projected));
  a=ReferenceStep(&reference,dt,owner,send,&direct);
  b=C1AGC14_AdvanceStorageIndexed(live.d,live.n,live.f,&live.topology,live.metadata,live.frequency,dt,owner,send,&projected,1,NULL,&clock);
  assert(a==b);
  if(!a){
   assert(!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
   C1ClockDispose(&clock);refusals++;break;
  }
  assert(!memcmp(&direct,&projected,sizeof(direct)));
  events+=direct.count;partial+=direct.resume;CompareExchange(&clock);
  if(!direct.resume)break;
 }
 assert(repeat<8);
}
static void LateRefusal(void){
 c1ClockChanges_t clock={0};unsigned i;
 Init(0);
 /* First leaf in native order succeeds. A later named leaf with a missing
  * cursor aborts inside Notify, after that first phase has been proposed. */
 for(i=0;i<N;i++)live.f[i].token=0;
 live.f[65].token=66;live.f[65].cursor=-1;before=reference=live;
 assert(!ReferenceStep(&reference,.05f,1,1,&direct));
 assert(!C1AGC14_AdvanceStorageIndexed(live.d,live.n,live.f,&live.topology,live.metadata,live.frequency,.05f,1,1,&projected,1,NULL,&clock));
 assert(clock.count>0&&!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
 C1ClockDispose(&clock);refusals++;
}
/* Exercise the production commit seam. The callback observes the pre-step
 * owner, can revoke it, and may read or write only external buffers. */
typedef struct {unsigned actorIndex;} TestLease;
#include "cod1_xanim_instance.h"
typedef struct {TestLease lease;c1XAnimTxn_t *xanim;struct {uint64_t revision;} saved;} C1FaceFrameCall;
typedef struct {int frame,tick;} C1FaceFrame;
typedef struct {c1afl14State_t *flags;uint64_t pending[N],generation[N];int pendingTick[N];} TestNotify;
typedef struct {int tick;c1atl14Node_t *nodes;TestNotify *notify;} C1GARecord;
static C1GARecord cod1GenericActors[1];
static struct {void *stage,*notifyStage;size_t bytes,notifyBytes;} cod1GenericOperation;
static int mode,currentCalls,closureCalls,published;
static TestNotify testNotify;
static c1ClockChanges_t *testChanges;
static int ActorFaceFrameReadCurrent(C1FaceFrameCall *c){
 currentCalls++;
 if(!c->xanim){
 assert(cod1GenericOperation.stage==testChanges&&cod1GenericOperation.bytes==sizeof(*testChanges));
 assert(cod1GenericOperation.notifyStage==testChanges->entries&&cod1GenericOperation.notifyBytes==testChanges->capacity*sizeof(*testChanges->entries));
 }
 assert(cod1GenericActors[0].tick==50&&!memcmp(live.n,before.n,sizeof(live.n))&&!memcmp(live.f,before.f,sizeof(live.f)));
 if(c->xanim&&mode==3)C1XAnimDestroy(c->xanim->tree);
 if(mode==1){cod1GenericActors[0].nodes=NULL;cod1GenericActors[0].notify=NULL;return 0;}
 return 1;
}
static int ActorFaceFrameClosureInner(const C1GARecord *r){
 unsigned i;closureCalls++;
 assert(r->tick==100);
 for(i=0;i<32;i++)assert(r->nodes[i].phase==.5f&&r->notify->flags[i].cursor==10);
 return mode!=2;
}
static void ActorFaceFramePublish(C1FaceFrameCall *c,const C1FaceFrame *next){
 assert(c->lease.actorIndex==0&&next->frame==538);published++;
}
static int removedName;
static int ActorGenericNameSet(C1GARecord *r,unsigned n,const char *s,size_t len){
 assert(r==cod1GenericActors&&n==40&&!s&&!len);removedName=1;return 1;
}
static int ActorFaceFrameClosureNative(const C1GARecord *r,const c1XAnimTxn_t *tx){
 assert(tx && tx->tree);return ActorFaceFrameClosureInner(r);
}
static void ActorXAnimAcceptMetadata(C1GARecord *r,uint64_t previous){
 assert(r==cod1GenericActors && !previous);
}
#include <clock_commit.inc>
static void TestCommit(void){
 for(mode=0;mode<3;mode++){
  unsigned i;C1FaceFrameCall call={{0}};C1FaceFrame next={538};c1ClockChanges_t changes={0};
  Init(0);
  before=live;testNotify.flags=live.f;testChanges=&changes;published=closureCalls=currentCalls=0;
  cod1GenericActors[0].nodes=live.n;cod1GenericActors[0].notify=&testNotify;cod1GenericActors[0].tick=50;
  for(i=0;i<32;i++){
   c1atl14Node_t node=live.n[i];c1afl14State_t flag=live.f[i];
   node.phase=.5f;flag.cursor=10;
   assert(C1ClockWriteNode(&changes,live.n,i,&node)&&C1ClockWriteFlag(&changes,live.f,i,&flag));
  }
  assert(ActorFaceClockCommit(&call,&next,&changes,100)==(mode==0));
  assert(currentCalls==1&&closureCalls==(mode!=1)&&published==(mode==0));
  assert(!cod1GenericOperation.stage&&!cod1GenericOperation.notifyStage&&!cod1GenericOperation.bytes&&!cod1GenericOperation.notifyBytes);
  if(mode!=0)assert(cod1GenericActors[0].tick==50&&!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
  C1ClockDispose(&changes);
 }
}
static void TestNativeCommit(void){
 unsigned i;
 for(mode=0;mode<7;mode++){
  c1XAnimTree_t tree={0};c1XAnimTxn_t tx={0};
  C1FaceFrameCall call={0};C1FaceFrame next={538,100};
  Init(0);before=live;
  assert(C1XAnimInit(&tree,live.d,&live.topology)&&C1XAnimStart(&tx,&tree));
  for(i=0;i<N;i++)assert(C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
  for(i=0;i<N;i++){
   c1XAnimRow_t *row=C1XAnimEdit(&tx,i);
   row->server=live.n[i];row->flag=live.f[i];
  }
  assert(C1XAnimCommit(&tx)&&C1XAnimStart(&tx,&tree));
  for(i=0;i<32;i++){
   c1XAnimRow_t *row=C1XAnimEdit(&tx,i);
   row->server.phase=.5f;row->flag.cursor=10;
  }
  if(mode==4)C1XAnimEdit(&tx,32)->server.rate=-1;
  removedName=0;memset(&testNotify,0,sizeof(testNotify));
  if(mode>=5){
   assert(C1XAnimRemoveLeaf(&tx,40));
   testNotify.generation[40]=13;testNotify.pendingTick[40]=50;
   if(mode==6)testNotify.pending[40]=13;
  }
  call.xanim=&tx;testNotify.flags=live.f;
  cod1GenericActors[0].nodes=live.n;cod1GenericActors[0].notify=&testNotify;cod1GenericActors[0].tick=50;
  published=closureCalls=currentCalls=0;
  assert(ActorXAnimFrameCommit(&call,&next,&tx)==(mode==0||mode==5));
  assert(currentCalls==1&&published==(mode==0||mode==5)&&closureCalls==(mode!=1&&mode!=3&&mode!=6));
  assert(removedName==(mode==5));
  if(mode==5)assert(!testNotify.generation[40]&&!testNotify.pendingTick[40]&&!testNotify.pending[40]);
  if(mode==6)assert(testNotify.generation[40]==13&&testNotify.pendingTick[40]==50&&testNotify.pending[40]==13);
  if(mode&&mode!=5){
   assert(cod1GenericActors[0].tick==50&&!memcmp(before.n,live.n,sizeof(live.n))&&!memcmp(before.f,live.f,sizeof(live.f)));
  }else for(i=0;i<N;i++){
   const c1XAnimRow_t *row=C1XAnimGet(&tree,i);
   if(mode==5&&i==40){assert(!row&&live.n[i].rate==1&&live.f[i].cursor==-1);continue;}
   assert(!memcmp(&row->server,live.n+i,sizeof(row->server))&&!memcmp(&row->flag,live.f+i,sizeof(row->flag)));
  }
  C1XAnimDiscard(&tx);C1XAnimDestroy(&tree);
 }
}
static void DenseEdits(void){
 static c1atl14Node_t nodes[C1_CLOCK_MAX_NODES];
 static c1afl14State_t flags[C1_CLOCK_MAX_NODES];
 c1ClockChanges_t changes={0};unsigned i;
 for(i=0;i<C1_CLOCK_MAX_NODES;i++){
  c1atl14Node_t node=nodes[i];node.cycle=1;
  assert(C1ClockWriteNode(&changes,nodes,i,&node));
 }
 for(i=C1_CLOCK_MAX_NODES;i-- >0;){
  c1atl14Node_t node=*C1ClockNode(&changes,nodes,i);
  c1afl14State_t flag=flags[i];
  node.oldCycle=2;flag.cursor=3;
  assert(C1ClockWriteFlag(&changes,flags,i,&flag)&&C1ClockWriteNode(&changes,nodes,i,&node));
 }
 assert(changes.count==C1_CLOCK_MAX_NODES&&changes.capacity==C1_CLOCK_MAX_NODES);
 C1ClockExchange(&changes,nodes,flags);
 for(i=0;i<C1_CLOCK_MAX_NODES;i++)assert(nodes[i].cycle==1&&nodes[i].oldCycle==2&&flags[i].cursor==3);
 C1ClockExchange(&changes,nodes,flags);
 for(i=0;i<C1_CLOCK_MAX_NODES;i++)assert(!nodes[i].cycle&&!nodes[i].oldCycle&&!flags[i].cursor);
 C1ClockDispose(&changes);
}
typedef struct {
 unsigned source;
 c1atl14Node_t alternate;
} MountedCell;
static const c1atl14Node_t *MountedClock(const void *context,unsigned i){
 const MountedCell *cell=context;return i==cell->source?&cell->alternate:live.n+i;
}
static void TestMountedValidation(void){
 MountedCell cell;Init(0);
 cell.source=2;cell.alternate=live.n[cell.source];
 live.n[cell.source].rate=-1;
 assert(!C1AGT14_Valid(live.d,live.n,N));
 assert(C1AGT14_ValidView(live.d,live.n,N,MountedClock,&cell));
 cell.alternate.phase=2;
 assert(!C1AGT14_ValidView(live.d,live.n,N,MountedClock,&cell));
 cell.alternate.phase=0;live.n[3].rate=-1;
 assert(!C1AGT14_ValidView(live.d,live.n,N,MountedClock,&cell));
}
int main(void){
 unsigned s;for(s=0;s<128;s++)Run(s);LateRefusal();TestCommit();TestNativeCommit();DenseEdits();TestMountedValidation();
 assert(events&&partial&&grown&&refusals);
 printf("Actor clock: %u matching transitions, %u notes, %u partial steps, %u refusals, %u spilled proposals, 10 callback/closure cases, 4096 dense edits\n",passes,events,partial,refusals,grown);
 return 0;
}
#endif

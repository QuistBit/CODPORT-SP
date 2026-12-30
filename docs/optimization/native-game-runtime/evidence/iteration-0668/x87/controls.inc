/* Providers model only an isolated, unpublishable frame. */
static C1GARecord cod1GenericActors[2];
static C1FaceFrame cod1FaceFrames[2];
static cod1ActorRecord_t cod1Actors[2];
static gentity_t observedEntities[2];
static level_locals_t observedLevel;
static C1FaceFrameCall *cod1FaceFrameOperation;
static struct {uint64_t revision;} cod1FaceResources;
static int cod1EntityReady=1,releaseMode,checks,queries,attempts;
static cod1ActorLease_t provider;
static int ActorFaceReady(uint64_t e){return e==cod1EntityEpoch;}
static int ActorGoalLease(const GscEntityRef *q,cod1ActorLease_t *l){
 ++queries;*l=provider;return !memcmp(q,&l->entity,sizeof(*q));
}
static int ActorFaceFrameClosure(const C1GARecord*r){
 CHECK(r==&cod1FaceFrameOperation->stage);++attempts;return 0;
}
static void ActorGenericFreeOwned(C1GARecord*r){(void)r;abort();}
#define g_entities observedEntities
#define level observedLevel
#include "fence.inc"
#undef level
#undef g_entities
static int current87(void *p){
 CHECK(p==cod1FaceFrameOperation);++checks;
 if(releaseMode==1)return 2;
 if(releaseMode==2)++provider.serial;
 if(releaseMode==3)cod1GenericOperation.cancelled=1;
 if(releaseMode==4)++observedLevel.time;
 if(releaseMode==5)++provider.entity.generation;
 return 1;
}
static int invoke87(unsigned k){
 return k?ActorNormalConstruct(ops+k):OldActorNormalConstruct(ops+k);
}
static void checkLive(unsigned k){
 static c1atl14Node_t savedNodes[C1GA_COUNT];
 static C1GANameEntry savedNames[C1GA_COUNT];
 static C1GANotifyState savedFlags;
 C1FaceFrameCall*c=frames+k;C1GARecord*r=cod1GenericActors+1;
 c->owner.epoch=cod1EntityEpoch;c->owner.slot=1;c->owner.generation=3;
 c->lease.entity=c->owner;c->stage.lease=c->lease;c->borrowed=&c->owner;
 c->now=c->frame.tick;c->epoch=cod1EntityEpoch;c->treeIdentity=7;
 c->faceRevision=cod1FaceResources.revision=1;
 c->scriptedRevision=cod1ScriptedResources.revision=1;
 c->ctx=c;c->current=current87;c->tree=r;cod1FaceFrameOperation=c;
 *r=c->stage;r->nodes=nodes[2];r->names=names[2];r->notify=flags+2;r->revision=17;
 r->notify->ownerIdentity=c->treeIdentity;c->saved=*r;
 memcpy(savedNodes,r->nodes,sizeof savedNodes);memcpy(savedNames,r->names,sizeof savedNames);
 memcpy(&savedFlags,r->notify,sizeof savedFlags);
 memcpy(cod1Actors+1,c->actor,sizeof(*c->actor));
 memcpy(observedEntities+1,c->entity,sizeof(*c->entity));
 memcpy(cod1FaceFrames+1,&c->frame,sizeof c->frame);
 for(releaseMode=0;releaseMode<=5;releaseMode++){
  provider=c->lease;observedLevel.time=c->now;
  checks=attempts=queries=cod1GenericOperation.cancelled=0;
  CHECK(!ActorFaceFrameCommit(c,&c->frame));
  CHECK(checks==1&&attempts==(releaseMode==0));
  CHECK(queries==(releaseMode==0||releaseMode==2||releaseMode==5));
  CHECK(!memcmp(r,&c->saved,sizeof(*r))&&!memcmp(cod1FaceFrames+1,&c->frame,sizeof c->frame));
  CHECK(!memcmp(savedNodes,r->nodes,sizeof savedNodes)&&!memcmp(savedNames,r->names,sizeof savedNames));
  CHECK(!memcmp(&savedFlags,r->notify,sizeof savedFlags));
  CHECK(c->stage.nodes==nodes[k]&&c->stage.names==names[k]&&c->stage.notify==flags+k);
 }
 cod1GenericOperation.cancelled=0;cod1FaceFrameOperation=NULL;
}
static void additional(void){
 unsigned k,i;
 /* The jump target can be cleared with a paused clock, real root and pending
    notification. Its unavailable playback provider must still refuse SET. */
 seed(2,0);
 CHECK(cod1GenericDefinitions[892].parent==879);
 nodes[2][892].rate=0;nodes[2][892].phase=.375f;nodes[2][892].cycle=7;
 flags[2].flags[892].token=893;flags[2].flags[892].cursor=1;
 flags[2].generation[892]=++flags[2].serial;flags[2].pending[892]=13;flags[2].pendingTick[892]=17050;
 {C1GARecord t=frames[0].stage;t.names=names[2];t.notify=flags+2;
  CHECK(ActorGenericNameSet(&t,892,"pending",7));}
 reset(0);reset(1);
 for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==879){
  CHECK(C1AGT14_Clear(cod1GenericDefinitions,nodes[0],C1GA_COUNT,i,.2f));
  OldActorGenericNamedCancelSubtree(&frames[0].stage,i);
 }
 CHECK(ActorNormalClearChildren(&frames[1].stage,879));equal();
 CHECK(nodes[1][892].rate==0&&nodes[1][892].phase==.375f&&nodes[1][892].cycle==7);
 CHECK(flags[1].flags[892].cursor==-1&&!flags[1].flags[892].token&&!flags[1].generation[892]);
 CHECK(!flags[1].pending[892]&&!flags[1].pendingTick[892]&&!*ActorGenericName(&frames[1].stage,892));
 CHECK(flags[1].pending[0]==flags[2].pending[0]&&flags[1].pending[0]);
 CHECK(ActorNormalClearChildren(&frames[1].stage,879));equal();
 CHECK(!ActorNormalClearChildren(&frames[1].stage,0)&&!ActorNormalClearChildren(&frames[1].stage,892));
 CHECK(!ActorNormalClearChildren(&frames[1].stage,C1GA_COUNT));equal();
 for(i=0;i<2;i++){
  c1al14State_t look={0};
  look.ready=look.active=1;look.yaw=i?10.f:-10.f;
  look.nodes[0]=4;look.nodes[1]=2040;look.nodes[2]=2059;
  prepare(899,1);
  nodes[2][4].currentWeight=.75f;nodes[2][i?2040:2059].currentWeight=.25f;
  for(k=0;k<2;k++){
   memcpy(frames[k].stage.lookCells,&look,sizeof look);construct(k);
   memset(frames[k].stage.lookCells,0,sizeof look);
  }
  equal();CHECK(!memcmp(records,records+1,sizeof records[0]));
 }
 /* Both sides start with identical private clones. Stop before publishing. */
 for(i=0;i<6;i++){
  prepare(i==0?892:899,1);
  if(i==1)flags[2].serial=UINT64_MAX;
  if(i==2)nodes[2][777].currentWeight=1.1f;
  for(k=0;k<2;k++){
   reset(k);allocs=bytes=frees=treeAttempts=failTree=0;
   if(i==3)records[k].lease.serial++;
   if(i==4)failTree=k?1:cod1GenericDefinitions[body].children+1;
   if(i==5){++cod1TurretAnimationReceipt;failTree=2;}
   CHECK(!invoke87(k)&&!records[k].present&&allocs==frees);
   if(failTree)CHECK(treeAttempts==failTree);
   if(i==5)--cod1TurretAnimationReceipt;
   failTree=0;
   CHECK(!cod1NormalRecords[1]);
  }
  equal();CHECK(!memcmp(records,records+1,sizeof records[0]));
 }
 prepare(899,1);construct(0);construct(1);equal();
 for(k=0;k<2;k++)checkLive(k);
 puts("X87 paused+repeat=1 pending=1 root_reject=3 look=2 negative_pairs=6 precommit=12 publication=0");
}

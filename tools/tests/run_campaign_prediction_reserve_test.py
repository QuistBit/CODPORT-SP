"""Check map and course prediction rollback against the live Actor sources.

Use the small tree and note marker from E0392. The allocation, face frame,
clip lookup and physical phase are test inputs. Snapshot, sparse clocks,
map row review, journal application and restoration use campaign code.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

GAME = Path("src/game")
HISTORY = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0390"

LINK = r"""
static int published,refused;
static vec3_t linkedOrigin,linkedAngles;
static float expectedYaw=90;
static int probe_actor_link(const cod1SpatialActorLink_t *q){
 gentity_t*e=g_entities+46;
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->key.slot==46&&q->key.epoch==77&&q->key.lease==19&&q->key.generation==3);
 assert(q->hasDObj&&q->nativeContents==COD1_SPATIAL_ACTOR_CONTENTS&&q->nativeServerFlags==COD1_SPATIAL_NATIVE_DOBJ_FLAG);
 assert(!memcmp(e->r.currentOrigin,(float[]){1.5f,.5f,8},12));
 assert(!memcmp(e->r.currentAngles,(float[]){-10,expectedYaw,17},12));
 if(refused==1)return COD1_SPATIAL_STALE;
 memcpy(linkedOrigin,e->r.currentOrigin,12);memcpy(linkedAngles,e->r.currentAngles,12);
 ++published;
 ++e->r.linkcount;
 for(int k=0;k<3;++k){
  e->r.absmin[k]=e->r.currentOrigin[k]+e->r.mins[k]-1;
  e->r.absmax[k]=e->r.currentOrigin[k]+e->r.maxs[k]+1;
 }
 return COD1_SPATIAL_OK;
}
#define trap_Cod1SpatialActorLink probe_actor_link
#define trap_LinkEntity(x) assert(0)
"""

PHASE = r"""
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
static uint64_t cod1EntityEpoch=77;
static int cod1EntityReady=1,stale;
static cod1ActorReadPhase_t supplied;
/* The clock fixture has no mounted gun. Manual playback supplies its own link. */
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){return 0;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->serial==19&&!stale;}
static int ActorOverlap(const void*p,size_t n,const void*q,size_t m){
 return p&&q&&n&&m&&(uintptr_t)p<(uintptr_t)q+m&&(uintptr_t)q<(uintptr_t)p+n;
}
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t*out){
 if(runtime!=18||generation!=supplied.generation)return 0;
 *out=supplied;
 return 1;
}
"""
BANK = r"""
static struct {
 struct {uint64_t tree,record;} projection[COD1_ACTOR_CAPACITY];
 struct {int used;} deferred[COD1_ACTOR_CAPACITY];
 int closing,poseBusy,moving;
}cod1MapTrees;
typedef struct {
 int selected,scripted,poisoned,tick,gameFrame,done,open,count,nextNote,suppressed;
 uint64_t identity,runtime,catalog,frame;cod1ActorLease_t lease;
 unsigned char notes[2];
} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];
/* This test has no mounted allocation. The state-3 lifetime has a
 * separate fixture in turret_visit and death_entry. */
static int ActorMapGunnerDeath(const cod1ActorRecord_t*a){return 0;}
static int ActorMapBaseDeath(const cod1ActorRecord_t*a){return 0;}
static int interrupted;
int G_Cod1GamePredictionCurrent(const GscActorMethodRequest*q,uint64_t frame,void*context){
 if(interrupted)supplied.selectedFrame++;
 return context==&supplied&&frame==supplied.generation;
}
static const c1XAnimTree_t*ActorMapTreeForLease(const cod1ActorLease_t*l){
 C1ActorXAnim*x=&cod1ActorXAnim[l->actorIndex];
 return memcmp(&x->lease,l,sizeof(*l))?NULL:&x->tree;
}
typedef unsigned C1MapClipRead;
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){
 *out=n;return n>0&&n<C1GA_COUNT&&epoch==77;
}
static struct {const c1anm14Metadata_t*metadata[C1GA_COUNT];}cod1LocoResources;
"""
EDIT = r"""
#include "gsc_map_ordinary_source.h"
#include "../../qcommon/cod1_xanim_commands.h"
typedef struct {
 const GscActorAnimationRequest*q;void*lookNodes,*triggerPose;int(*current)(void*);void*ctx;
 cod1ActorBankOwner_t bank;cod1ActorLease_t lease;int now;
} C1ActorMapCommand;
static int denied,mutate,taken;
#include "bg_cod1_actor_immediate14.h"
static C1MapSetReview*cod1MapReview;
static struct {int busy;}cod1GenericOperation,cod1ActorImmediateOperation;
typedef struct {cod1ActorRecord_t actor;gentity_t entity;C1GARecord graph;} C1MapInitialSnapshot;
vmCvar_t g_debugMove;
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
static int ActorMapReviewOwner(C1ActorMapCommand*m,C1MapSetReview*a,int finish){return 0;}
static int ActorMapReviewCore(C1ActorMapCommand*m,C1MapSetReview*a,int finish){return 1;}
static int ActorMapPathCommandCurrent(C1ActorMapCommand*m,int take){taken+=take;return 1;}
static void ActorStoreAimNodes(cod1ActorRecord_t*a,const GscActorAnimationRequest*q){abort();}
static int ActorMapModeReady(unsigned i){return i==0;}
static int ActorGenericBinding(const GscAnimationLengthRequest*l,uint64_t runtime){abort();return 0;}
static int edit_current(void*context){
 assert(cod1MapReview&&cod1GenericOperation.busy);
 if(mutate==1)cod1ActorImmediate->tick++;
 if(mutate==2)denied=1;
 return mutate!=3;
}
static int G_Cod1GscMapPredictionEdit(const GscActorAnimationRequest*q,const cod1ActorReadPhase_t*p){
 return !denied&&q->now_ms==p->now&&p==&cod1ActorReserve.phase;
}
"""
CALENDAR = r"""
typedef struct {
 C1MCRequest frame;C1MCPrepared owner;void*address;uint64_t selection;int mapped;
} C1MapControllerStep;
typedef struct {
 C1MapControllerStep map;int busy,cancelled;
 GscActorControllerRequest q;cod1ActorLease_t lease;
} C1ControllerAnimationOperation;
static C1ControllerAnimationOperation cod1ControllerAnimation;
typedef struct {
 cod1ActorLease_t lease;
 C1GARecord*tree,saved;
 c1XAnimTxn_t*xanim;
} C1FaceFrameCall;
/* Reserved prediction owns no map clock callback. */
#define ActorMapClockInput(c) NULL
#define ActorMapClockCommitOwner(c,checked) NULL
#define ActorMapClockFrameAfter(c,checked) ActorMapClockFrame(c)
static int ActorFaceFrameReadCurrent(C1FaceFrameCall*c){
 return c->tree==cod1GenericActors&&!memcmp(c->tree,&c->saved,sizeof(c->saved));
}
static int ActorMapClockFrame(const C1FaceFrameCall*c){
 C1MapControllerStep*m=&cod1ControllerAnimation.map;
 C1MCOperation read={0};
 read.q=&m->frame;read.owner=m->owner;
 return ActorMapReservedClock(&read);
}
static int ActorControllerMapFrame(const C1FaceFrameCall*c){abort();return 0;}
static int ActorFaceFrameClosure(const C1GARecord*r){abort();return 0;}
static int ActorFaceFrameClosureNative(const C1GARecord*r,c1XAnimTxn_t*tx){abort();return 0;}
static void ActorXAnimAcceptMetadata(C1GARecord*r,uint64_t last){abort();}
"""
CASE = r"""
static void map_placement(void){
 c1XAnimTxn_t tx;
 o=cod1ActorXAnim;o->lease=r->lease;o->identity=notify.ownerIdentity;
 assert(C1XAnimInit(&o->tree,cod1GenericDefinitions,&cod1GenericTopology));
 assert(C1XAnimStart(&tx,&o->tree));
 assert(C1XAnimEnsure(&tx,1,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 for(unsigned i=0;i<tx.count;i++){
  c1XAnimRow_t*row=&tx.changes[i].row;
  unsigned n=tx.changes[i].ordinal;
  row->server=nodes[n];row->flag=notify.flags[n];row->registrationGeneration=notify.generation[n];
 }
 assert(C1XAnimCommit(&tx));
 assert(o->tree.live==2&&C1XAnimPublish(&o->tree));
 cod1LocoResources.metadata[1]=&metadata;
 cod1GenericEpoch=cod1GenericReceipt=0;
 cod1GenericMapOwner=(cod1ActorBankOwner_t){supplied.epoch,103,supplied.session,700};
 C1FaceFrame*f=cod1FaceFrames;
 f->selected=f->scripted=1;f->identity=o->identity;f->lease=o->lease;f->tick=r->tick;
 f->runtime=r->runtime;f->catalog=r->catalog;
 supplied.actorSerial=r->lease.serial;supplied.treeIdentity=o->identity;
 supplied.selection=5;supplied.selectedFrame=frame-1;
 ActorMapFaceProject(0);
 cod1ActorRecord_t*a=cod1Actors;a->owner=r->lease.entity;a->serial=r->lease.serial;
 a->damageWorldEpoch=a->owner.epoch;a->damageLocation230=1;a->damageTaken21c=2;
 a->critical.stack[0]=6;a->turretMount.currentStack[0]=6;
 assert(!ActorXAnimAcquire(r)&&ActorMapFaceBound(0));
 cod1Actors[0].turretMount.mounted=1;assert(!ActorMapFaceBound(0));
 cod1Actors[0].turretMount.mounted=0;assert(ActorMapFaceBound(0));
}
static void verify_owner(int map){
 assert(ActorPredictionTree(r)==o);
 if(map){
  assert(ActorMapFaceBound(0));
  assert(!o->importChecked&&!o->importedRevision&&!o->commandBaseValid&&!o->closureBaseValid);
  assert(cod1MapTrees.projection[0].tree==o->tree.revision);
  assert(cod1MapTrees.projection[0].record==r->revision);
 }else assert(o->importChecked&&o->importedRevision==r->revision);
}
static void calendar_relay(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1FaceFrame*f=cod1FaceFrames;
 C1ControllerAnimationOperation*c=&cod1ControllerAnimation;
 C1MapControllerStep*m=&c->map;
 GscActorControllerRequest*q=&c->q;
 C1MCOperation read={0};
 C1MCRequest input={0};
 C1FaceFrameCall call={0};
 C1FaceFrame next;
 cod1ActorReadPhase_t previous=supplied;
 c1XAnimTxn_t tx;
 supplied.instance=&supplied;supplied.selectedFrame=frame;
 supplied.gameFrame=level.framenum=7;supplied.previousTime=level.previousTime=100;
 cod1GenericMapOwner.id=supplied.session;
 level.time=f->tick;f->gameFrame=level.framenum;f->frame=frame;f->done=1;
 a->mapPath.category=a->defaults.allocation.cell025c=4;
 a->mapPath.frame=a->scriptedController.lastSelectionFrame=frame;
 a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_DEATH;
 a->mapPath.goal=a->goal.assignment=a->defaults.allocation.cell0120=1;
 a->combat.active=1;a->combat.receipt=a->goalGraphReceipt=3;
 a->scriptedController.timer28=400;a->scriptedController.actorSerial=a->serial;
 a->scriptedController.selectionSerial=supplied.selection;
 q->entity=r->lease.entity;q->actor_serial=r->lease.serial;q->runtime_identity=r->runtime;
 q->catalog_identity=r->catalog;q->frame_generation=frame;q->now_ms=level.time;q->locomotion_source=GSC_MAP_DEATH;
 read.owner.lease=m->owner.lease=c->lease=call.lease=r->lease;
 read.owner.identity=m->owner.identity=o->identity;
 input.generation=frame;input.now=f->tick;input.gameFrame=level.framenum;input.previous=100;
 m->frame=input;read.q=&input;m->mapped=c->busy=1;m->selection=supplied.selection;
 call.tree=r;
 assert(ActorReserveBegin(r,o,&supplied,321));
 a->scriptedController.nativeClass268=1;
 assert(ActorMapReservedMain(a,q)&&ActorMapReservedClock(&read));
#define LOST(x) do{(x)++;assert(!ActorMapReservedClock(&read));(x)--;}while(0)
 LOST(c->cancelled);LOST(c->lease.serial);LOST(m->selection);LOST(input.generation);
 LOST(read.owner.body);LOST(read.owner.model);LOST(read.operation);LOST(read.owner.identity);LOST(q->entity.generation);LOST(q->catalog_identity);
 LOST(q->actor_serial);LOST(q->runtime_identity);LOST(q->frame_generation);LOST(q->locomotion_source);
 LOST(cod1ActorReserve.phase.gameFrame);LOST(cod1ActorReserve.phase.previousTime);
 LOST(cod1ActorReserve.phase.session);LOST(cod1ActorReserve.phase.selectedFrame);
 LOST(cod1ActorReserve.phase.actorSerial);LOST(cod1ActorReserve.phase.treeIdentity);
 LOST(a->scriptedController.nativeClass268);LOST(a->dobj.summary.topologySerial);LOST(r->revision);
 LOST(cod1ActorReserve.fields.image[12]);LOST(a->mapPath.frame);LOST(cod1ActorReserve.revoked);
#undef LOST
 cod1MapActorCall=&read;assert(!ActorMapReservedClock(&read));cod1MapActorCall=NULL;
 call.saved=*r;next=*f;next.frame++;next.open=1;next.done=0;
 assert(!ActorFaceFrameCommitMetadata(&call,&next)&&!f->open&&f->done);
 --next.frame;
 assert(ActorFaceFrameCommitMetadata(&call,&next)&&ActorReserveCurrent(r,frame));
 for(int k=1;k>=0;k--){
  call.saved=*r;call.xanim=&tx;
  assert(C1XAnimStart(&tx,&o->tree));
  assert(C1XAnimStep(&tx,catalog,frequency,.05f,1,1,&packet));
  assert(packet.resume==k&&packet.count==k);
  next=*f;next.open=next.count=k;next.done=!k;
  ++next.tick;
  assert(!ActorXAnimFrameCommit(&call,&next,&tx,0)&&ActorReserveCurrent(r,frame));
  --next.tick;
  assert(ActorXAnimFrameCommit(&call,&next,&tx,0));
  C1XAnimDiscard(&tx);
  assert(ActorReserveCurrent(r,frame)&&nodes[1].phase==(k?.1925f:.375f)&&notify.flags[1].cursor==1);
  if(k){
   call.saved=*r;next.count=0;
   assert(ActorFaceFrameCommitMetadata(&call,&next)&&ActorReserveCurrent(r,frame));
  }
 }
 assert(!f->open&&f->done&&!f->count);
 memset(c,0,sizeof(*c));
 assert(ActorReserveEnd(r,frame)&&!a->scriptedController.nativeClass268);
 assert(f->done&&!f->open&&f->frame==frame&&!memcmp(original,nodes,sizeof(nodes)));
 assert(notify.generation[1]==42&&!notify.flags[1].cursor&&notify.flags[1].token==2);
 verify_owner(1);supplied=previous;
 f->done=0;
}
static void register_event(void){
 C1ActorXAnimCommand edit={0};
 C1ActorMapCommand m={0};
 GscActorAnimationRequest q={0};
 c1XAnimCommand_t cmd={0};
 cod1ActorRecord_t*a=cod1Actors;
 a->mapPath.frame=supplied.selectedFrame;
 a->scriptedController.currentSource=GSC_MAP_DEATH;
 a->scriptedController.selectionSerial=supplied.selection;
 m.lease=r->lease;m.q=&q;m.bank.epoch=supplied.epoch;m.bank.id=supplied.session;m.now=supplied.now;
 q.entity=r->lease.entity;q.now_ms=supplied.now;q.runtime_identity=r->runtime;q.catalog_identity=r->catalog;
 q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
 edit.owner=o;edit.stage=r;edit.source=r;edit.direct=1;edit.target=32;
 strcpy(edit.name,"probe");
 cmd.kind=C1XANIM_KNOB_ALL;cmd.target=32;cmd.weight=1;cmd.rate=1;cmd.token=33;
 catalog[32]=&metadata;
 assert(ActorXAnimStageJournal(&edit.tx,&o->tree,&cmd,catalog));
 assert(ActorXAnimCommandGenerations(&edit,32,1));
 uint64_t revision=o->tree.revision;
 unsigned count=cod1ActorReserve.count;
 assert(!ActorMapPathApply(&m,&edit,0));
#define DENY(x) do{(x)++;assert(!ActorMapPathApply(&m,&edit,1));(x)--;}while(0)
 DENY(denied);DENY(m.lease.serial);DENY(a->mapPath.frame);DENY(a->scriptedController.selectionSerial);
 DENY(q.catalog_identity);DENY(m.bank.id);DENY(m.now);DENY(a->dobj.summary.topologySerial);
#undef DENY
 q.method=GSC_ACTOR_ANIMATION_AIM_NODES;assert(!ActorMapPathApply(&m,&edit,1));
 q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
 assert(revision==o->tree.revision&&!C1XAnimGet(&o->tree,32)&&count==cod1ActorReserve.count);
 assert(ActorMapPathApply(&m,&edit,1));
 assert(ActorXAnimPublishRows(&edit));ActorMapFaceProject(0);
 assert(cod1ActorReserve.count==count+1&&notify.serial==43&&notify.generation[32]==43);
 assert(!strcmp(ActorGenericName(r,32),"probe")&&C1XAnimGet(&o->tree,32)->flag.token==33);
 assert(!ActorMapPathApply(&m,&edit,1));
 C1XAnimDiscard(&edit.tx);verify_owner(1);
 m.current=edit_current;q.precision_bits=53;
 q.method=GSC_ACTOR_ANIMATION_ORIENT_MODE;strcpy(q.notify,"face angle");
 q.scalar_bits[0]=0x7fc00000;assert(!ActorMapPathFields(&m));
 q.scalar_bits[0]=0x42b40000;q.scalar_bits[1]=7;assert(!ActorMapPathFields(&m));q.scalar_bits[1]=0;
 for(mutate=1;mutate<=3;mutate++){
  assert(!ActorMapPathFields(&m)&&!a->defaults.allocation.cell0134&&!cod1ActorImmediate->knownAngle&&!taken);
  denied=0;cod1ActorImmediate->tick=0;
 }
 mutate=0;assert(ActorMapPathFields(&m)&&taken==1);
 assert(a->defaults.allocation.cell0134==1&&cod1ActorImmediate->knownAngle&&cod1ActorImmediate->known144);
 assert(a->orientAngles138[1]==0x42b40000&&a->orientAngles138[2]==0x42b40000);
 assert(cod1ActorImmediate->cell013c==a->orientAngles138[1]);
 q.method=GSC_ACTOR_ANIMATION_ANIM_MODE;q.scalar_bits[0]=0;strcpy(q.notify,"nogravity");
 assert(ActorMapPathFields(&m)&&taken==2&&a->nativeMode264==6);
}
static void playback(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1FaceFrame*f=cod1FaceFrames;
 GscActorMethodRequest q={0};
 gentity_t*e=g_entities+r->lease.entity.slot;
 uint64_t topo;
 cod1ActorReadPhase_t first;
 uint32_t physics[66];
 float velocity[3],pos[]={1.5f,.5f,8},rot[]={-10,90,17};
 a->mapPath.category=a->defaults.allocation.cell025c=4;
 a->mapPath.source=GSC_MAP_DEATH;a->mapPath.goal=a->goal.assignment=1;
 a->defaults.allocation.cell0120=1;a->combat.active=1;a->combat.receipt=a->goalGraphReceipt=3;
 a->scriptedController.timer28=400;a->scriptedController.actorSerial=a->serial;
 a->scriptedController.entered=1;a->scriptedController.runtime=f->runtime;a->scriptedController.catalog=f->catalog;
 a->scriptedController.lastSelectionFrame=a->mapPath.frame;
 f->frame=frame;f->gameFrame=level.framenum=7;level.time=f->tick;
 assert(ActorMapDeathSource(a)&&!ActorMapDeathPlayback(a)&&!ActorMapSuppressedDeath(a,f));
 assert(ActorModeStore(a,ActorModeNumber("nophysics")));
 assert(ActorMapDeathPlayback(a)&&ActorMapDeathSource(a)&&!ActorMapSuppressedDeath(a,f));
 f->suppressed=1;assert(ActorMapSuppressedDeath(a,f));
#define REJECT(x) do{(x)++;assert(!ActorMapSuppressedDeath(a,f));(x)--;}while(0)
 REJECT(f->frame);REJECT(f->open);REJECT(f->done);REJECT(f->poisoned);REJECT(f->count);REJECT(f->runtime);
 REJECT(f->lease.entity.generation);REJECT(a->alive);REJECT(a->scriptedController.currentSource);
 REJECT(a->scriptedController.force250);REJECT(a->damageStateUnavailable);REJECT(a->mapPath.kind);
#undef REJECT
 q.method=GSC_ACTOR_LERP_POSITION;q.entity=r->lease.entity;q.now_ms=level.time;q.runtime_identity=r->runtime;
 memcpy(q.operand.lerp.origin,pos,12);memcpy(q.operand.lerp.angles,rot,12);
 a->defaults.lifeWords[0]=0x425c0000;
 assert(ActorReservePhysical(r,frame,&first,&topo));
 interrupted=1;assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo));
 assert(e->r.currentOrigin[1]==.25f);interrupted=0;supplied=first;
 a->spatial.linked=1;
 a->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
 a->nativeData.entity.nativeServerFlags=COD1_SPATIAL_NATIVE_DOBJ_FLAG;
 e->r.mins[0]=e->r.mins[1]=-15;e->r.maxs[0]=e->r.maxs[1]=15;e->r.maxs[2]=72;
 e->r.linked=1;e->r.linkcount=7;e->r.svFlags=SVF_NOCLIENT;
 memcpy(a->nativeData.entity.origin,e->r.currentOrigin,12);
 memcpy(a->nativeData.entity.angles,e->r.currentAngles,12);
 memcpy(a->nativeData.entity.mins,e->r.mins,12);
 memcpy(a->nativeData.entity.maxs,e->r.maxs,12);
 /* Playback inside the undo journal must restore the pose without a link. */
 assert(ActorReserveBegin(r,o,&first,topo));
 assert(!ActorLerpPosition(r,&q,frame,&supplied,&first,topo));
 assert(!published&&e->r.linkcount==7&&!memcmp(pos,e->r.currentOrigin,12));
 assert(ActorReserveEnd(r,frame));
 assert(!published&&e->r.currentOrigin[1]==.25f&&e->r.linkcount==7);
 /* A failed link leaves the old transform and velocity intact. */
 {
  C1ActorLerpFields old={0},check={0};
  gentity_t prior=*e;
  ActorLerpRead(a,e,&old);
  refused=1;assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo));refused=0;
  ActorLerpRead(a,e,&check);
  assert(!memcmp(&old,&check,sizeof(old))&&!memcmp(e,&prior,sizeof(prior))&&!published);
  e->r.linkcount=INT_MAX;
  assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo)&&!published);
  e->r.linkcount=7;
  e->r.bmodel=1;
  assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo)&&!published);
  e->r.bmodel=0;
  ++a->nativeData.entity.origin[0];
  assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo)&&!published);
  --a->nativeData.entity.origin[0];
 }
 assert(!ActorLerpPosition(r,&q,frame,&supplied,&first,topo));
 assert(published==1&&e->r.linkcount==8&&e->r.absmin[0]==-14.5f&&e->r.absmax[2]==81);
 assert(!memcmp(e->r.currentOrigin,linkedOrigin,12)&&!memcmp(e->r.currentAngles,linkedAngles,12));
 memcpy(velocity,a->defaults.lifeWords+3,12);
 assert(velocity[0]==30&&velocity[1]==5&&velocity[2]==160);
 assert(!memcmp(pos,e->r.currentOrigin,12)&&!memcmp(rot,e->r.currentAngles,12));
 assert(a->defaults.lifeWords[0]==0x425c0000&&a->defaults.lifeWords[6]==2047);
 memcpy(physics,a->defaults.lifeWords,sizeof(physics));
 assert(!ActorMapManualPosition(a,e)); /* category 4 still belongs to the previous selection */
 a->mapPath.category=a->defaults.allocation.cell025c=8;
 a->defaults.pathWords[245]=789;
 assert(ActorMapManualPosition(a,e)&&!a->defaults.pathWords[245]);
 assert(!memcmp(physics,a->defaults.lifeWords,sizeof(physics)));
 assert(!memcmp(pos,e->s.pos.trBase,12)&&!memcmp(rot,e->s.apos.trBase,12));
 assert(e->s.pos.trType==TR_INTERPOLATE&&e->s.apos.trType==TR_INTERPOLATE);
 /* An unchanged step needs no publication. A rotated DObj does. */
 assert(!ActorLerpPosition(r,&q,frame,&supplied,&first,topo)&&published==1);
 q.operand.lerp.angles[1]=expectedYaw=110;
 assert(!ActorLerpPosition(r,&q,frame,&supplied,&first,topo));
 assert(published==2&&e->r.linkcount==9&&e->r.currentAngles[1]==110&&a->nativeData.entity.angles[1]==110);
 q.operand.lerp.angles[1]=expectedYaw=90;
 assert(!ActorLerpPosition(r,&q,frame,&supplied,&first,topo)&&published==3);
 /* A step entered inside this actor's visit has its normal contact pass. */
 {
  cod1ActorReadPhase_t selected;
  supplied.selectedFrame=frame;
  assert(ActorReservePhysical(r,frame,&selected,&topo));
  q.operand.lerp.angles[1]=100;
  assert(!ActorLerpPosition(r,&q,frame,&supplied,&selected,topo)&&published==3);
  assert(e->r.currentAngles[1]==100&&e->r.linkcount==10);
  supplied=first;
 }
 assert(ActorModeStore(a,ActorModeNumber("none"))&&!ActorMapDeathPlayback(a));
 assert(!ActorMapManualPosition(a,e)&&ActorMapSuppressedDeath(a,f));
 assert(ActorLerpPosition(r,&q,frame,&supplied,&first,topo));
 f->suppressed=0;assert(!ActorMapSuppressedDeath(a,f));
}
static void rollback(int map){
 c1XAnimTxn_t tx;
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorReadPhase_t phase;
 uint64_t topology;
 c1XAnimHandle_t old,temp;
 memset(&supplied,0,sizeof(supplied));supplied.epoch=77;supplied.generation=frame;supplied.session=9;supplied.now=150;
 memset(nodes,0,sizeof(nodes));memset(&notify,0,sizeof(notify));memset(names,0,sizeof(names));
 memset(r,0,sizeof(*r));memset(a,0,sizeof(*a));
 a->nativeDataInitialized=a->dataInitialized=1;a->dobj.present=1;a->dobj.summary.topologySerial=321;
 a->nativeMode264=4;a->defaults.lifeWords[9]=177;
 g_entities[46].r.currentOrigin[1]=.25f;
 SetUp(map);
 verify_owner(map);
 if(map)calendar_relay();
 assert(ActorReservePhysical(r,frame,&phase,&topology)&&topology==321);
 if(map){
  nodes[1].phase=.5f;assert(!ActorReserveBegin(r,o,&phase,topology));nodes[1].phase=.125f;
  notify.pendingTick[1]=2;assert(!ActorReserveBegin(r,o,&phase,topology));notify.pendingTick[1]=0;
 }
 assert(ActorReserveBegin(r,o,&phase,topology));
 assert(!ActorReserveBegin(r,o,&phase,topology)&&!ActorReserveEnd(r,frame+1));
 old=C1XAnimHandle(&o->tree,1);
 Step(1,.1925f);Step(0,.375f);verify_owner(map);
 assert(C1XAnimStart(&tx,&o->tree));
 assert(C1XAnimRemoveLeaf(&tx,1));
 for(unsigned i=2;i<26;i++){
  c1XAnimRow_t*row=C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
  assert(row);row->server.rate=1;row->server.currentWeight=1;row->server.phase=.5f;
 }
 assert(ActorReserveClock(r,frame,&tx));C1XAnimDiscard(&tx);
 assert(o->tree.live==25&&cod1ActorReserve.count==26&&!notify.nameCount);
 temp=C1XAnimHandle(&o->tree,2);verify_owner(map);
 if(map)register_event();
 a->nativeMode264=6;a->defaults.lifeWords[9]=999;g_entities[46].r.currentOrigin[1]=91;
#define STALE(x) do{(x)++;assert(!ActorReserveEnd(r,frame));(x)--;assert(C1XAnimResolve(&o->tree,temp));}while(0)
 STALE(stale);STALE(a->dobj.summary.topologySerial);STALE(r->lease.serial);STALE(r->tick);
 STALE(notify.ownerIdentity);STALE(notify.pending[2]);STALE(cod1GenericReceipt);
 if(map){
  STALE(cod1GenericEpoch);STALE(cod1GenericMapOwner.epoch);STALE(cod1GenericMapOwner.id);
  STALE(cod1GenericMapOwner.early);STALE(cod1GenericMapOwner.program);STALE(supplied.session);
  STALE(supplied.selection);STALE(supplied.selectedFrame);STALE(supplied.treeIdentity);
  STALE(cod1FaceFrames[0].poisoned);STALE(cod1MapTrees.projection[0].tree);
  STALE(cod1MapTrees.projection[0].record);STALE(o->importChecked);STALE(cod1MapTrees.moving);
 }
#undef STALE
 assert(ActorReserveEnd(r,frame));verify_owner(map);
 assert(!ActorReserveEnd(r,frame)&&G_Cod1ActorReserveSettled());
 assert(!C1XAnimResolve(&o->tree,old)&&!C1XAnimResolve(&o->tree,temp));
 assert(o->tree.live==2&&!memcmp(original,nodes,sizeof(nodes)));
 if(map)assert(!C1XAnimGet(&o->tree,32)&&!notify.generation[32]&&notify.serial==43&&
    !a->defaults.allocation.cell0134&&!a->orientAngles138[1]&&!a->orientAngles138[2]&&
    !cod1ActorImmediate->knownAngle&&!cod1ActorImmediate->runtime);
 assert(notify.nameCount==1&&!strcmp(ActorGenericName(r,1),"saved")&&notify.generation[1]==42);
 assert(a->nativeMode264==4&&a->defaults.lifeWords[9]==177&&g_entities[46].r.currentOrigin[1]==.25f);
 if(map)playback();
 assert(ActorReserveBegin(r,o,&phase,topology));
 ActorXAnimRetire(0);assert(!cod1ActorReserve.record&&cod1ActorReserve.revoked);
 ActorReserveClear();
}
int main(void){
 rollback(0);rollback(1);
 puts("PASS course and map tree rollback, controller relay and frame journal, partial and full clock, 26 clock ordinals, flagged command, orientation, LerpPosition, linked death playback, suppression, pose, notification, stale owners and retirement");
 return 0;
}
"""

def actor(name, first="", end=None):
    k = GAME / "gsc_host" / ("g_cod1_actor_" + name + ".inc")
    source = CAMPAIGN / k
    text = (source if source.is_file() else ROOT / k).read_text(encoding="utf-8")
    i = text.index(first)
    return text[i:text.index(end, i) if end else None]


def game_function(path, marker):
    text = path.read_text(encoding="utf-8")
    i = text.index(marker)
    return text[i:text.index("\n}", i)+2]


def source():
    old = (HISTORY / "reserve_probe.c").read_text(encoding="utf-8")
    before, sample = old.split('#include "reserve_bodies.inc"')
    sample = sample[:sample.index("static void Reorder")]
    sample = sample.replace("SetUp(void)", "SetUp(int map)")
    sample = sample.replace("    o=ActorXAnimAcquire(r);",
                            "    if(map){cod1NativeAnimEnabled=0;map_placement();return;}\n    o=ActorXAnimAcquire(r);")
    return "\n".join((
        before, '#include "g_cod1_actor_read_phase.h"', '#include "g_cod1_actor_bootstrap.h"',
        actor("registry", "", "/* GAME 57230, 57550"),
        PHASE,
        actor("generic_host", "", '#include "g_cod1_actor_pose_read.h"'),
        actor("notify_names", "static const char actorGenericEmptyName", "static int ActorGenericNamesEqual"),
        actor("generic_host", "static C1GARecord cod1GenericActors", "static c1ago14Prepared_t"),
        actor("generic_host", "static c1agf14Topology_t cod1GenericTopology", "static GscAnimationCatalogEntry"),
        actor("generic_host", "static uint64_t cod1GenericEpoch", "static int TurretMapGunSelected("),
        actor("xanim", "", "/* A pure metadata publication"),
        actor("xanim", "static int ActorXAnimCommandNamesCurrent", '#include "g_cod1_actor_reserve.inc"'),
        actor("reserve", "", "/* LerpPosition owns"),
        actor("reserve", "static void ActorReserveRetire", "static int ActorReserveCommitCommand"),
        actor("face_frame", "static void ActorXAnimFrameMirror", "static int ActorXAnimFrameCommit"),
        actor("registry", "static int ActorDeathLifetime(", "static int ActorBspLinkedOwner("),
        BANK,
        actor("placed_init", "typedef struct {\n C1MapClipRead clip;", "static C1MapSetReview *cod1MapReview"),
        actor("placed_init", "static int ActorMapReviewRow(", "/* Map startup only."),
        actor("placed_init", "static int ActorMapFaceBound(", "static int ActorMapFacePrior("),
        actor("map_clock", "static int ActorMapReserveBound(", "static int ActorMapClockRead("),
        EDIT,
        actor("xanim", "typedef struct C1ActorXAnimCommand {", "/* The command object owns"),
        actor("xanim", "static int ActorXAnimStageJournal(", "static int ActorXAnimStageCommand("),
        actor("xanim", "static int ActorXAnimCommandHasRegistration(", "static int ActorReserveCommitCommand("),
        actor("xanim", "static int ActorXAnimPublishRows(", "/* Specialized compatibility predicates"),
        actor("map_route", "static int ActorMapPredictionEdit(", "static int ActorMapPathApply("),
        actor("animation_motion", "static int ActorModeNumber(", "static int ActorMapModeReady("),
        actor("immediate_host", "static void ActorStoreFacing(", "static int ActorImmediateInvokeCore("),
        actor("map_route", "static int ActorMapPathApply(", "static int ActorMapBlendCommand("),
        game_function(ROOT / GAME / "g_utils.c", "void G_SetOrigin("),
        game_function(ROOT / GAME / "g_utils.c", "void G_SetAngle("),
        actor("registry", "static int ActorRefEqual(", "\n}") + "\n}",
        actor("registry", "static float ActorFloatFromBits(", "\n}") + "\n}",
        actor("registry", "static int ActorQuantizeAngle(", "int G_Cod1ActorInitializeNativeData("),
        actor("locomotion_select", "static int ActorMapDeathPlayback(", "static int ActorMapRouteDomain("),
        actor("path_step", "static int ActorMapManualPosition(", "\n}") + "\n}",
        LINK,
        actor("spatial", "static cod1SpatialActorKey_t ActorSpatialKey(", "static int ActorSpatialCancel("),
        actor("motion", "static int MotionLink(", "/* The Training adapter"),
        "#undef trap_Cod1SpatialActorLink\n#undef trap_LinkEntity",
        actor("reserve", "/* LerpPosition owns", "static uint64_t ActorPredictionResources("),
        actor("locomotion_select", "static int ActorMapReservedMain(", "static int ActorLocomotionAnimationScope("),
        actor("map_clock", '#include "g_cod1_map_clock.h"', "/* Map clock calls never overlap."),
        CALENDAR[:CALENDAR.index("static int ActorMapClockFrame(")],
        actor("map_clock", "static int ActorMapReservedClock(", "static int ActorMapClockReadOwner("),
        CALENDAR[CALENDAR.index("static int ActorMapClockFrame("):],
        actor("map_clock", "static int ActorMapClockChanges(", "static int ActorMapClockDeliver("),
        actor("face_frame", "static void ActorFaceFramePublish(", "static void ActorFaceFramePublishStage("),
        actor("face_frame", "static int ActorXAnimFrameCommit(", "static int ActorXAnimRunFrame("),
        "static void map_placement(void);", sample, CASE,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/O1", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "prediction.c").write_text(source(), encoding="utf-8")
        includes = [flag for src in (CAMPAIGN, ROOT)
                    for sub in ("", "gsc_host", "cod1_gsc") for flag in ("/I", src / GAME / sub)]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS", *includes, "prediction.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "prediction.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

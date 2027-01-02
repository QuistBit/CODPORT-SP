"""Sparse XAnim ownership and ENGINE model handoff after GAME think result 2."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src"

FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_xanim_instance.h"
enum { C1GA_COUNT=16, CONTENTS_CORPSE=0x4000000, SVF_NOCLIENT=1, SVF_BOT=2, SVF_CASTAI=4 };
typedef struct { uint64_t epoch,lease;unsigned slot,generation; } Key;
typedef struct { struct {int number,solid;} s;struct {int linked,contents,bmodel,svFlags;} r; } sharedEntity_t;
typedef struct { int active; unsigned contents,hasDObj;uint64_t topologySerial; Key key;sharedEntity_t*entity; } cod1SpatialActorState_t;
typedef struct { uint64_t serial;Key key;sharedEntity_t*entity; } cod1DObjInstance_t;
static cod1DObjInstance_t*cod1DObjInstances[4];
static cod1SpatialActorState_t cod1SpatialActors[4];
static int associated,resources,queries;
static int CS_KeyEqual(const Key*a,const Key*b){return !memcmp(a,b,sizeof(*a));}
static int CD_Associated(const cod1DObjInstance_t*m){assert(m==cod1DObjInstances[3]);return associated;}
static int CD_QueryResourcesValid(const cod1DObjInstance_t*m){assert(m==cod1DObjInstances[3]);++queries;return resources;}
enum { MAX_GENTITIES=4, COD1_ACTOR_LEASE_ACTOR=2, COD1_ACTOR_CAPACITY=3 };
typedef struct { uint64_t epoch;unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity;uint64_t serial;unsigned kind,actorIndex; } cod1ActorLease_t;
typedef struct { uint64_t id,epoch; } Bank;
typedef struct {
 uint64_t generation[C1GA_COUNT],pending[C1GA_COUNT];
 int pendingTick[C1GA_COUNT];
 c1afl14State_t flags[C1GA_COUNT];
 uint64_t ownerIdentity,serial;
 unsigned nameCount;
} Notify;
typedef struct {Notify*notify; c1atl14Node_t*nodes;uint64_t revision;int tick;
 int used;cod1ActorLease_t lease;const char*names;} C1GARecord;
static unsigned cleared;
static int ActorGenericNameSet(C1GARecord*r,unsigned n,const char*s,int len){
 assert(!s&&!len&&n<C1GA_COUNT&&!r->notify->flags[n].token);
 ++cleared;return 1;
}

enum { C1MAP_BODY_COUNT=2, MAX_CLIENTS=1, ENTITYNUM_MAX_NORMAL=4, C1BODY_POSE_CAPTURED=1, C1BODY_POSE_READY=2 };
typedef struct { uint64_t bank,tree;Key key;struct {uint64_t topologySerial;} model;int busy,cancelled; } C1BodyModel;
typedef struct { unsigned open,frame;int gameFrame,tick;uint64_t model,topology;unsigned phase; } C1BodyPose;
typedef struct { Bank bank;uint64_t generation,identity,tree,record,model,topology;GscEntityRef entity;unsigned slot;int now; } C1BodyPoseKey;
typedef struct {
 struct {int number,solid,cod1TurretActorGeneration,cod1TurretEpochLo,cod1TurretEpochHi,cod1TurretActorTick;
 struct {float trBase[3];} pos,apos;} s;
 struct {int linked,contents,bmodel,svFlags;float currentOrigin[3],currentAngles[3];} r;
 int client,clipmask,neverFree;
} gentity_t;
static struct {int time,previousTime,framenum,spawning,restarted;} level={200,150,4};
static gentity_t g_entities[4];
static Bank cod1GenericMapOwner={39,0};
static int cod1ActorByEntity[4],cod1SentientByEntity[4],allocated;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->slot==b->slot&&a->epoch==b->epoch&&a->generation==b->generation;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return allocated&&r->epoch==UINT64_C(0x700000001)&&
  ((r->slot==2&&r->generation==117)||(r->slot==3&&r->generation==52));
}
static struct {
 unsigned bodyByEntity[4],poseBusy,generation;
 C1BodyModel models[2];C1GARecord body[2];C1BodyPose pose[2];
 cod1ActorLease_t evicted[COD1_ACTOR_CAPACITY];
 c1XAnimTree_t other[3];
 int ready,retained,closing,moving,closed[2],detached[2];
} cod1MapTrees;
typedef struct {cod1ActorLease_t lease;unsigned size,pairs;uint64_t keys,values,bytes;} cod1BspLiveRow_t;
typedef struct {GscEntityRef entity;int startupConsumed,privateFieldsAvailable,nativeStaticAvailable;unsigned rawBytes,rawFieldCount;} cod1PlacedActorSnapshot_t;
typedef struct {int sealed;uint64_t receipt,bytes,keys,values;unsigned size,pairs;} C1Bsp592Match;
static struct {cod1PlacedActorSnapshot_t snapshot;} cod1PlacedActors[4];
static C1Bsp592Match cod1PlacedFieldProof[4];
static int cod1Actors[3],liveRecord;
static int ActorMapAvailable(void){return 1;}
static int ActorLeaseRecordsValid(const cod1ActorLease_t*l){return liveRecord;}
static int ActorBspLinkedOwner(const int*p){return *p;}
/* membership */
static struct {int busy,cancelled;} cod1ActorLookOperation,cod1GenericOperation;
static int cod1MapReview,cod1DisplacedReview,cod1EntityActive=1,cod1EntityReady=1;
static int reserveBusy,predicting;
#define G_Cod1ActorReserveSettled() (!reserveBusy)
#define ActorPredictionBodyRead(r) (predicting&&(r)->slot==2)
#define G_Cod1ActorPlacedMapDataCurrent(b,n) ((b)->id==39&&(n)==C1GA_COUNT-1)
#define BodyPoseUnattached(r) 1
#define AmmoCandidateOwned(r) 0
#define ActorMapSlotMatches(t) ((t)->revision==61)
#define VectorCompare(a,b) (!memcmp(a,b,3*sizeof(float)))
static int validWire;
#define C1SourcePoseWireValid(s,t) (validWire&&(t)==200)
enum { COD1_ACTOR_DELETE_FAILED=8, COD1_ACTOR_ENTRY_ENTERED=4, GSC_ENTITY_ENTRY_RETURNED=7 };
typedef struct {
 GscEntityRef entity;
 cod1ActorLease_t lease;
 int retired,accounted,startupConsumed,stage,entryStatus;
} cod1ActorBootstrapRow_t;
typedef struct {cod1ActorLease_t lease;} cod1ActorLeaseSnapshot_t;
static struct {
 uint64_t epoch,receipt;
 int runComplete;
 unsigned accountedRows,placedRows,returnedRows;
 cod1ActorBootstrapRow_t rows[COD1_ACTOR_CAPACITY];
} cod1ActorPrefix;
static struct { int state; } cod1ActorDeletes[COD1_ACTOR_CAPACITY];
static int deleted,headerOk=1;
static int Cod1ActorDeleteAuthorized(unsigned i){return i==0&&deleted;}
static int Cod1ActorPrefixHeaderCurrent(uint64_t value){return headerOk&&value==71;}
static int Cod1AiRefEqual(const GscEntityRef*a,const GscEntityRef*b){return ActorRefEqual(a,b);}
static int G_Cod1ActorLeaseCurrent(const cod1ActorLease_t*l){
 return liveRecord&&l->serial==81&&l->kind==COD1_ACTOR_LEASE_ACTOR&&l->actorIndex==1&&
        G_Cod1EntitySameAllocation(&l->entity);
}
static int G_Cod1ActorReadLease(const cod1ActorLease_t*l,cod1ActorLeaseSnapshot_t*out,char*e,size_t size){
 if(!G_Cod1ActorLeaseCurrent(l))return 0;
 out->lease=*l;return 1;
}
typedef struct {cod1ActorLease_t lease;unsigned team;} cod1ActorReservationView_t;
typedef struct {unsigned actor_index;GscEntityRef entity;} GscAiArrayMember;
typedef struct {unsigned count;GscAiArrayMember members[COD1_ACTOR_CAPACITY];} GscAiArraySnapshot;
static int G_Cod1ActorCollectReservations(cod1ActorReservationView_t*out,unsigned capacity,
 size_t*count,char*e,size_t size){
 assert(capacity==COD1_ACTOR_CAPACITY);
 *count=0;
 if(liveRecord)out[(*count)++]=(cod1ActorReservationView_t){cod1ActorPrefix.rows[0].lease,2};
 out[(*count)++]=(cod1ActorReservationView_t){{{UINT64_C(0x700000001),3,52},96,COD1_ACTOR_LEASE_ACTOR,2},1};
 return 1;
}
static int placedBody,insideClock;
#define ActorMapOutsideClock() (!insideClock)
#define PlacedFind(r) (placedBody ? (r) : NULL)
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const cod1ActorLease_t*l){
 return !allocated&&l->serial&&l->actorIndex<COD1_ACTOR_CAPACITY&&ActorRefEqual(r,&l->entity);
}
/* production */

static void provenance(void){
 unsigned i;
 for(i=0;i<44;i++){
  cod1ActorLease_t l={{UINT64_C(0x700000001),2,117},81,COD1_ACTOR_LEASE_ACTOR,1};
  C1BodyModel*m=cod1MapTrees.models+1;
  C1BodyPose*p=cod1MapTrees.pose+1;
  C1GARecord*r=cod1MapTrees.body+1;
  Notify n={0};c1atl14Node_t node={0};
  memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
  cod1ActorByEntity[2]=cod1SentientByEntity[2]=0;allocated=1;
  cod1GenericMapOwner.epoch=l.entity.epoch;
  cod1MapTrees.ready=cod1MapTrees.retained=cod1MapTrees.other[2].live=1;
  cod1MapTrees.bodyByEntity[2]=2;cod1MapTrees.generation=100;m->bank=100;
  r->used=1;r->lease=l;r->notify=&n;r->nodes=&node;r->names="node";
  n.ownerIdentity=m->tree=99;m->key.slot=2;m->key.epoch=l.entity.epoch;m->key.generation=117;
  m->key.lease=p->model=18;m->model.topologySerial=p->topology=109;
  p->phase=C1BODY_POSE_READY;p->frame=9;
  switch(i){
   case 0:break;
   case 1:p->open=1;break;
   case 2:cod1MapTrees.poseBusy=1;break;
   case 3:l.serial++;break;
   case 4:l.actorIndex++;break;
   case 5:l.kind++;break;
   case 6:l.entity.slot=0;break;
   case 7:l.entity.generation++;break;
   case 8:l.entity.epoch++;break;
   case 9:cod1MapTrees.ready=0;break;
   case 10:cod1MapTrees.closing=1;break;
   case 11:cod1MapTrees.retained=0;break;
   case 12:cod1MapTrees.generation++;break;
   case 13:cod1MapTrees.bodyByEntity[2]=0;break;
   case 14:cod1MapTrees.closed[1]=1;break;
   case 15:cod1MapTrees.detached[1]=1;break;
   case 16:r->used=0;break;
   case 17:r->notify=NULL;break;
   case 18:r->nodes=NULL;break;
   case 19:r->names=NULL;break;
   case 20:r->lease.serial++;break;
   case 21:r->lease.entity.generation++;break;
   case 22:n.ownerIdentity++;break;
   case 23:cod1MapTrees.other[2].live=0;break;
   case 24:m->busy=1;break;
   case 25:m->cancelled=1;break;
   case 26:m->bank++;break;
   case 27:m->key.slot++;break;
   case 28:m->key.generation++;break;
   case 29:m->key.epoch++;break;
   case 30:m->key.lease++;break;
   case 31:m->model.topologySerial++;break;
   case 32:p->phase=0;break;
   case 33:p->frame=0;break;
   case 34:cod1ActorByEntity[2]=1;break;
   case 35:cod1SentientByEntity[2]=1;break;
   case 36:allocated=0;break;
   case 37:cod1GenericMapOwner.epoch++;break;
   case 38:m->tree++;break;
   case 39:p->topology++;break;
   case 40:p->model++;break;
   case 41:l.entity.slot=4;break;
   case 42:l.actorIndex=COD1_ACTOR_CAPACITY;break;
   case 43:r->lease.serial=l.serial=0;break;
  }
  assert(!G_Cod1BspBodyOwner(NULL));
  assert(G_Cod1BspBodyOwner(&l)==(i<3));
  /* Transfer keeps the original declaration, never an Actor array member. */
  {
   cod1ActorBootstrapRow_t *a=cod1ActorPrefix.rows;
   cod1ActorReservationView_t views[COD1_ACTOR_CAPACITY];
   GscAiArraySnapshot q={0};size_t count=0;
   cod1ActorPrefix.epoch=UINT64_C(0x700000001);cod1ActorPrefix.receipt=71;
   cod1ActorPrefix.accountedRows=cod1ActorPrefix.placedRows=cod1ActorPrefix.returnedRows=1;
   cod1ActorPrefix.runComplete=1;
   *a=(cod1ActorBootstrapRow_t){l.entity,l,0,1,1,COD1_ACTOR_ENTRY_ENTERED,GSC_ENTITY_ENTRY_RETURNED};
   assert(Cod1ActorPrefixCoverage(cod1ActorPrefix.epoch)==(i<3));
   if(!i){
    const uint64_t epoch=cod1ActorPrefix.epoch;
    assert(Cod1AiCollect(14,views,&count,&q)&&count==1&&q.count==1&&q.members[0].entity.slot==3);
    assert(Cod1AiCollect(4,views,&count,&q)&&!q.count);
    assert(!Cod1ActorPrefixCoverage(epoch+1));
#define REJECT(x,bad) do{int old=(x);(x)=(bad);assert(!Cod1ActorPrefixCoverage(epoch));(x)=old;}while(0)
    REJECT(a->accounted,0);REJECT(a->retired,1);REJECT(a->startupConsumed,0);
    REJECT(a->stage,0);REJECT(a->entryStatus,0);REJECT(a->entity.generation,118);
    REJECT(cod1ActorDeletes[0].state,COD1_ACTOR_DELETE_FAILED);
    REJECT(headerOk,0);REJECT(cod1ActorPrefix.accountedRows,0);
    REJECT(cod1ActorPrefix.returnedRows,0);REJECT(cod1ActorPrefix.runComplete,0);
#undef REJECT
    cod1ActorPrefix.runComplete=0;assert(!Cod1ActorPrefixAccounting(epoch));
    liveRecord=1;assert(Cod1ActorPrefixAccounting(epoch));cod1ActorPrefix.runComplete=1;
    assert(Cod1ActorPrefixCoverage(epoch));
    assert(Cod1AiCollect(14,views,&count,&q)&&q.count==2&&q.members[0].entity.slot==2&&q.members[1].entity.slot==3);
    liveRecord=0;a->retired=1;deleted=1;assert(Cod1ActorPrefixCoverage(epoch));
    deleted=0;a->retired=0;
    /* Recycling keeps constructor coverage without creating a live
     * actor, a script-delete receipt or an alias of the new slot. */
    assert(!G_Cod1BspBodyEvicted(NULL));
    cod1MapTrees.evicted[l.actorIndex]=l;
    assert(!G_Cod1BspBodyEvicted(&l));allocated=0;
    assert(G_Cod1BspBodyEvicted(&l)&&Cod1ActorPrefixCoverage(epoch));
    assert(!G_Cod1BspBodyOwner(&l)&&!Cod1ActorDeleteAuthorized(0));
    for(unsigned fault=0;fault<9;++fault){
     cod1ActorLease_t*old=cod1MapTrees.evicted+l.actorIndex;
     switch(fault){
      case 0:++old->entity.generation;break;
      case 1:++old->entity.slot;break;
      case 2:++old->entity.epoch;break;
      case 3:++old->serial;break;
      case 4:++old->actorIndex;break;
      case 5:old->kind=0;break;
      case 6:cod1MapTrees.closing=1;break;
      case 7:cod1MapTrees.ready=0;break;
      case 8:cod1MapTrees.generation=0;break;
     }
     assert(!G_Cod1BspBodyEvicted(&l)&&!Cod1ActorPrefixCoverage(epoch));
     *old=l;cod1MapTrees.closing=0;cod1MapTrees.ready=1;cod1MapTrees.generation=100;
    }
    cod1ActorPrefix.runComplete=0;assert(!Cod1ActorPrefixAccounting(epoch));
    cod1ActorPrefix.runComplete=1;
    memset(cod1MapTrees.evicted,0,sizeof(cod1MapTrees.evicted));
    assert(!Cod1ActorPrefixCoverage(epoch));allocated=1;
    puts("PASS getaiarray after a BSP body transfer, masks, verified delete and stale identity");
   }
  }
  {
   cod1BspLiveRow_t row={l,87,9,151,248,631};
   cod1PlacedActorSnapshot_t *s=&cod1PlacedActors[2].snapshot;
   C1Bsp592Match *proof=cod1PlacedFieldProof+2;
   s->entity=l.entity;s->privateFieldsAvailable=s->startupConsumed=s->nativeStaticAvailable=1;
   s->rawBytes=proof->size=row.size;s->rawFieldCount=proof->pairs=row.pairs;
   proof->sealed=1;proof->receipt=71;proof->bytes=row.bytes;
   proof->keys=row.keys;proof->values=row.values;
   assert(G_Cod1BspLiveRows(&row,1,71)==(i<3));
   if(!i){
    assert(!G_Cod1BspLiveRows(&row,1,72));
    proof->sealed=0;assert(!G_Cod1BspLiveRows(&row,1,71));proof->sealed=1;
    row.keys++;assert(!G_Cod1BspLiveRows(&row,1,71));row.keys--;
    s->startupConsumed=0;assert(!G_Cod1BspLiveRows(&row,1,71));s->startupConsumed=1;
    liveRecord=1;assert(!G_Cod1BspLiveRows(&row,1,71));
    cod1Actors[1]=1;assert(G_Cod1BspLiveRows(&row,1,71));liveRecord=0;
   }
  }
 }
}

static void body_delete(const GscEntityRef*ref,C1GARecord*r,C1BodyPose*p,gentity_t*e){
 Cod1DeleteBody b={0};
 C1BodyModel*m=cod1MapTrees.models+1;
 r->lease.kind=COD1_ACTOR_LEASE_ACTOR;r->lease.serial=37;r->lease.actorIndex=1;
 r->notify->nameCount=1;r->notify->serial=14;
 for(int k=0;k<2;k++){
  placedBody=k;
  assert(DeleteBodyCapture(ref,&b)&&b.placed==k&&b.model==18&&b.slot==1);
  assert(DeleteBodyCurrent(ref,&b,1)&&!DeleteBodyCurrent(ref,&b,0));
  {
   Notify*saved=r->notify;
   Cod1DeleteBody untouched={0};
   r->notify=NULL;
   assert(!DeleteBodyCurrent(ref,&b,1)&&!DeleteBodyCapture(ref,&untouched));
   assert(!untouched.generation);
   r->notify=saved;
  }
#define BAD_BODY(x) do{++(x);assert(!DeleteBodyCurrent(ref,&b,1));--(x);}while(0)
  BAD_BODY(b.slot);BAD_BODY(b.lease.serial);BAD_BODY(b.lease.entity.generation);
  BAD_BODY(b.model);BAD_BODY(b.tree);BAD_BODY(b.identity);BAD_BODY(b.record);
  BAD_BODY(b.registration);BAD_BODY(b.frame);BAD_BODY(b.gameFrame);BAD_BODY(b.topology);
  BAD_BODY(b.placed);BAD_BODY(b.tick);BAD_BODY(b.names);BAD_BODY(b.generation);
  BAD_BODY(insideClock);BAD_BODY(cod1MapTrees.poseBusy);BAD_BODY(e->neverFree);
  BAD_BODY(r->notify->pending[1]);BAD_BODY(r->notify->pendingTick[1]);BAD_BODY(p->open);
  if(k){BAD_BODY(cod1MapTrees.evicted[1].serial);}
  memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
  cod1DeleteFreeFence.body=b;cod1DeleteFreeFence.runtimeBody=*e;
  cod1DeleteFreeFence.runtimeBody.r.linked=0;
  assert(!DeleteBodyGuard(ref));e->r.linked=0;
  assert(!DeleteBodyCurrent(ref,&b,1)&&DeleteBodyGuard(ref));
  cod1DeleteFreeFence.stage=1;assert(DeleteBodyGuard(ref));
  ++e->clipmask;assert(!DeleteBodyGuard(ref));--e->clipmask;
  ++r->revision;assert(!DeleteBodyGuard(ref));--r->revision;
  ++r->notify->ownerIdentity;assert(!DeleteBodyGuard(ref));--r->notify->ownerIdentity;
  ++cod1MapTrees.generation;assert(!DeleteBodyGuard(ref));--cod1MapTrees.generation;
  ++r->lease.entity.generation;assert(!DeleteBodyGuard(ref));--r->lease.entity.generation;
  ++m->key.lease;assert(!DeleteBodyGuard(ref));--m->key.lease;
  assert(DeleteBodyGuard(ref));
  cod1DeleteFreeFence.stage=2;assert(!DeleteBodyGuard(ref));
  assert(!DeleteBodyRetired(ref,&b));
  allocated=0;assert(!DeleteBodyRetired(ref,&b));
  cod1MapTrees.bodyByEntity[2]=0;cod1MapTrees.detached[1]=cod1MapTrees.closed[1]=1;
  assert(!DeleteBodyRetired(ref,&b));m->key.lease=0;
  ++r->notify->serial;assert(!DeleteBodyRetired(ref,&b));--r->notify->serial;
  ++r->lease.serial;assert(!DeleteBodyRetired(ref,&b));--r->lease.serial;
  assert(DeleteBodyRetired(ref,&b));
  assert(G_Cod1BspBodyEvicted(&b.lease)==k);
  if(k)assert(!DeleteBodyRetired(ref,&b));
  memset(&cod1MapTrees.evicted[1],0,sizeof(cod1MapTrees.evicted[1]));
  allocated=1;cod1MapTrees.bodyByEntity[2]=2;cod1MapTrees.detached[1]=cod1MapTrees.closed[1]=0;
  m->key.lease=18;e->r.linked=1;
#undef BAD_BODY
 }
 placedBody=0;
}
static void physical(void){
 int i;
 for(i=0;i<39;i++){
  GscEntityRef ref={UINT64_C(0x700000001),2,117};
  Notify n={0};c1atl14Node_t node={0};c1XAnimRow_t row={0};
  gentity_t*e=g_entities+2;
  C1BodyModel*m=cod1MapTrees.models+1;
  C1BodyPose*p=cod1MapTrees.pose+1;
  C1GARecord*r=cod1MapTrees.body+1;
  memset(&cod1MapTrees,0,sizeof(cod1MapTrees));memset(e,0,sizeof(*e));
  cod1MapTrees.bodyByEntity[2]=2;cod1MapTrees.generation=100;
  cod1ActorByEntity[2]=cod1SentientByEntity[2]=0;allocated=1;
  cod1GenericMapOwner.epoch=ref.epoch;
  cod1MapTrees.ready=cod1MapTrees.retained=cod1MapTrees.other[2].live=1;
  cod1MapTrees.other[2].rows=&row;
  r->used=1;r->lease.entity=ref;r->notify=&n;r->nodes=&node;r->names="node";
  cod1MapTrees.other[2].revision=61;r->revision=77;r->tick=200;
  p->frame=9;p->gameFrame=4;p->phase=C1BODY_POSE_READY;p->tick=150;
  m->bank=100;m->key.slot=2;m->key.epoch=ref.epoch;m->key.generation=117;
  n.ownerIdentity=m->tree=99;m->key.lease=p->model=18;m->model.topologySerial=p->topology=109;
  cod1GenericOperation.busy=0;
  e->s.number=2;e->r.linked=1;e->r.svFlags=SVF_NOCLIENT;e->clipmask=0x820011;
  e->s.cod1TurretActorGeneration=117;e->s.cod1TurretEpochHi=7;e->s.cod1TurretEpochLo=1;
  e->s.cod1TurretActorTick=150;validWire=1;
  switch(i){
   case 0:break;
   case 1:e->s.cod1TurretActorTick=200;break;
   case 2:r->tick=150;p->gameFrame=3;break;
   case 3:ref.slot=4;break;
   case 4:ref.generation++;break;
   case 5:ref.epoch++;break;
   case 6:p->frame=0;break;
   case 7:p->gameFrame--;break;
   case 8:p->open=1;break;
   case 9:r->tick=150;break;
   case 10:e->r.contents=1;break;
   case 11:e->r.linked=0;break;
   case 12:e->r.bmodel=1;break;
   case 13:e->r.svFlags=0;break;
   case 14:e->s.solid=1;break;
   case 15:e->s.number++;break;
   case 16:e->clipmask++;break;
   case 17:e->s.pos.trBase[0]=1;break;
   case 18:e->s.apos.trBase[0]=1;break;
   case 19:e->s.cod1TurretEpochHi++;break;
   case 20:e->s.cod1TurretEpochLo++;break;
   case 21:e->s.cod1TurretActorGeneration++;break;
   case 22:e->s.cod1TurretActorTick=100;break;
   case 23:validWire=0;break;
   case 24:m->key.lease++;break;
   case 25:cod1MapTrees.other[2].revision++;break;
   case 26:cod1MapTrees.bodyByEntity[2]=0;break;
   case 27:cod1MapTrees.poseBusy=1;break;
   case 28:e->client=1;break;
   case 29:cod1MapTrees.generation++;break;
   case 30:r->revision=0;break;
   case 31:m->model.topologySerial++;break;
   case 32:cod1MapTrees.moving=1;break;
   case 33:p->phase=C1BODY_POSE_CAPTURED;break;
   case 34:cod1GenericOperation.busy=1;break;
   case 35:cod1SentientByEntity[2]=1;break;
   case 36:cod1MapTrees.detached[1]=1;break;
   case 37:m->busy=1;break;
   case 38:m->cancelled=1;break;
  }
  assert(G_Cod1MapBodyPhysical(&ref)==(i<3?18:0));
  r->lease.kind=COD1_ACTOR_LEASE_ACTOR;r->lease.serial=37;r->lease.actorIndex=1;
  {Cod1DeleteBody b;assert(DeleteBodyCapture(&ref,&b)==(i<3));}
  if(i<3)body_delete(&ref,r,p,e);
  reserveBusy=1;
  assert(!G_Cod1MapBodyPhysical(&ref));
  predicting=1;
  assert(G_Cod1MapBodyPhysical(&ref)==(i<3?18:0));
  if(i==0){
   C1BodyPoseKey k={cod1GenericMapOwner,100,99,61,77,18,109,ref,1,200};
   assert(BodyPoseOwnerRead(&k,C1BODY_POSE_READY)&&!BodyPoseOwner(&k,C1BODY_POSE_READY));
   cod1ActorLookOperation.busy=1;assert(!G_Cod1MapBodyPhysical(&ref));
   cod1ActorLookOperation.busy=0;
  }
  reserveBusy=predicting=0;
  cod1ActorLookOperation.busy=1;
  assert(G_Cod1MapBodyPhysical(&ref)==(i<3?18:0));
  if(i==0){
   C1BodyPoseKey k={cod1GenericMapOwner,100,99,61,77,18,109,ref,1,200};
   assert(BodyPoseOwnerRead(&k,C1BODY_POSE_READY)&&!BodyPoseOwner(&k,C1BODY_POSE_READY));
   ++k.record;assert(!BodyPoseOwnerRead(&k,C1BODY_POSE_READY));
  }
  cod1ActorLookOperation.cancelled=1;
  assert(!G_Cod1MapBodyPhysical(&ref));
  cod1ActorLookOperation.cancelled=cod1ActorLookOperation.busy=0;
 }
}

static void sparse(void){
 unsigned bits,i,count=0;
 for(bits=1;bits<4096;bits++){
  uint16_t slots[16]={0};
  c1XAnimRow_t rows[13]={0},old[13];
  c1XAnimTree_t t={0};
  t.count=16;t.live=0;t.capacity=t.high=12;t.slots=slots;t.rows=rows;t.serial=300;
  for(i=12;i;i--){
   unsigned n=(i*5)%16;
   c1XAnimRow_t*r=rows+i;
   if(!(bits&(1u<<(i-1)))){
    r->nextSibling=(uint16_t)t.freeHead;t.freeHead=i;continue;
   }
   t.live++;slots[n]=r->slot=(uint16_t)i;r->ordinal=(uint16_t)n;
   r->generation=200+i;r->registrationGeneration=500+i;
   r->flag.token=n+1;r->server.phase=.25f;r->client.phase=.75f;
  }
  assert(BodyTreeLayout(&t));
  memcpy(old,rows,sizeof(old));
  BodyTreeReissue(&t,688);
  assert(BodyTreeLayout(&t)&&t.serial==688+t.live);
  for(i=1;i<=12;i++){
   if(old[i].generation){
    assert(rows[i].generation>688);
    old[i].generation=rows[i].generation;
   }
   assert(!memcmp(rows+i,old+i,sizeof(rows[i])));
  }
  if(t.freeHead){
   unsigned j=t.freeHead;
   uint16_t saved=rows[j].nextSibling;
   rows[j].nextSibling=(uint16_t)j;assert(!BodyTreeLayout(&t));
   rows[j].nextSibling=13;assert(!BodyTreeLayout(&t));
   rows[j].nextSibling=saved;slots[0]=(uint16_t)j;assert(!BodyTreeLayout(&t));slots[0]=0;
   rows[j].generation=1;assert(!BodyTreeLayout(&t));rows[j].generation=0;
   t.freeHead=0;assert(!BodyTreeLayout(&t));t.freeHead=j;
  }
  assert(BodyTreeLayout(&t));++count;
  t.capacity=11;assert(!BodyTreeLayout(&t));t.capacity=12;
  slots[0]=65535;assert(!BodyTreeLayout(&t));
 }
 assert(count==4095);
}

static void adoption(void){
 unsigned i;
 for(i=0;i<65536;i++){
  sharedEntity_t e={{3,0},{0,0,0,SVF_NOCLIENT}},wrong=e;
  cod1SpatialActorState_t s={1,CONTENTS_CORPSE,1,0,{4,22,3,7},&e};
  cod1DObjInstance_t m={546,{4,22,3,7},&e};
  cod1DObjInstances[3]=(i&1)?NULL:&m;
  cod1SpatialActors[3].active=!!(i&2);
  if(i&4)s.active=0;
  if(i&8)s.contents=0;
  if(i&16)s.hasDObj=0;
  if(i&32)s.topologySerial=7;
  e.r.linked=!!(i&64);e.r.contents=!!(i&128);e.s.solid=!!(i&256);
  if(i&512)e.r.svFlags=0;
  if(i&1024)m.serial=0;
  if(i&2048)m.entity=&wrong;
  if(i&4096)++m.key.generation;
  if(i&8192)--m.key.lease;
  associated=!(i&16384);resources=!(i&32768);queries=0;
  assert(CS_FreshBodyModel(3,&s)==!i);
  assert(s.topologySerial==(!i?546:(i&32)?7:0));
  assert(queries==!(i&32767));
 }
}
static void clocks(void){
 unsigned i;
 for(i=0;i<32;i++){
  c1XAnimTree_t t={0};
  c1XAnimRow_t rows[17]={0},*leaf;
  uint16_t slots[16]={1,2};
  c1XAnimTxn_t tx={0};
  c1agt14Definition_t defs[16]={0};
  c1atl14Node_t nodes[16]={0};
  Notify n={0};
  C1GARecord r={&n,nodes,3};
  t.count=t.capacity=16;t.live=t.high=2;t.serial=19;t.rows=rows;t.slots=slots;t.defs=defs;
  rows[1].generation=11;rows[1].firstChild=rows[1].lastChild=1;rows[1].slot=1;
  rows[1].server.currentWeight=rows[1].server.goalWeight=1;
  rows[2].ordinal=1;rows[2].generation=12;rows[2].slot=2;
  rows[2].firstChild=rows[2].lastChild=rows[2].prevSibling=rows[2].nextSibling=C1XANIM_NONE;
  rows[2].server.phase=.75f;rows[2].server.currentWeight=rows[2].server.goalWeight=1;
  rows[2].server.rate=1;rows[2].flag.token=2;rows[2].flag.cursor=-1;
  n.generation[1]=rows[2].registrationGeneration=67;n.flags[1]=rows[2].flag;
  nodes[0]=rows[1].server;nodes[1]=rows[2].server;
  if(i&1)n.generation[1]++;
  if(i&2)n.pendingTick[1]=4;
  if(i&4)n.pending[1]=65;
  if(i&8)n.flags[1].cursor=2;
  if(i&16)nodes[1].phase=.5f;
  assert(C1XAnimStart(&tx,&t));
  leaf=C1XAnimEdit(&tx,1);assert(leaf);leaf->server.phase=1;
  assert(BodyClockApply(&r,&tx)==!i);C1XAnimDiscard(&tx);
  assert(r.revision==(!i?4:3)&&rows[2].server.phase==(!i?1.0f:.75f));
  if(!i){
   assert(nodes[1].phase==1&&n.generation[1]==67);
   assert(C1XAnimStart(&tx,&t)&&C1XAnimRemoveLeaf(&tx,1)&&BodyClockApply(&r,&tx));
   C1XAnimDiscard(&tx);
   assert(BodyTreeLayout(&t)&&!n.generation[1]&&!n.flags[1].token&&cleared==1);
  }
 }
}
int main(void){
 sparse();adoption();clocks();physical();provenance();
 puts("PASS 4095 sparse trees, 65536 fresh body DObj cases, 32 clock guards, retired leaf, 39 physical handoffs across Look states and 44 BSP body ownership cases");
 return 0;
}
"""


def function(text, name):
    start = text.index("static " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = CAMPAIGN / "game/gsc_host"
    game = (host / "g_cod1_entity_host.c").read_text(encoding="utf-8")
    frame = (host / "g_cod1_actor_face_frame.inc").read_text(encoding="utf-8")
    body = (ROOT / "src/game/gsc_host/g_cod1_actor_map_body.inc").read_text(encoding="utf-8")
    server = (CAMPAIGN / "server/sv_cod1_actor_model_apply.inc").read_text(encoding="utf-8")
    read = body.index("uint64_t G_Cod1MapBodyPhysical(")
    evicted = body.index("int G_Cod1BspBodyEvicted(")
    placed = (host / "g_cod1_placed_actor_intake.inc").read_text(encoding="utf-8")
    rows = placed.index("int G_Cod1BspLiveRows(")
    bootstrap = (host / "g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
    ai = (host / "g_cod1_ai_array_host.inc").read_text(encoding="utf-8")
    owner = body.index("int G_Cod1BspBodyOwner(")
    tx = (host / "g_cod1_entity_delete_transaction.inc").read_text(encoding="utf-8")
    end = tx.index("} Cod1DeleteBody;") + len("} Cod1DeleteBody;")
    receipt = tx[tx.rindex("typedef struct {", 0, end):end]
    code = FIXTURE.replace("/* membership */", function(game, "int BodyMemberAt"))
    code = code.replace("/* production */", "\n".join((
        body[owner:body.index("\n}", owner) + 2], body[evicted:body.index("\n}", evicted) + 2],
        placed[rows:placed.index("\n}", rows) + 2],
        function(bootstrap, "int Cod1ActorPrefixCurrent"), function(bootstrap, "int Cod1ActorPrefixAccounting"),
        function(bootstrap, "int Cod1ActorPrefixCoverage"), function(ai, "int Cod1AiCollect"),
        function(game, "int BodyTreeLayout"), function(game, "void BodyTreeReissue"),
        function(server, "int CS_FreshBodyModel"), function(frame, "void ActorXAnimFrameMirror"),
        function(body, "int BodyClockApply"), function(game, "int BodyPoseOwnerRead"),
        function(game, "int BodyPoseOwner"), body[read:body.index("\n}", read) + 2],
        receipt, function(game, "int BodyRegistrationsIdle"), function(game[game.rindex("static int BodyAllocationHeld("):], "int BodyAllocationHeld"),
        function(game, "int DeleteBodyCurrent"), function(game, "int DeleteBodyCapture"),
        function(game, "int DeleteBodyRetired"),
        "static struct { int stage; Cod1DeleteBody body; gentity_t runtimeBody; } cod1DeleteFreeFence;",
        function(tx, "int DeleteBodyGuard"))))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "body.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "body.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "body.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

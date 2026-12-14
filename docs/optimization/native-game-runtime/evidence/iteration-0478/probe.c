#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include <assert.h>
#include <stdio.h>
static qboolean g_cod1MapEntities=qtrue;
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
#include <stddef.h>
#include "g_cod1_actor_read_phase.h"
static int retired;
static void ActorFaceFrameRetire(unsigned i,const GscEntityRef *q){assert(i==0 && q->slot==144);retired++;}
static void ActorFaceBonesRetire(unsigned i){assert(!i);retired++;}
#include "g_cod1_actor_bootstrap.h"
static struct {uint64_t id,epoch,receipt;int prepared,cancelled,attempted,consumed;} gscTestEarlyProgram;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static GscSession *gscTestSession;
static uint64_t gscTestId;
int MapCurrent(uint64_t);
#define GscCampaignProgramCurrent MapCurrent
static uint64_t cod1TurretAnimationReceipt;
static const unsigned char *cod1TurretAnimationATR[1];
static size_t cod1TurretAnimationATRBytes[1];
static int TurretAnimationBanks(void){abort();}
int trap_Cvar_VariableIntegerValue(const char *n){abort();}
static int ActorScriptedReady(uint64_t epoch){abort();}
#include "registry.inc"
extern void (*onMapCheck)(void);
static void invalidate(void){cod1TurretAnimationReceipt++;onMapCheck=NULL;}
#include "g_cod1_body_animation.h"
#include "g_cod1_body_catalog.h"
static cod1ActorLease_t lease;
static CatalogSample sample,prior;
static int forbidden(void *ctx){abort();}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    cod1ActorBankOwner_t b={77,37,id,v.program};
    gscTestEarlyProgram.consumed=0;
    gscTestSession=s;gscTestId=id;
    gscTestEarlyProgram.id=id;gscTestEarlyProgram.epoch=77;gscTestEarlyProgram.receipt=37;
    gscTestEarlyProgram.attempted=gscTestEarlyProgram.prepared=gscVehicleFramesSelected=1;
    level.spawning=qtrue;cod1PlacedBankBusy=1;cod1EntityActive=1;cod1EntityEpoch=77;
    assert(!cod1GenericMapOwner.program&&G_Cod1GscPreparedBankLive(&b));
    assert(ActorGenericBuildFrom(&b)&&ActorGenericMapCurrent(&b));
    cod1PlacedBankBusy=0;level.spawning=qfalse;
    assert(!ActorGenericMapCurrent(&b)&&ActorGenericMapMatches(&b)&&!ActorGenericBuild());
    assert(!G_Cod1ActorPlacedMapDataCurrent(&b,v.declared)&&!GscMapActorBankReport(0));
    sample=(CatalogSample){b,v,{0},cod1GenericMapPeer};
    assert(!CatalogObserved(sample));
}
void prepared(GscSession *session,uint64_t id,GscActorCatalogView v){
    C1BodyMove q={0};CatalogSample x;
    unsigned gen=(unsigned)v.instance;
    cod1ActorRecord_t *a=cod1Actors;
    cod1SentientRecord_t *s=cod1Sentients;
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *o=cod1ActorXAnim;
    GscEntityRef ref={77,144,gen};
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityEpoch=ref.epoch;cod1EntityActive=1;cod1EntityGeneration[144]=gen;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    memset(a,0,sizeof *a);memset(s,0,sizeof *s);
    lease.entity=a->owner=s->owner=ref;lease.serial=a->serial=s->serial=42+gen;
    cod1ActorByEntity[144]=cod1SentientByEntity[144]=1;
    lease.kind=s->kind=COD1_ACTOR_LEASE_ACTOR;
    a->dobj.present=a->nativeDataInitialized=a->spatial.linked=1;
    a->dobj.summary.topologySerial=101;
    assert(G_Cod1ActorLeaseCurrent(&lease) && !G_Cod1ActorLinkedAndAlive(&lease));
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;
    sample.prepared=v;
    assert(!GscMapActorBankReport(1));
    onMapCheck=invalidate;
    assert(!CatalogObserved(sample)&&!onMapCheck&&cod1TurretAnimationReceipt==1);
    cod1TurretAnimationReceipt=0;
    assert(CatalogObserved(sample)&&!CatalogObserved(prior));
    x=sample;x.compiled.source++;assert(!CatalogObserved(x));
    x=sample;x.prepared.instance++;assert(!CatalogObserved(x));
    x=sample;x.prepared.space++;assert(!CatalogObserved(x));
    x=sample;x.prepared.definition++;assert(!CatalogObserved(x));
    x=sample;x.bank.early++;assert(!CatalogObserved(x));
    x=sample;x.peer++;assert(!CatalogObserved(x));
    assert(!cod1GenericEpoch&&!cod1GenericReceipt&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
    assert(!r->used&&ActorGenericFresh(r,&lease,v.instance,v.space,level.time));
    q.lease=lease;q.runtime=v.instance;q.catalog=v.space;q.tick=level.time;
    q.receipt=v.program;q.topology=101;q.identity=r->notify->ownerIdentity;
    assert(CatalogRecordMatches(sample,&lease,q.identity,r->revision,level.time));
    assert(!CatalogRecordMatches(sample,&lease,q.identity,r->revision+1,level.time));
    assert(!ActorGenericBuild()&&!ActorXAnimAcquire(r)&&!o->tree.slots);
    assert(!BodyMoveAnimation(&q,forbidden,NULL)&&!bodyAnimation[0].entity.epoch&&r->used);
    ActorGenericRetire(0,&lease.entity);
    assert(!r->used&&!r->nodes&&CatalogObserved(sample)&&!CatalogRecordMatches(sample,&lease,q.identity,1,level.time));
    printf("program=%llu source=%llu instance=%llu space=%llu definition=%llu declared=%u game=%u nodes=%u rows=%d retired=%d playback=0 move=0\n",
        v.program,v.source,v.instance,v.space,v.definition,v.declared,cod1GenericTopology.count,v.nodes,v.rows_available,retired);
    prior=sample;
    cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
    memset(&cod1GenericMapOwner,0,sizeof(cod1GenericMapOwner));
    gscTestSession=NULL;
}

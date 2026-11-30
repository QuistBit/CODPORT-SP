/* Service boundary of the real GAME producer. Only owner lookup, the
 * prepared map bank and the read-only ENGINE syscall are supplied here. */
#include "../../src/server/server.h"
#include "../../src/game/bg_cod1_turret_actor_wire.h"
#include "../../src/qcommon/cod1_actor_turret_tree14.h"
enum { COD1_ACTOR_CAPACITY=1 };
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity;unsigned actorIndex; } TestLease;
typedef struct { int used;GscEntityRef actor,owner; } C1TRecord;
typedef struct { int used,selected;TestLease lease;GscEntityRef actor,gun;
    uint64_t actorClockIdentity,actorClockRevision;c1att14Tree_t actorTree[2]; } C1TARecord;
typedef struct { TestLease lease;uint64_t revision,detachedMGIdentity;int tick,mgTick,detachedMG;
    GscEntityRef lastMGGun;const c1atl14Node_t *nodes; } C1GARecord;
typedef struct { int used;GscEntityRef owner;uint64_t sharedGenericRevision,sharedMGRevision; } C1TActorPublished;
typedef struct { uint64_t identity;c1XAnimTree_t tree; } C1ActorXAnim;
typedef struct { struct { int mounted;GscEntityRef occupiedGun,requestedGun; } turretMount; } cod1ActorRecord_t;
static C1TRecord cod1Turrets[1];
static C1TARecord cod1TurretAnimations[1];
static C1TActorPublished cod1TurretPublished[1],cod1UnmountedPublished[1];
static uint64_t cod1EntityEpoch=44,cod1GenericLookEpoch=44,cod1GenericLookBusy,cod1TurretBankEpoch=44,cod1TurretAnimationReceipt=11;
static const c1ar14Root_t *cod1TurretRoots[2][21];
static int ActorGenericMGMap(unsigned result[2][25]) {memcpy(result,map,sizeof(map));return 1;}
static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b) {return a->slot==b->slot && a->generation==b->generation && a->epoch==b->epoch;}
static C1TRecord *TurretFind(const GscEntityRef *o) {return ActorRefEqual(o,&cod1Turrets->owner)?cod1Turrets:NULL;}
static int ActorGenericDt(int n,float *dt) {if(n<0 || n>60000)return 0;*dt=n*.001f;return 1;}
#include "../../src/game/gsc_host/g_cod1_shared_mg.inc"

static c1spObject_t observedSource;
static c1atl14Node_t observedClient,observedServer;
static unsigned wantOrdinal,requests,copies;
static int alias;
int trap_C1SP_Put(const c1spObject_t *object,const c1spRow_t *rows) {
    unsigned i;
    observedSource=*object;
    if(!rows) {++requests;return alias?1:C1SP_NEED_ROWS;}
    for(i=0;i<object->count && rows[i].ordinal!=wantOrdinal;++i) {}
    assert(i<object->count);observedClient=rows[i].client;observedServer=rows[i].server;++copies;return 1;
}

static void checkHost(const c1XAnimTree_t *tree,c1atl14Node_t groups[2][25]) {
    static c1ar14Root_t root;
    C1ActorXAnim native={0};C1GARecord r={0};cod1ActorRecord_t actor={0};
    c1spObject_t o={0};entityState_t state={0};
    GscEntityRef gun={44,148,4},owner={44,149,7};
    unsigned g,k;
    native.identity=351;native.tree=*tree;r.nodes=fallback;r.lease.entity=owner;r.tick=490;r.revision=90;
    cod1Turrets->actor=owner;cod1Turrets->owner=gun;cod1Turrets->used=1;
    actor.turretMount.occupiedGun=actor.turretMount.requestedGun=gun;actor.turretMount.mounted=1;
    cod1TurretAnimations->lease=r.lease;cod1TurretAnimations->actor=owner;cod1TurretAnimations->gun=gun;
    cod1TurretAnimations->used=1;cod1TurretAnimations->selected=1;cod1TurretAnimations->actorClockIdentity=13;
    cod1TurretAnimations->actorClockRevision=cod1TurretPublished->sharedMGRevision=19;
    cod1TurretPublished->used=1;cod1TurretPublished->owner=owner;cod1TurretPublished->sharedGenericRevision=r.revision;
    root.magic=C1AR14_MAGIC;root.flags=2;root.fps=30;root.intervals=60;
    for(g=0;g<2;++g) {
        cod1TurretAnimations->actorTree[g].sampleTick=500;
        memcpy(cod1TurretAnimations->actorTree[g].node,groups[g],25*sizeof(groups[g][0]));
        for(k=0;k<21;++k)cod1TurretRoots[g][k]=&root;
    }
    wantOrdinal=map[1][10];
    c1atl14Node_t *moving=&cod1TurretAnimations->actorTree[1].node[10];
    moving->phase=.625f;moving->oldPhase=.375f;moving->currentWeight=moving->goalWeight=.25f;
    o.clockTransfer=2;o.actorTick=500;o.key.epoch=44;o.treeRevision=tree->revision;
    state.cod1TurretActorVersion=2;state.cod1TurretActorGun=148;state.cod1TurretActorGunGeneration=4;
    ActorSharedMGPublish(&r,&native,&actor,&state,&o,1);
    assert(copies==1 && observedServer.phase==.625f && observedClient.phase==.375f && observedSource.mg.seedTransfer==2);
    alias=1;ActorSharedMGPublish(&r,&native,&actor,&state,&o,0);alias=0;assert(copies==1 && requests==2);
    moving->phase=.8125f;moving->oldPhase=.6875f;++cod1TurretAnimations->actorClockRevision;
    ActorSharedMGPublish(&r,&native,&actor,&state,&o,0);assert(requests==2); /* stale endpoint witness */
    cod1TurretPublished->sharedMGRevision=cod1TurretAnimations->actorClockRevision;
    ActorSharedMGPublish(&r,&native,&actor,&state,&o,0);
    assert(copies==2 && observedServer.phase==.8125f && observedClient.phase==.375f && observedSource.mg.seedTransfer==2);
    o.clockTransfer=3;ActorSharedMGPublish(&r,&native,&actor,&state,&o,1);
    assert(copies==3 && observedClient.phase==.6875f && observedSource.mg.seedTransfer==3);
    for(g=0;g<2;++g)for(k=0;k<25;++k) fallback[map[g][k]]=cod1TurretAnimations->actorTree[g].node[k];
    actor.turretMount.mounted=0;r.detachedMG=1;r.detachedMGIdentity=13;r.lastMGGun=gun;r.mgTick=r.tick=500;
    *cod1UnmountedPublished=*cod1TurretPublished;cod1UnmountedPublished->sharedMGRevision=r.revision;
    ++cod1Turrets->owner.generation;state.cod1TurretActorVersion=3;o.clockTransfer=4;
    ActorSharedMGPublish(&r,&native,&actor,&state,&o,1);
    assert(copies==4 && observedSource.mg.kind==C1SP_MG_DETACHED && observedSource.mg.gunGeneration==4 &&
           observedServer.phase==.8125f && observedClient.phase==.6875f);
    ActorSharedMGReset();
}

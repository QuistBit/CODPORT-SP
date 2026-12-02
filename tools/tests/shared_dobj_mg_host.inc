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
typedef struct { int used;TestLease lease;uint64_t revision,detachedMGIdentity;int tick,mgTick,detachedMG;
    GscEntityRef lastMGGun;const c1atl14Node_t *nodes; } C1GARecord;
typedef struct { int used;GscEntityRef owner;uint64_t sharedGenericRevision,sharedMGRevision; } C1TActorPublished;
typedef struct { uint64_t identity;c1XAnimTree_t tree; } C1ActorXAnim;
typedef struct { struct { int mounted;GscEntityRef occupiedGun,requestedGun; } turretMount;struct {int present,busy;struct {uint64_t topologySerial;} summary;} dobj; } cod1ActorRecord_t;
static C1TRecord cod1Turrets[1];
static C1TARecord cod1TurretAnimations[1];
static C1TActorPublished cod1TurretPublished[1],cod1UnmountedPublished[1];
static uint64_t cod1EntityEpoch=44,cod1GenericLookEpoch=44,cod1GenericLookBusy,cod1TurretBankEpoch=44,cod1TurretAnimationReceipt=11;
static const c1ar14Root_t *cod1TurretRoots[2][21];
static uint16_t cod1TurretActorOrdinals[2][25];
static uint64_t cod1TurretAnimationEpoch=44;
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static struct { entityState_t s; } g_entities[160];
static int ActorLeaseValid(const TestLease *l) {return l->actorIndex==0 && l->entity.epoch==44 && l->entity.slot==149 && l->entity.generation==7;}
static int ActorGenericMGMap(unsigned result[2][25]) {memcpy(result,map,sizeof(map));return 1;}
static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b) {return a->slot==b->slot && a->generation==b->generation && a->epoch==b->epoch;}
static C1TRecord *TurretFind(const GscEntityRef *o) {return ActorRefEqual(o,&cod1Turrets->owner)?cod1Turrets:NULL;}
static int ActorGenericDt(int n,float *dt) {if(n<0 || n>60000)return 0;*dt=n*.001f;return 1;}
#include "../../src/game/gsc_host/g_cod1_shared_mg.inc"
#include "../../src/game/gsc_host/g_cod1_shared_mg_body.inc"
#include "../../src/qcommon/cod1_shared_dobj_transfer.h"
#include "../../src/qcommon/cod1_shared_dobj_clock.h"
#include "../../src/cgame/cg_cod1_shared_mg_body.h"

static c1spObject_t observedSource;
static c1atl14Node_t observedClient,observedServer;
static unsigned wantOrdinal,requests,copies;
static int alias;
static c1spRow_t latest[98];
int trap_C1SP_Put(const c1spObject_t *object,const c1spRow_t *rows) {
    unsigned i;
    observedSource=*object;
    if(!rows) {++requests;return alias?1:C1SP_NEED_ROWS;}
    for(i=0;i<object->count && rows[i].ordinal!=wantOrdinal;++i) {}
    assert(i<object->count);memcpy(latest,rows,object->count*sizeof(*rows));observedClient=rows[i].client;observedServer=rows[i].server;++copies;return 1;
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
    /* An independently selected MG actor has no generic clock allocation. */
    {
        C1TARecord *a=cod1TurretAnimations;
        entityState_t *s=&g_entities[149].s;
        const c1spRow_t *leaf;
        c1spObject_t previous;
        c1spEventQueue_t queue={0};
        float weight[2][25],phase[2][21],server[2][21];
        unsigned sent,frames;
        *cod1Actors=actor;cod1Actors->turretMount.mounted=1;
        cod1Actors->dobj.present=1;cod1Actors->dobj.summary.topologySerial=35;
        cod1Turrets->owner=gun;cod1TurretPublished->sharedGenericRevision=0;
        for(g=0;g<2;++g)for(k=0;k<25;++k)cod1TurretActorOrdinals[g][k]=(uint16_t)map[g][k];
        s->cod1TurretActorVersion=1;s->number=149;s->cod1TurretActorGeneration=7;s->cod1TurretActorGun=148;
        s->cod1TurretActorGunGeneration=4;s->cod1TurretEpochLo=44;s->cod1TurretActorTick=500;
        a->actorTree[1].loop=1;
        for(k=0;k<21;++k)a->actorTree[1].frequency[k]=6;
        /* The R232 v1 MSG/CG driver generated exactly these 200 inputs.
         * Each is passed through the real GAME no-generic publisher. */
        for(frames=0;frames<200;++frames) {
            ++a->actorClockRevision;cod1TurretPublished->sharedMGRevision=a->actorClockRevision;
            for(g=0;g<2;++g)for(k=0;k<25;++k) {
                c1atl14Node_t *node=a->actorTree[g].node+k;
                node->currentWeight=node->goalWeight=(float)((frames+g*5+k*11)%100+1)/100;node->rate=1;
                if(k>=4)node->phase=(float)((frames*3+g*7+(k-4)*11)%101)/100;
                node->oldPhase=.125f;
            }
            sent=copies;ActorSharedBodyPublish(0,4+frames,1);assert(copies==sent+1 && observedSource.count==51);
            assert(CGSP_BodyInputs(latest,51,0,weight,phase));
            for(g=0;g<2;++g)for(k=0;k<25;++k) {
                assert(weight[g][k]==a->actorTree[g].node[k].currentWeight);
                if(k>=4)assert(phase[g][k-4]==a->actorTree[g].node[k].phase);
            }
        }
        memcpy(server,phase,sizeof(phase));
        assert(CGSP_BodyInputs(latest,51,1,weight,phase)&&phase[1][0]==.125f);
        assert(C1SP_AdvanceClient(latest,51,.025f,NULL,NULL,&queue)&&!queue.count);
        assert(CGSP_BodyInputs(latest,51,1,weight,phase)&&phase[1][0]>.125f);
        assert(CGSP_BodyInputs(latest,51,0,weight,phase)&&!memcmp(server,phase,sizeof(server)));
        previous=observedSource;previous.version=2;
        assert(!C1SP_ClientSameTree(&previous,&observedSource)); /* even equal independent serial numbers */
        sent=requests;++a->gun.generation;ActorSharedBodyPublish(0,204,0);--a->gun.generation;
        ++a->lease.entity.generation;ActorSharedBodyPublish(0,204,0);--a->lease.entity.generation;
        cod1GenericActors->used=1;ActorSharedBodyPublish(0,204,0);cod1GenericActors->used=0;
        ++a->actorClockRevision;ActorSharedBodyPublish(0,204,0);--a->actorClockRevision;
        cod1TurretPublished->used=0;ActorSharedBodyPublish(0,204,0);cod1TurretPublished->used=1;
        assert(requests==sent);
        ++a->actorClockIdentity;++a->actorClockRevision;cod1TurretPublished->sharedMGRevision=a->actorClockRevision;
        ActorSharedBodyPublish(0,204,0);assert(requests==sent);
        ActorSharedBodyPublish(0,205,1);assert(requests==sent+1&&observedSource.mg.seedTransfer==205);
        ActorSharedMGReset();
        puts("PASS R232 v1: 200 GAME->CG numeric inputs, 10000 weights+8400 phases; independent client step, stale publication/gun/lease, profile change and fresh transfer");
    }
}

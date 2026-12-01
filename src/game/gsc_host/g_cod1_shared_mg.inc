#include "../../qcommon/cod1_shared_dobj_mg.h"

typedef struct {
    uint64_t tree,epoch,identity,genericRevision,seedRevision,seedTransfer;
    unsigned seedKind,body;
    c1spMGSource_t source;
    unsigned count;
    c1atl14Node_t client[2][25];
    c1spRow_t rows[C1ALT14_NODES];
} C1ActorSharedMG;
static C1ActorSharedMG *actorSharedMG[COD1_ACTOR_CAPACITY];
static struct {
    uint64_t epoch,receipt;
    c1spMGLayout_t layout;
    unsigned map[2][25],loop[2];
    float frequency[2][21];
} actorSharedMGDefinition;

static void ActorSharedMGReset(void) {
    unsigned i;
    for(i=0;i<COD1_ACTOR_CAPACITY;++i) { free(actorSharedMG[i]);actorSharedMG[i]=NULL; }
    memset(&actorSharedMGDefinition,0,sizeof(actorSharedMGDefinition));
}

static int ActorSharedMGDefinition(const c1XAnimTree_t *tree) {
    unsigned g,i;
    if(!cod1EntityEpoch || cod1GenericLookEpoch!=cod1EntityEpoch || cod1GenericLookBusy ||
       !cod1TurretAnimationReceipt || cod1TurretBankEpoch!=cod1EntityEpoch) return 0;
    if(actorSharedMGDefinition.epoch==cod1EntityEpoch &&
       actorSharedMGDefinition.receipt==cod1TurretAnimationReceipt) return 1;
    if(!ActorGenericMGMap(actorSharedMGDefinition.map) ||
       !C1SP_MGLayout(&actorSharedMGDefinition.layout,tree,actorSharedMGDefinition.map)) return 0;
    for(g=0;g<2;++g) {
        const c1ar14Root_t *bank[21];
        unsigned notes[21];
        c1att14Tree_t group;
        for(i=0;i<21;++i) {
            bank[i]=cod1TurretRoots[g][20-i];if(!bank[i])return 0;notes[i]=bank[i]->noteCount;
        }
        if(!C1ATT14_Init(&group,bank,notes,0)) return 0;
        memcpy(actorSharedMGDefinition.frequency[g],group.frequency,sizeof(group.frequency));
        actorSharedMGDefinition.loop[g]=group.loop;
    }
    actorSharedMGDefinition.epoch=cod1EntityEpoch;actorSharedMGDefinition.receipt=cod1TurretAnimationReceipt;
    return 1;
}

#include "../../qcommon/cod1_shared_dobj_mg_body.h"

static void ActorSharedMGCommit(const C1GARecord *r,const C1ActorXAnim *x,const C1TARecord *animation,
                                c1spObject_t *o,float dt,int transferred) {
    unsigned i,g,body=o->version==COD1_TURRET_ACTOR_WIRE_VERSION;
    unsigned index=body ? animation->lease.actorIndex : r->lease.actorIndex;
    uint64_t identity=o->mg.identity,revision=o->mg.revision;
    unsigned kind=o->mg.kind;
    c1spMGClocks_t clocks;
    C1ActorSharedMG *cache;
    int fresh;
    cache=actorSharedMG[index];
    if(!cache) { cache=calloc(1,sizeof(*cache));if(!cache)return;actorSharedMG[index]=cache; }
    fresh=cache->tree!=o->key.tree || cache->body!=body || cache->epoch!=o->key.epoch || cache->identity!=identity;
    if(fresh) {
        if(!transferred) return; /* No actual client clock transfer to seed this allocation yet. */
        memset(cache,0,sizeof(*cache));cache->body=body;cache->tree=o->key.tree;cache->epoch=o->key.epoch;cache->identity=identity;
    }
    if(transferred && (cache->seedRevision!=revision || cache->seedKind!=(unsigned)kind)) {
        cache->seedTransfer=o->clockTransfer;cache->seedRevision=revision;cache->seedKind=(unsigned)kind;
    }
    o->mg.seedTransfer=cache->seedTransfer;
    if(cache->count && cache->genericRevision==o->treeRevision && !memcmp(&cache->source,&o->mg,sizeof(o->mg))) {
        o->count=cache->count;
        if(trap_C1SP_Put(o,NULL)==C1SP_NEED_ROWS) (void)trap_C1SP_Put(o,cache->rows);
        return;
    }
    cache->count=0;
    memset(&clocks,0,sizeof(clocks));clocks.identity=identity;
    for(g=0;g<2;++g) {
        clocks.client[g]=cache->client[g];
        clocks.frequency[g]=animation ? animation->actorTree[g].frequency : actorSharedMGDefinition.frequency[g];
        clocks.loop[g]=animation ? animation->actorTree[g].loop : actorSharedMGDefinition.loop[g];
        for(i=0;i<25;++i) {
            const c1atl14Node_t *server=animation ? &animation->actorTree[g].node[i] :
                r->nodes+actorSharedMGDefinition.map[g][i];
            clocks.server[g][i]=server;
            if(transferred) {
                c1atl14Node_t *client=cache->client[g]+i;
                client->phase=server->oldPhase;client->cycle=server->oldCycle;client->rate=server->rate;
                client->currentWeight=server->currentWeight;client->goalWeight=server->goalWeight;
                client->remaining=server->remaining;
            }
        }
    }
    if(body) cache->count=C1SP_MGBodyRows(cod1TurretActorOrdinals,&clocks,cache->rows,C1ALT14_NODES);
    else cache->count=C1SP_MGRows(&actorSharedMGDefinition.layout,&x->tree,&clocks,r->nodes,dt,cache->rows,C1ALT14_NODES);
    if(!cache->count) return;
    cache->source=o->mg;cache->genericRevision=o->treeRevision;o->count=cache->count;
    if(trap_C1SP_Put(o,NULL)==C1SP_NEED_ROWS) (void)trap_C1SP_Put(o,cache->rows);
}

static void ActorSharedMGPublish(const C1GARecord *r,const C1ActorXAnim *x,const cod1ActorRecord_t *actor,
                                const entityState_t *s,c1spObject_t *o,int transferred) {
    const C1TARecord *animation=NULL;
    const GscEntityRef *peer;
    uint64_t identity,revision;
    float dt;
    int now=o->actorTick,kind,sampleTick;

    if(!ActorSharedMGDefinition(&x->tree) || r->tick>now || !ActorGenericDt(now-r->tick,&dt)) return;
    if(s->cod1TurretActorVersion==COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION) {
        C1TRecord *gun;
        const C1TActorPublished *published;
        if(!actor->turretMount.mounted || !ActorRefEqual(&actor->turretMount.occupiedGun,&actor->turretMount.requestedGun)) return;
        peer=&actor->turretMount.occupiedGun;gun=TurretFind(peer);
        if(!gun || !ActorRefEqual(&gun->actor,&r->lease.entity)) return;
        animation=cod1TurretAnimations+(gun-cod1Turrets);
        published=cod1TurretPublished+(gun-cod1Turrets);
        if(!published->used || published->sharedGenericRevision!=r->revision ||
           published->sharedMGRevision!=animation->actorClockRevision || !ActorRefEqual(&published->owner,&r->lease.entity) ||
           !animation->used || animation->selected<0 || animation->selected>1 ||
           memcmp(&animation->lease,&r->lease,sizeof(r->lease)) || !ActorRefEqual(&animation->gun,peer) ||
           !ActorRefEqual(&animation->actor,&r->lease.entity) || animation->actorTree[0].sampleTick!=now ||
           animation->actorTree[1].sampleTick!=now || (unsigned)s->cod1TurretActorGun!=peer->slot ||
           (unsigned)s->cod1TurretActorGunGeneration!=peer->generation) return;
        identity=animation->actorClockIdentity;revision=animation->actorClockRevision;
        kind=C1SP_MG_MOUNTED;sampleTick=now;
    } else {
        const C1TActorPublished *published=cod1UnmountedPublished+r->lease.actorIndex;
        if(actor->turretMount.mounted || !r->detachedMG || r->tick!=now || r->mgTick>now ||
           !published->used || published->sharedGenericRevision!=r->revision ||
           published->sharedMGRevision!=r->revision || !ActorRefEqual(&published->owner,&r->lease.entity)) return;
        peer=&r->lastMGGun;identity=r->detachedMGIdentity;revision=r->revision;
        kind=C1SP_MG_DETACHED;sampleTick=r->mgTick;
    }
    if(!identity || !revision || !peer->generation || peer->epoch!=r->lease.entity.epoch) return;
    o->mg.epoch=peer->epoch;o->mg.gunSlot=peer->slot;o->mg.gunGeneration=peer->generation;
    o->mg.identity=identity;o->mg.revision=revision;o->mg.sampleTick=sampleTick;
    o->mg.genericTick=r->tick;o->mg.kind=(uint32_t)kind;o->mg.bankReceipt=cod1TurretAnimationReceipt;
    ActorSharedMGCommit(r,x,animation,o,dt,transferred);
}

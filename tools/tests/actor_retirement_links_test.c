/* Synthetic map, no active model, item, vehicle, motion, loop or linked children. */
#include "g_local.h"
#include "bg_cod1_script_entity.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_bootstrap.h"
#include <stdio.h>
#include <stdlib.h>
#define CHECK(e) do{if(!(e)){fprintf(stderr,"%d %s\n",__LINE__,#e);exit(1);}}while(0)
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype,g_debugMove;
int bg_numItems;
gitem_t bg_itemlist[1];
void QDECL G_Printf(const char *fmt,...){(void)fmt;}
#include "pool.inc"

static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static int cod1EntityActive,cod1EntityReady,cod1EntityDeleteBusy,cod1EntityDeleteCancelled;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static struct {GscEntityRef entity;} cod1AmmoCandidates[MAX_GENTITIES];
static struct {GscEntityRef owner;} cod1EntityNativeStatic[MAX_GENTITIES];
static cod1ActorBootstrapSnapshot_t cod1ActorPrefix;
static int cod1ActorPrefixBusy;
static struct {int complete;} cod1ActorPrepassRecords;
typedef struct {cod1ActorDeleteReceipt_t receipt;int state,notified;} Cod1ActorDeleteRecord;
static Cod1ActorDeleteRecord cod1ActorDeletes[COD1_ACTOR_CAPACITY];
static uint64_t cod1ActorDeleteSerial;
static struct {GscMapExecutionCertificate map_certificate;} gscTestCarbineActors;
static cod1ActorLease_t target,peer;
static int calls,unlinks,retires,observedCommit,freePhases,mode;
enum { SUCCESS, REJECT_NOTIFY, REENTER, REFUSE_FREE, STALE_TIME };
qboolean G_Cod1MapEntities(void){return qtrue;}
static int FreshAuxConstruct(cod1ActorRecord_t*a,const cod1ActorLease_t*l){return a->serial==l->serial;}
static void ActorControllerFresh(uint32_t i,uint64_t serial){CHECK(cod1Actors[i].serial==serial);}
static void TurretMountFresh(uint32_t i,uint64_t serial){CHECK(cod1Actors[i].serial==serial);}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){CHECK(!cod1EntityNativeStatic[r->slot].owner.epoch);}
static void ActorControllerRetire(uint32_t i,const GscEntityRef*r){
    CHECK(i==target.actorIndex&&r->slot==target.entity.slot&&g_entities[r->slot].inuse);
    CHECK(cod1ActorDeletes[0].state==COD1_ACTOR_DELETE_NOTIFIED);
    ++retires;
}
static void FreshAuxRetire(uint32_t i,const GscEntityRef*r){CHECK(i==target.actorIndex&&r->slot==target.entity.slot);}
static void ActorGenericRetire(uint32_t i,const GscEntityRef*r){CHECK(i==target.actorIndex&&r->slot==target.entity.slot);}
static void TurretMountRetire(const GscEntityRef*r){CHECK(r->slot==target.entity.slot);}
static int ActorDObjCancel(const cod1ActorLease_t*l){(void)l;abort();}
static int triggerMode,triggerFault,triggerGuards;
enum { TG_NORMAL,TG_NOT_LINKED,TG_BAD_INLINE,TG_PROTECTED,TG_FLAGS,TG_CHILD,
       TG_WRONG_ACTION,TG_STALE,TG_NO_DEATH,TG_DEATH_MUTATION,TG_NO_UNLINK,
       TG_UNLINK_MUTATION,TG_REUSE,TG_MUTATE_CURRENT,TG_REENTER,TG_CHANGE_OWNER,
       TG_CHILD_LATE,TG_LAST_GUARD,TG_COUNT };
void G_Cod1TriggerUse(gentity_t*a,gentity_t*b,gentity_t*c){(void)a;(void)b;(void)c;abort();}
void G_Cod1TriggerMultipleTouch(gentity_t*a,gentity_t*b,trace_t*c){(void)a;(void)b;(void)c;abort();}
#include "entities.inc"

static int Cod1ActorPrefixPrivate(const void*p,size_t n){
    return Cod1AiOverlap(p,n,&cod1ActorPrefix,sizeof(cod1ActorPrefix))||
           Cod1AiOverlap(p,n,cod1ActorDeletes,sizeof(cod1ActorDeletes));
}
int G_Cod1EntityStorageProtected(const void*p,size_t n){return Cod1ActorPrefixPrivate(p,n);}
static void RuntimeActorDeleteReset(void){}
static int RuntimeActorDeletePrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int RuntimeActorDeleteEntry(const GscEntityRef*r,const cod1ActorLease_t*l){(void)r;(void)l;abort();}
static int RuntimeActorDeleteQuiesce(const GscEntityRef*r,const cod1ActorLease_t*l,int(*fn)(void*),void*c){
    (void)r;(void)l;(void)fn;(void)c;abort();
}
static int noJumper(const GscEntityRef*r,cod1ActorLease_t*l){(void)r;(void)l;return 0;}
static const cod1ActorDeleteOwnerHooks_t jumperRetireHooks={noJumper};
#include "transaction.inc"
#include "owner.inc"

/* Controlled engine leaves. None may mutate the receipt or allocation indices. */
static int same(const GscEntityRef*r){return ActorRefEqual(r,&target.entity);}
static void ActorMotionStopOwner(const GscEntityRef*r){CHECK(same(r)&&!cod1Actors[target.actorIndex].motion.active);}
static int AmmoDObjFreeOwner(const GscEntityRef*r,int pending,char*err,size_t n){
    (void)err;(void)n;return pending&&same(r)&&!AmmoCandidateOwned(r);
}
static void AmmoCandidateRetire(const GscEntityRef*r){CHECK(!AmmoCandidateOwned(r));}
static void NativeStaticDetachAndRetire(const GscEntityRef*r){CHECK(!cod1EntityNativeStatic[r->slot].owner.epoch);}
void G_Cod1PlayerLifetimeRetire(gentity_t*e){CHECK(!e->client);}
int G_Cod1VehicleFreePhase(const GscEntityRef*r,int phase){
    CHECK(same(r)&&phase==freePhases++);
    if(triggerMode){
        if(phase==3)CHECK(!g_entities[r->slot].inuse&&G_Cod1EntityDeleteRetiredIdentity(r,NULL));
        return 1;
    }
    if(phase==3){
        CHECK(!g_entities[r->slot].inuse&&retires==1);
        CHECK(G_Cod1EntityDeleteRetiredIdentity(r,&target));
        CHECK(cod1ActorDeletes[0].state==COD1_ACTOR_DELETE_NOTIFIED&&!cod1ActorPrefix.rows[0].retired);
    }
    return 1;
}
int G_Cod1ItemLifecyclePreparedFreeGuard(const GscEntityRef*r){return same(r);}
int G_Cod1EntityLinksBeforeFree(const GscEntityRef*r){return same(r)&&!g_entities[r->slot].tagParent;}
int G_Cod1TurretFactoryBeforeFree(const GscEntityRef*r){return same(r)&&mode!=REFUSE_FREE;}
int G_Cod1VehicleBeforeFree(const GscEntityRef*r){return same(r);}
int G_Cod1LoopFxBeforeFree(const GscEntityRef*r){return same(r);}
int G_Cod1LoopSoundBeforeFree(const GscEntityRef*r){return same(r);}
void G_Cod1LoopFxAfterFree(const GscEntityRef*r){CHECK(same(r));}
void trap_UnlinkEntity(gentity_t*e){
    CHECK(e==g_entities+target.entity.slot&&e->inuse&&e->r.linked&&calls==1);
    e->r.linked=qfalse;++unlinks;
    if(triggerMode){
        if(triggerFault==TG_NO_UNLINK)e->r.linked=qtrue;
        if(triggerFault==TG_UNLINK_MUTATION)++e->health;
        if(triggerFault==TG_REUSE)++cod1EntityGeneration[target.entity.slot];
    }
}
#include "release.inc"

static gentity_t peerEntity;
static cod1ActorRecord_t peerActor;
static cod1SentientRecord_t peerSentient;
static cod1ActorBootstrapRow_t peerRow;
static Cod1ActorDeleteRecord peerDelete;
static GscDeleteTransactionRequest request;
static GscDeleteTransactionServices api;
static int cert(uint64_t serial){return Cod1ActorPrefixHeaderCurrent(serial);}
static int invoke(void){
    char error[256]={0};
    const GscDeleteTransactionHost*h=G_Cod1EntityDeleteTransactionHost();
    CHECK(h->invoke==DeleteTransactionInvoke&&cod1DeleteOwnerHooks.commit==G_Cod1ActorBootstrapDeleteCommit);
    return h->invoke(h->user,&request,&api,error,sizeof(error));
}
static int current(void *ctx){
    CHECK(ctx==&target);
    if(!g_entities[target.entity.slot].inuse){
        CHECK(freePhases==4&&retires==1&&Cod1ActorDeleteAuthorized(0));
        CHECK(cod1DeleteAttempts[target.entity.slot].retired);
        ++observedCommit;
    }
    return 1;
}
static void unreadable(const GscEntityRef*r){
    cod1ActorDeleteReceipt_t before,out;
    memset(&out,0x71,sizeof(out));memcpy(&before,&out,sizeof(out));
    CHECK(!GscTestReadPlacedRetirement(r,&out)&&!memcmp(&out,&before,sizeof(out)));
}
static int notify(void*ctx,char*error,size_t size){
    Cod1ActorDeleteRecord*d=cod1ActorDeletes;
    (void)error;(void)size;
    CHECK(ctx==&target&&++calls==1&&cod1EntityDeleteBusy);
    CHECK(ActorLeaseValid(&target)&&d->state==COD1_ACTOR_DELETE_NOTIFIED&&d->notified);
    CHECK(d->receipt.transaction&&ActorRefEqual(&d->receipt.entity,&request.entity));
    CHECK(!memcmp(&d->receipt.lease,&target,sizeof(target))&&!cod1ActorPrefix.rows[0].retired);
    unreadable(&target.entity);
    if(mode==REENTER)CHECK(!invoke()&&cod1EntityDeleteCancelled);
    if(mode==STALE_TIME)++level.time;
    return mode!=REJECT_NOTIFY;
}
static void place(uint32_t row,cod1ActorLease_t*l){
    cod1ActorBootstrapRow_t*b=&cod1ActorPrefix.rows[row];
    gentity_t*e=g_entities+MAX_CLIENTS+10+row;
    int slot=(int)(e-g_entities);
    GscEntityRef ref;
    e->s.number=slot;e->inuse=qtrue;e->r.svFlags=SVF_NOCLIENT;e->r.linked=qtrue;
    cod1EntityGeneration[slot]=4+row;
    CHECK(G_Cod1EntityCapture(e,&ref)&&ActorReserve(&ref,l,0,NULL,0));
    cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    a->alive=1;a->dataInitialized=1;a->nativeDataInitialized=1;a->spatial.linked=1;
    b->entity=ref;b->lease=*l;b->accounted=1;b->startupConsumed=1;
    b->stage=COD1_ACTOR_ENTRY_ENTERED;b->entryStatus=GSC_ENTITY_ENTRY_RETURNED;
    CHECK(ActorLeaseValid(l)&&!EntityDeleteEligible(&ref)&&DeleteTransactionTopology(&ref,l));
}
static void checkPeer(void){
    CHECK(ActorLeaseValid(&peer));
    CHECK(!memcmp(&peerEntity,g_entities+peer.entity.slot,sizeof(peerEntity)));
    CHECK(!memcmp(&peerActor,cod1Actors+peer.actorIndex,sizeof(peerActor)));
    CHECK(!memcmp(&peerSentient,cod1Sentients+peer.sentientIndex,sizeof(peerSentient)));
    CHECK(!memcmp(&peerRow,&cod1ActorPrefix.rows[1],sizeof(peerRow)));
    CHECK(!memcmp(&peerDelete,cod1ActorDeletes+1,sizeof(peerDelete)));
    CHECK(!cod1DeleteAttempts[peer.entity.slot].attempted);
}
static void setup(int scenario){
    unsigned i;
    CHECK(!cod1EntityDeleteBusy);
    DeleteTransactionOwnerReset();
    memset(g_entities,0,sizeof(g_entities));memset(cod1Actors,0,sizeof(cod1Actors));
    memset(cod1Sentients,0,sizeof(cod1Sentients));memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
    memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));memset(cod1DeleteAttempts,0,sizeof(cod1DeleteAttempts));
    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    for(i=0;i<COD1_ACTOR_CAPACITY;i++)cod1Actors[i].activation=-1;
    for(i=0;i<COD1_SENTIENT_CAPACITY;i++)cod1Sentients[i].activation=-1;
    cod1ActorCounter=cod1SentientCounter=-1;
    level.time=2200;level.num_entities=MAX_CLIENTS+12;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityActive=cod1EntityReady=1;cod1EntityEpoch++;cod1EntityDeleteCancelled=0;
    calls=unlinks=retires=freePhases=observedCommit=0;mode=scenario;
    cod1ActorPrefix.epoch=cod1EntityEpoch;cod1ActorPrefix.receipt=55;
    cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.sealed=1;
    cod1ActorPrefix.selected=cod1ActorPrefix.runComplete=cod1ActorPrepassRecords.complete=1;
    cod1ActorPrefix.accountedRows=cod1ActorPrefix.returnedRows=cod1ActorPrefix.placedRows=2;
    place(0,&target);place(1,&peer);
    peerEntity=g_entities[peer.entity.slot];peerActor=cod1Actors[peer.actorIndex];
    peerSentient=cod1Sentients[peer.sentientIndex];peerRow=cod1ActorPrefix.rows[1];peerDelete=cod1ActorDeletes[1];
    gscTestCarbineActors.map_certificate.current=cert;gscTestCarbineActors.map_certificate.receipt=55;
    request.entity=target.entity;request.now_ms=level.time-950;
    api.context=&target;api.current=current;api.notify_death=notify;
    CHECK(Cod1ActorPrefixCoverage(cod1EntityEpoch));
    CHECK(G_Cod1EntitySelectActorDeleteOwner(cod1EntityEpoch,&deleteOwner));
    unreadable(&target.entity);
}
static void failure(int which){
    uint64_t serial;
    setup(which);
    CHECK(!invoke()&&!cod1EntityDeleteBusy);
    serial=cod1ActorDeletes[0].receipt.transaction;
    CHECK(calls==1&&serial&&cod1ActorDeletes[0].notified);
    CHECK(cod1ActorDeletes[0].state==COD1_ACTOR_DELETE_FAILED&&!cod1ActorPrefix.rows[0].retired);
    CHECK(!G_Cod1ActorBootstrapDeleteCommit(&cod1ActorDeletes[0].receipt));
    CHECK(!cod1DeleteAttempts[target.entity.slot].retired&&!observedCommit&&!retires);
    CHECK(unlinks==(which==REFUSE_FREE)&&ActorLeaseValid(&target));
    CHECK(g_entities[target.entity.slot].r.linked==(which!=REFUSE_FREE));
    unreadable(&target.entity);
    mode=SUCCESS;
    CHECK(!invoke()&&calls==1&&cod1ActorDeletes[0].receipt.transaction==serial);
    checkPeer();
    printf("failure=%d notifications=%d unlinks=%d live=1 failed=1 no_replay=1\n",which,calls,unlinks);
}
/* Run the same real delete transaction with a second living Actor that
 * depends on the retiring allocation. Check every byte of the survivor
 * against the expected result, including row tails and unrelated planes. */
static void dependentPeers(void) {
    unsigned scenario, i, commits = 0, rejected = 0;
    for (scenario = 0; scenario < 512; ++scenario) {
        cod1ActorRecord_t *actor;
        cod1SentientRecord_t *from, *to;
        GscEntityRef stale;
        cod1ActorDeleteReceipt_t proof;
        const int enemy = (scenario & 16) != 0;
        const int preferred = (scenario & 32) != 0;
        const int ally = (scenario & 64) != 0;
        const int later = (scenario & 128) != 0;
        const int exhausted = (scenario & 256) != 0;
        setup(SUCCESS);
        actor = cod1Actors + peer.actorIndex;
        from = cod1Sentients + target.sentientIndex;
        to = cod1Sentients + peer.sentientIndex;
        stale = target.entity;
        ++stale.generation;
        actor->scriptedController.actorSerial = peer.serial;
        actor->scriptedController.revision = exhausted ? UINT64_MAX - 1 : 7;
        actor->scriptedController.timer34 = later ? level.time + 700 : level.time;
        actor->favoriteEnemy10f8 = preferred ? target.entity : stale;
        to->defaults.team = ally ? 2 : 1;
        from->defaults.team = 2;
        from->enemy = peer.entity;
        to->nativeAttackers3c = 2;
        to->enemy = enemy ? target.entity : stale;
        from->nativeAttackers3c = enemy ? 1 : 0;
        to->nativeEnemyDeadline38 = 9999;
        to->rawGoal.entityGoal = target.entity;
        from->rawGoal.entityGoal = peer.entity;
        memset(&actor->observations.row[target.sentientIndex], 0x4e,
               sizeof(actor->observations.row[target.sentientIndex]));
        actor->observationTargets[target.sentientIndex].owner = target.entity;
        actor->observationTargets[target.sentientIndex].serial = target.serial;
        for (i = 0; i < 4; ++i) {
            Cod1ActorSuppressionPlane *p = actor->suppressionPlanes + i;
            p->source = target.entity;
            if (!(scenario & (1u << i))) {
                if (i == 0) ++p->source.epoch;
                else if (i == 1) ++p->source.slot;
                else ++p->source.generation;
            }
            p->since = (i & 1) ? 0 : 7 + i;
            p->friendly = 1;
            p->normal[0] = 3.0f + i;
            p->normal[1] = -9.0f;
            p->limit = 3.5f;
        }
        peerActor = *actor;
        peerSentient = *to;
        checkPeer();
        CHECK(invoke() && calls == 1 && unlinks == 1 && freePhases == 4 && retires == 1);
        CHECK(GscTestReadPlacedRetirement(&target.entity, &proof));
        --peerSentient.nativeAttackers3c;
        if (ally) peerSentient.rawGoal.entityGoal = peer.entity;
        else memset(&peerSentient.rawGoal.entityGoal, 0, sizeof(GscEntityRef));
        if (preferred) memset(&peerActor.favoriteEnemy10f8, 0, sizeof(GscEntityRef));
        if (enemy) {
            memset(&peerSentient.enemy, 0, sizeof(GscEntityRef));
            peerSentient.nativeEnemyDeadline38 = 0;
            if (ally && !later) {
                if (exhausted) peerActor.scriptedController.invalid = 1;
                else {
                    peerActor.scriptedController.timer34 = level.time + 500;
                    ++peerActor.scriptedController.revision;
                }
            }
        }
        peerActor.observations.row[target.sentientIndex].word[0] = 0;
        memset(peerActor.observationTargets + target.sentientIndex, 0, sizeof(Cod1ObservationTarget));
        for (i = 0; i < 4; ++i) if (scenario & (1u << i)) {
            Cod1ActorSuppressionPlane *p = peerActor.suppressionPlanes + i;
            p->since = 0;
            memset(&p->source, 0, sizeof(p->source));
            p->friendly = 0;
        }
        checkPeer();
        CHECK(!invoke() && calls == 1 && unlinks == 1);
        checkPeer();
        ++commits;
    }
    for (scenario = REJECT_NOTIFY; scenario <= STALE_TIME; ++scenario) {
        cod1ActorRecord_t *actor;
        cod1SentientRecord_t *sentient;
        setup(scenario);
        actor = cod1Actors + peer.actorIndex;
        sentient = cod1Sentients + peer.sentientIndex;
        actor->favoriteEnemy10f8 = target.entity;
        actor->suppressionPlanes[2].source = target.entity;
        actor->suppressionPlanes[2].since = 27;
        sentient->enemy = target.entity;
        sentient->nativeEnemyDeadline38 = 9981;
        peerActor = *actor;
        peerSentient = *sentient;
        CHECK(!invoke() && !retires && ActorLeaseValid(&target));
        checkPeer();
        ++rejected;
    }
    CHECK(commits == 512 && rejected == 4);
    printf("D04 dependent=%u rejected=%u masks=16 expired=1 preserved_geometry=1\n", commits, rejected);
}
/* Run the ordinary path through both real free functions. The controlled
 * unlink has the entity-side postcondition of SV_UnlinkEntity. An owner
 * change at any callback must invalidate the transaction. */
static int triggerCurrent(void*ctx){
    gentity_t*e=g_entities+target.entity.slot;
    CHECK(ctx==&target&&cod1EntityDeleteBusy);
    if(!e->inuse){
        CHECK(freePhases==4&&cod1DeleteAttempts[target.entity.slot].retired);
        ++observedCommit;
    }else if(unlinks){
        ++triggerGuards;
        CHECK(!EntityTriggerOriginEligible(e)&&!EntityDeleteEligible(&target.entity));
        if(triggerFault==TG_MUTATE_CURRENT&&triggerGuards==1)e->s.time++;
        if(triggerFault==TG_REENTER&&triggerGuards==1)CHECK(!invoke()&&cod1EntityDeleteCancelled);
        if(triggerFault==TG_CHANGE_OWNER&&triggerGuards==2)++cod1EntityGeneration[target.entity.slot];
        if(triggerFault==TG_CHILD_LATE&&triggerGuards==2)g_entities[peer.entity.slot].tagParent=e;
        if(triggerFault==TG_LAST_GUARD&&triggerGuards==2)return 0;
    }
    return 1;
}
static int triggerDeath(void*ctx,char*err,size_t cap){
    gentity_t*e=g_entities+target.entity.slot;
    (void)err;(void)cap;
    CHECK(ctx==&target&&++calls==1&&!unlinks&&cod1EntityDeleteBusy);
    CHECK(EntityTriggerOriginEligible(e)&&EntityDeleteEligible(&target.entity));
    CHECK(cod1DeleteAttempts[target.entity.slot].notified);
    if(triggerFault==TG_DEATH_MUTATION)e->r.linked=qfalse;
    return triggerFault!=TG_NO_DEATH;
}
static void triggerDelete(int use,int fault){
    gentity_t*e;
    GscEntityRef ref;
    uint32_t slot=MAX_CLIENTS+4;
    int success;
    setup(SUCCESS);
    triggerMode=1;triggerFault=fault;triggerGuards=0;
    e=g_entities+slot;
    e->inuse=qtrue;e->s.number=(int)slot;cod1EntityGeneration[slot]=18;
    e->classname=use?"trigger_use":"trigger_multiple";
    e->model="*9";e->s.modelindex=9;e->s.eType=ET_INVISIBLE;
    e->r.linked=e->r.bmodel=qtrue;e->r.contents=CONTENTS_TRIGGER;e->r.svFlags=SVF_NOCLIENT;
    if(use)e->use=G_Cod1TriggerUse;else e->touch=G_Cod1TriggerMultipleTouch;
    CHECK(G_Cod1EntityCapture(e,&ref)&&EntityDeleteEligible(&ref));
    target.entity=request.entity=ref;api.current=triggerCurrent;api.notify_death=triggerDeath;
    switch(fault){
    case TG_NOT_LINKED:e->r.linked=qfalse;break;
    case TG_BAD_INLINE:e->s.modelindex=8;break;
    case TG_PROTECTED:e->neverFree=qtrue;break;
    case TG_FLAGS:e->spawnflags=24;break;
    case TG_CHILD:g_entities[peer.entity.slot].tagParent=e;break;
    case TG_WRONG_ACTION:if(use)e->use=NULL;else e->touch=NULL;break;
    case TG_STALE:++request.entity.generation;break;
    }
    success=invoke();
    CHECK(!cod1EntityDeleteBusy&&!cod1DeleteFreeFence.active&&!retires);
    if(success!=(fault==TG_NORMAL))
        fprintf(stderr,"trigger use=%d fault=%d success=%d death=%d unlinks=%d linked=%d inuse=%d guards=%d phases=%d\n",
            use,fault,success,calls,unlinks,(int)e->r.linked,(int)e->inuse,triggerGuards,freePhases);
    CHECK(success==(fault==TG_NORMAL));
    if(success){
        CHECK(calls==1&&unlinks==1&&freePhases==4&&triggerGuards==2&&observedCommit==1);
        CHECK(G_Cod1EntityDeleteRetiredIdentity(&ref,NULL)&&!G_Cod1EntitySameAllocation(&ref));
        CHECK(!invoke()&&!e->inuse);
        e->s.number=(int)slot;e->inuse=qtrue;++cod1EntityGeneration[slot];
        CHECK(!invoke()&&e->inuse&&calls==1&&unlinks==1);
    }else{
        CHECK(e->inuse&&!observedCommit&&!cod1DeleteAttempts[slot].retired);
        CHECK(calls==(fault>=TG_NO_DEATH)&&unlinks==(fault>=TG_NO_UNLINK));
        CHECK(!invoke()&&calls<=1&&unlinks<=1);
    }
    if(fault==TG_CHILD||fault==TG_CHILD_LATE)g_entities[peer.entity.slot].tagParent=NULL;
    checkPeer();
    triggerMode=0;
}
static void triggerDeletes(void){
    int use,fault;
    for(use=0;use<2;use++)for(fault=0;fault<TG_COUNT;fault++)triggerDelete(use,fault);
    printf("R204 triggers=2 rejected=%d real_free=1 post_unlink_guards=2\n",2*(TG_COUNT-1));
}
int main(void){
    cod1ActorDeleteReceipt_t proof;
    GscEntityRef old;
    CHECK(sizeof(void*)==4);
    triggerDeletes();
    dependentPeers();
    failure(REJECT_NOTIFY);failure(REENTER);failure(REFUSE_FREE);failure(STALE_TIME);
    setup(SUCCESS);
    ++request.entity.generation;CHECK(!invoke());request.entity=target.entity;
    ++request.entity.epoch;CHECK(!invoke());request.entity=target.entity;
    CHECK(!calls&&!unlinks&&cod1ActorDeletes[0].state==COD1_ACTOR_DELETE_LIVE);
    checkPeer();
    CHECK(invoke()&&calls==1&&unlinks==1&&retires==1&&freePhases==4&&observedCommit==1);
    CHECK(!cod1EntityDeleteBusy&&!G_Cod1EntitySameAllocation(&target.entity));
    CHECK(!ActorLeaseValid(&target)&&cod1Actors[target.actorIndex].activation<0);
    CHECK(cod1Sentients[target.sentientIndex].activation<0);
    CHECK(!g_entities[target.entity.slot].inuse&&g_entities[target.entity.slot].freetime==level.time);
    CHECK(G_Cod1EntityDeleteRetiredIdentity(&target.entity,&target));
    CHECK(Cod1ActorPrefixCoverage(cod1EntityEpoch)&&Cod1ActorDeleteAuthorized(0));
    CHECK(GscTestReadPlacedRetirement(&target.entity,&proof)&&proof.transaction);
    CHECK(!memcmp(&proof,&cod1ActorDeletes[0].receipt,sizeof(proof)));
    CHECK(!G_Cod1ActorBootstrapDeleteCommit(&proof)&&!invoke()&&calls==1&&unlinks==1);
    old=target.entity;++old.epoch;unreadable(&old);
    old=target.entity;++old.generation;unreadable(&old);
    gscTestCarbineActors.map_certificate.receipt++;unreadable(&target.entity);
    gscTestCarbineActors.map_certificate.receipt--;
    ++cod1EntityGeneration[target.entity.slot];unreadable(&target.entity);
    {
        gentity_t*e=g_entities+target.entity.slot;
        GscEntityRef replacement;
        cod1ActorLease_t next;
        memset(e,0,sizeof(*e));e->s.number=(int)target.entity.slot;e->inuse=qtrue;e->r.svFlags=SVF_NOCLIENT;
        CHECK(G_Cod1EntityCapture(e,&replacement)&&replacement.generation!=target.entity.generation);
        CHECK(ActorReserve(&replacement,&next,0,NULL,0)&&next.serial!=target.serial);
        CHECK(!invoke()&&calls==1&&unlinks==1&&Cod1ActorDeleteAuthorized(0));
        unreadable(&target.entity);
        unreadable(&replacement);
        CHECK(ActorLeaseValid(&next)&&!ActorLeaseValid(&target));
    }
    checkPeer();
    puts("success x86=1 real_free=1 real_commit=1 stale_epoch_generation=refused peer=unchanged");
    return 0;
}

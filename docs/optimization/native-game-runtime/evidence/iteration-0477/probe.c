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
#include "registry.inc"
#include "g_cod1_body_animation.h"
static unsigned callbacks;
static C1BodyMove request;
static cod1ActorLease_t lease;
static int scenario;
static void resources(void){
    unsigned i;
    cod1GenericDefinitions[0].children=C1GA_COUNT-1;
    cod1GenericEpoch=77;cod1GenericReceipt=82;cod1NativeAnimEnabled=1;
    assert(C1AGO14_Prepare(&cod1GenericSourceOrder,cod1GenericDefinitions,C1GA_COUNT,77,82));
    for(i=0;i<C1GA_COUNT;i++){
        cod1GenericTopology.first[i]=(unsigned)cod1GenericSourceOrder.first[i];
        cod1GenericTopology.next[i]=(unsigned)cod1GenericSourceOrder.next[i];
        cod1GenericTopology.order[i]=cod1GenericSourceOrder.order[i];
    }
    cod1GenericTopology.count=C1GA_COUNT;
}
static void seed(unsigned gen){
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
    assert(!r->used && ActorGenericFresh(r,&lease,90,95,level.time));
    r->nodes[0].currentWeight=r->nodes[0].goalWeight=1;
    r->nodes[0].phase=.25f;r->nodes[0].oldPhase=.125f;
    r->nodes[0].cycle=4;
    r->nodes[1]=r->nodes[0];r->nodes[1].oldPhase=.0625f;
    r->notify->flags[1].token=27;r->notify->generation[1]=61;
    r->names[0].ordinal=1;strcpy(r->names[0].text,"marker");r->notify->nameCount=1;
    assert(ActorXAnimAcquire(r)==o && o->tree.live==2 && o->commandBaseValid && o->closureBaseValid);
    assert(C1XAnimPublish(&o->tree));
    assert(C1XAnimGet(&o->tree,1)->client.phase==.0625f);
    memset(&request,0,sizeof request);
    request.lease=lease;request.runtime=90;request.catalog=95;
    request.receipt=82;request.topology=101;request.identity=o->identity;
    request.tick=level.time;request.slot=1;request.generation=bodyAnimation[1].generation;
}
static int current(void *ctx){
    assert(ctx==&request);callbacks++;
    switch(scenario){
    case 1:return 0;
    case 2:cod1EntityGeneration[144]++;break;
    case 3:cod1Actors[0].serial++;break;
    case 4:cod1GenericReceipt++;break;
    case 5:cod1GenericActors[0].revision++;break;
    case 6:cod1ActorXAnim[0].tree.revision++;break;
    case 7:cod1Actors[0].dobj.summary.topologySerial++;break;
    case 8:level.time+=50;break;
    case 9:request.slot++;break;
    case 10:assert(!BodyMoveAnimation(&request,current,ctx));break;
    case 11:cod1GenericOperation.cancelled=1;break;
    case 12:cod1ActorReserve.owner=cod1ActorXAnim;break;
    case 13:ActorGenericRetire(0,&lease.entity);ActorClonePoolClear();break;
    case 14:cod1GenericSourceOrder.ready=0;break;
    case 15:cod1GenericActors[0].notify->ownerIdentity++;break;
    case 16:assert(!BodyDropAnimation(1,1,lease.entity));break;
    case 17:bodyAnimation[1].generation++;break;
    }
    return 1;
}
int main(void){
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *o=cod1ActorXAnim;
    C1BodyAnimation *b=bodyAnimation+1;
    unsigned i;
    _set_error_mode(_OUT_TO_STDERR);
    resources();
    for(scenario=1;scenario<=17;scenario++){
        seed(scenario);
        assert(!BodyMoveAnimation(&request,current,&request));
        assert(!bodyMoving && !b->entity.epoch && !b->dense.nodes && !b->sparse.tree.slots);
        assert((scenario==13)==!r->used);
        cod1GenericReceipt=82;cod1GenericSourceOrder.ready=1;
        cod1GenericOperation.cancelled=0;ActorReserveClear();
        ActorGenericRetire(0,&lease.entity);
    }
    assert(callbacks==17);
    scenario=0;
    for(i=0;i<2;i++){
        c1XAnimHandle_t old;
        c1XAnimTxn_t tx;
        c1XAnimRow_t *rows;
        uint16_t *slots;
        c1atl14Node_t *nodes;
        C1GANotifyState *notify;
        C1GANameEntry *names;
        GscEntityRef original;
        uint64_t before;
        int n;
        seed(20+i*2);
        original=lease.entity;
        before=b->generation;
        old=C1XAnimHandle(&o->tree,1);assert(C1XAnimResolve(&o->tree,old));
        assert(C1XAnimStart(&tx,&o->tree) && C1XAnimEdit(&tx,1));
        nodes=r->nodes;notify=r->notify;names=r->names;rows=o->tree.rows;slots=o->tree.slots;
        n=retired;
        assert(BodyMoveAnimation(&request,current,&request));
        assert(retired==n+2 && !r->used && !o->tree.slots && !o->tree.rows);
        ActorGenericRetire(0,&original);assert(retired==n+2);
        assert(b->generation==before+1 && ActorRefEqual(&b->entity,&original));
        assert(b->dense.nodes==nodes && b->dense.notify==notify && b->dense.names==names);
        assert(b->sparse.tree.rows==rows && b->sparse.tree.slots==slots);
        assert(!C1XAnimResolve(&o->tree,old));
        assert(!C1XAnimResolve(&b->sparse.tree,old));
        assert(!C1XAnimCommit(&tx));C1XAnimDiscard(&tx);
        assert(C1XAnimGet(&b->sparse.tree,1)->client.phase==.0625f);
        assert(C1XAnimGet(&b->sparse.tree,1)->server.phase==.25f);
        assert(C1XAnimGet(&b->sparse.tree,1)->registrationGeneration==61);
        assert(!strcmp(names[0].text,"marker"));
        /* Recycle the old source address while the previous storage is held. */
        seed(21+i*2);
        assert(!C1XAnimResolve(&o->tree,old));
        assert(!BodyMoveAnimation(&request,current,&request));
        assert(!BodyDropAnimation(1,before,original));
        assert(!BodyDropAnimation(1,b->generation,lease.entity));
        assert(BodyDropAnimation(1,b->generation,original));
        assert(!BodyDropAnimation(1,b->generation,original));
        assert(C1XAnimGet(&o->tree,1)->registrationGeneration==61);
        ActorGenericRetire(0,&lease.entity);
    }
    ActorClonePoolClear();assert(callbacks==19);
    printf("PASS transferred=2 cancelled=17 reused=2 stale_handles=2 headers=%u\n",
        (unsigned)(sizeof(C1GARecord)+sizeof(C1ActorXAnim)));
    return 0;
}

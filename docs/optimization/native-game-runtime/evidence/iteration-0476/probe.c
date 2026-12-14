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
static struct {int busy,cancelled;} cod1GenericOperation;
static int retired;
static void ActorFaceFrameRetire(unsigned i,const GscEntityRef *q){assert(i==0 && q->slot==144);retired++;}
static void ActorFaceBonesRetire(unsigned i){assert(!i);retired++;}
static void ActorReserveRetire(unsigned i){assert(!i);retired++;}
#include "registry.inc"
#include "g_cod1_body_pool.h"
void PrepareServer(cod1SpatialActorKey_t key);
void CheckReplacement(cod1SpatialActorKey_t key);
void CheckServer(unsigned slot,int released);
int SV_Cod1DObjFree(const cod1DObjFree_t *);
static cod1ActorLease_t lease;
static int scenario,requests;
int trap_Cod1DObjFree(const cod1DObjFree_t *q){
    int status;
    cod1DObjFree_t stale=*q;
    assert(cod1Actors[0].dobj.busy==2 && ++requests==1);
    assert(!ActorDObjFreeLease(&lease,NULL,0));
    stale.key.generation++;
    assert(SV_Cod1DObjFree(&stale)==COD1_DOBJ_STALE);
    CheckServer(144,0);
    status=SV_Cod1DObjFree(q);
    assert(status==COD1_DOBJ_OK);
    if(scenario==2){
        ++cod1EntityGeneration[144];
        cod1Actors[0].serial++;
        cod1Actors[0].dobj.busy=0;
        cod1Actors[0].dobj.summary.topologySerial=999;
    }
    return status;
}
static void lifecycle(void){
    cod1ActorRecord_t *a=cod1Actors;
    cod1SentientRecord_t *s=cod1Sentients;
    GscEntityRef ref={77,144,3};
    int ok;
    requests=0;
    level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityEpoch=ref.epoch;cod1EntityActive=1;cod1EntityGeneration[144]=3;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    memset(a,0,sizeof *a);memset(s,0,sizeof *s);
    lease.entity=a->owner=s->owner=ref;lease.serial=a->serial=s->serial=42;
    cod1ActorByEntity[144]=cod1SentientByEntity[144]=1;
    lease.kind=s->kind=COD1_ACTOR_LEASE_ACTOR;
    a->dobj.present=a->nativeDataInitialized=a->spatial.linked=1;
    a->dobj.summary.topologySerial=101;
    assert(!a->alive && G_Cod1ActorLeaseCurrent(&lease) && !G_Cod1ActorLinkedAndAlive(&lease));
    PrepareServer(ActorSpatialKey(&lease));
    if(scenario==1){
        CheckReplacement(ActorSpatialKey(&lease));
        a->dobj.summary.topologySerial=102;
    }
    a->modelBusy=1;
    assert(!ActorDObjFreeLease(&lease,NULL,0) && !requests);
    a->modelBusy=0;
    ok=ActorDObjFreeLease(&lease,NULL,0);
    assert(requests==1 && ok==(scenario!=2));
    if(scenario==2){
        assert(a->dobj.present && a->dobj.summary.topologySerial==999 && !G_Cod1ActorLeaseCurrent(&lease));
    }else{
        assert(!a->dobj.present && !a->dobj.busy && G_Cod1ActorLeaseCurrent(&lease));
        assert(ActorDObjFreeLease(&lease,NULL,0) && requests==1);
    }
    CheckServer(144,1);
}
static void generic(void){
    static c1agt14Definition_t defs[1];
    static c1agf14Topology_t topology;
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *o=cod1ActorXAnim;
    GscEntityRef stale=lease.entity;
    c1atl14Node_t *owned;
    ++stale.generation;
    topology.count=1;
    assert(ActorGenericAllocateBlock45(r,1));
    owned=r->nodes;r->used=1;r->lease=lease;
    assert(C1XAnimInit(&o->tree,defs,&topology));
    o->lease=lease;o->identity=57;
    cod1GenericOperation.busy=1;
    ActorGenericRetire(0,&stale);
    assert(r->used && r->nodes==owned && o->tree.slots && !retired);
    ActorGenericRetire(0,&lease.entity);
    assert(!r->nodes && !r->used && !o->tree.slots && !o->identity);
    assert(actorClonePool[0].nodes==owned && retired==3 && cod1GenericOperation.cancelled);
    ActorClonePoolClear();
}
static unsigned word(void){unsigned v;assert(scanf("%u",&v)==1);return v;}
static void readPosition(float *p){
    int j;
    for(j=0;j<3;j++){unsigned u=word();memcpy(p+j,&u,4);}
}
int main(void){
    unsigned n=word(),j,k,total=0,evict=0;
    GscEntityRef incoming={77,144,3};
    for(j=0;j<n;j++){
        C1BodyEntry rows[64]={0};
        C1BodyChoice choice;
        float player[3];
        unsigned cap=word(),idx,count,bank,tree,slot;
        assert(cap && cap<=64);
        readPosition(player);
        idx=word();count=word();bank=word();tree=word();slot=word();
        for(k=0;k<cap;k++){
            unsigned empty=word(),u;
            rows[k].tree=0x34343434+k;
            if(!empty){
                GscEntityRef old={77,40+k,31+k};
                rows[k].entity=old;
            }
            readPosition(rows[k].position);u=word();
            if(k<count){
                float d;
                assert(C1BodyDistance(player,rows[k].position,&d) && !memcmp(&u,&d,4));
                total++;
            }
        }
        assert(!C1BodyChoose(rows,65,player,incoming,tree,&choice));
        assert(C1BodyChoose(rows,cap,player,incoming,0x12121212,&choice));
        assert(choice.index==idx && choice.bankTree==bank);
        assert(choice.incoming.slot==slot && choice.incomingTree==tree);
        if(count==cap){
            assert(choice.previous.slot==40+idx && choice.previous.generation==31+idx);
            assert(!C1BodyChoiceMatchesVacancy(&choice,rows,cap,incoming,tree));
            memset(&rows[idx].entity,0,sizeof rows[idx].entity);
            evict++;
        }
        assert(C1BodyChoiceMatchesVacancy(&choice,rows,cap,incoming,tree));
        incoming.generation++;
        assert(!C1BodyChoiceMatchesVacancy(&choice,rows,cap,incoming,tree));
        incoming.generation--;
        rows[idx].tree++;
        assert(!C1BodyChoiceMatchesVacancy(&choice,rows,cap,incoming,tree));
    }
    assert(getchar()=='\n' && getchar()==EOF);
    for(scenario=0;scenario<3;scenario++){lifecycle();if(!scenario)generic();}
    printf("PASS cases=%u distances=%u evictions=%u transfers=3 replacements=1 actor_denials=6 generic_retire=1\n",n,total,evict);
    return 0;
}

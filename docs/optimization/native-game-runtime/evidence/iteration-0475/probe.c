#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include "registry.inc"
#include "g_cod1_actor_conversion.h"
static unsigned word(void){unsigned v;assert(scanf("%u",&v)==1);return v;}
static GscEntityRef source={77,144,3},goal={77,0,9};
static unsigned expected[4][3][10];
static int deadline[4];
static void seed(void){
    int i;
    memset(cod1Actors,0,sizeof cod1Actors);
    memset(cod1Sentients,0,sizeof cod1Sentients);
    for(i=0;i<COD1_SENTIENT_CAPACITY;i++)cod1Sentients[i].activation=-1;
    cod1SentientCounter=-32;
    cod1Sentients[0].activation=0;
    cod1Sentients[0].owner=source;
    cod1Sentients[0].defaults.team=2;
    cod1Sentients[0].rawGoal.entityGoal=goal;
    cod1SentientByEntity[144]=1;
    for(i=1;i<=3;i++){
        cod1ActorRecord_t *a=cod1Actors+i;
        cod1SentientRecord_t *s=cod1Sentients+i;
        GscEntityRef peer={77,140+i,5};
        unsigned *v=expected[i][0];
        a->activation=s->activation=i==3?-1:0;
        a->owner=s->owner=peer;
        a->serial=s->serial=10+i;
        a->sentientIndex=s->actorIndex=i;
        s->kind=COD1_ACTOR_LEASE_ACTOR;
        s->defaults.team=i==1?2:1;
        s->rawGoal.entityGoal=source;
        a->defaults.pathWords[(0x6fc-0x374)/4]=v[0];
        a->defaults.lifeWords[(0x35c-0x26c)/4]=v[1];
        a->contacts.hit.ref=source;a->contacts.hit.actorSerial=42;
        if(v[2]){a->avoidance778.owner=source;a->avoidance778.serial=42;}
        a->observations.row[0].word[0]=v[3];a->observations.row[0].word[1]=v[4];
        deadline[i]=v[5];
        s->enemyKnown=1;
        if(v[6])s->enemy=source;
        s->nativeEnemyDeadline38=v[7];
        a->favoriteEnemy10f8=source;
    }
}
static void compare(int i,int phase){
    cod1ActorRecord_t *a=cod1Actors+i;
    cod1SentientRecord_t *s=cod1Sentients+i;
    unsigned *v=expected[i][phase];
    assert(a->defaults.pathWords[(0x6fc-0x374)/4]==v[0]);
    assert(a->defaults.lifeWords[(0x35c-0x26c)/4]==v[1]);
    assert(!!a->avoidance778.serial==v[2]);
    assert(a->observations.row[0].word[0]==v[3] && a->observations.row[0].word[1]==v[4]);
    assert(deadline[i]==v[5] && !!s->enemy.epoch==v[6] && s->nativeEnemyDeadline38==v[7]);
    assert((s->rawGoal.entityGoal.epoch?s->rawGoal.entityGoal.slot+1:0)==v[8]);
    assert(!!a->favoriteEnemy10f8.epoch==v[9]);
    assert(!!a->contacts.hit.actorSerial==(v[1]==144));
}
static void peers(void){
    unsigned i,j,k,refs;
    GscEntityRef stale=source;
    for(i=1;i<=3;i++)for(j=0;j<3;j++)for(k=0;k<10;k++)expected[i][j][k]=word();
    seed();
    ActorRetireSentient(0);
    assert(cod1Sentients[0].activation==-33 && !cod1SentientByEntity[144]);
    assert(cod1Sentients[1].enemy.slot==144 && cod1Sentients[1].nativeEnemyDeadline38==1200);
    assert(cod1Actors[1].favoriteEnemy10f8.slot==144);
    assert(ActorRefEqual(&cod1Sentients[1].rawGoal.entityGoal,&goal) && !cod1Sentients[2].rawGoal.entityGoal.epoch);
    seed();
    refs=1+expected[2][0][6];
    for(i=1;i<=3;i++){
        compare(i,0);
        assert(C1TeamExitPeer(cod1Actors+i,cod1Sentients+i,&source,17050,deadline+i,&refs)==(i!=3));
    }
    assert(!refs);
    ActorRetireSentient(0);
    stale.generation++;
    for(i=1;i<=3;i++){
        compare(i,1);
        assert(!C1ActorExitPeer(cod1Actors+i,&stale,&source,42));
        assert(!C1ActorExitPeer(cod1Actors+i,&source,&source,43));
        compare(i,1);
        assert(C1ActorExitPeer(cod1Actors+i,&source,&source,42)==(i!=3));
        compare(i,2);
    }
}
int main(void){
    unsigned n=word(),j,k,support=0;
    for(j=0;j<n;j++){
        unsigned mode=word(),flag=word(),raw[6],idx,tree;
        c1apr14State_t pose={0};
        C1ConversionPose p;
        C1BodyRow rows[3]={{1,135},{2,136},{3,137}};
        C1BodySwap swap;
        for(k=0;k<6;k++)raw[k]=word();
        memcpy(&pose.disabled,raw,sizeof raw);
        p=C1CapturePose(pose,17050,mode,flag);
        for(k=0;k<6;k++)assert(p.saved[k]==word());
        assert(p.support==word());support+=p.support;
        for(k=0;k<6;k++)assert(p.beforeSupport[k]==word());
        idx=word();tree=word();
        assert(!C1PlanBody(rows,3,144,tree,&swap));
        for(k=idx;k<3;k++)rows[k].entity=UINT32_MAX;
        rows[idx].tree=word();
        assert(!C1PlanBody(rows,3,144,rows[idx].tree,&swap));
        assert(C1PlanBody(rows,3,144,tree,&swap));
        assert(swap.index==idx && swap.actorTree==word() && swap.body.tree==word());
        assert(swap.body.entity==word() && swap.body.tree==word());
        peers();
    }
    assert(getchar()=='\n' && getchar()==EOF);
    printf("PASS cases=%u support=%u peers=%u stale=%u\n",n,support,3*n,6*n);
    return 0;
}

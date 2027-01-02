"""Compare friendly-chain lookup with 12,288 controlled GAME observations."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile
from random import Random
import struct


def cases():
    # Physical order, one slot per authored point. Heights and local rank
    # numbers are deliberately independent of the target's position.
    rng=Random(621716)
    for j in range(2048):
        q=rng.randrange(1,17);first=rng.randrange(q);near=rng.randrange(0,200*q)
        lo=rng.randrange(-17,5);hi=rng.randrange(lo,21)
        delayed=range(q)if j%7==0 else [i for i in range(q)if rng.randrange(5)==1]
        taken=range(q)if j%11==0 else [i for i in range(q)if rng.randrange(3)==0]
        yield first,near,lo,hi,taken,delayed,[(i,i-1)for i in range(q)],0
    for j in range(4096):
        q=rng.randrange(2,27);first=rng.randrange(q);near=rng.randrange(0,200*q)
        lo=rng.randrange(-8,4);hi=rng.randrange(lo,10)
        delayed=[i for i in range(q)if rng.randrange(5)==1]
        taken=[i for i in range(q)if rng.randrange(4)==0]
        rows=[(0,-1)]
        while len(rows)<q:
            depth=rows[-1][0]
            prev=[i for i,a in enumerate(rows)if a[0]==depth]
            count=rng.randrange(1,min(6,q-len(rows))+1)
            rows.extend((depth+1,k) for k in sorted(rng.choice(prev) for _ in range(count)))
        yield first,near,lo,hi,taken,delayed,rows,rng.randrange(65536)


def feed():
    data=bytearray()
    for first,near,lo,hi,taken,delay,rows,seed in cases():
        data.extend(struct.pack('<8i',len(rows),first,near,lo,hi,
                                sum(1<<i for i in taken),sum(1<<i for i in delay),seed))
        data.extend(bytes(v+1 for row in rows for v in row))
    return data

def revisit():
    rng=Random(8820717)
    for first,near,lo,hi,taken,delay,rows,seed in cases():
        previous=rng.randrange(len(rows))
        center=100*previous
        xyz=(center+rng.choice([0,5,50,64,65,66,-120,71,-20,640]),rng.choice([0,0,0,7,37]),rng.choice([0,0,0,64,65]))
        yield previous,xyz,rng.randrange(5)==1,rng.randrange(2)

def replay_data():
    data=bytearray()
    for previous,xyz,same,back in revisit():
        data.extend(struct.pack('<6i',previous,*xyz,same,back))
    return data


ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'src/game'
FIXTURE=r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "g_cod1_node_sort_data.h"
typedef struct {unsigned count;unsigned char*records;} C1DPGraphCandidate;
typedef struct {uint64_t owner;int globalUntil,valid;} Cod1CoverEntry;
static struct {int time,spawning,restarted,framenum,previousTime;} level={5000};
static unsigned char nodes[116*2048];
static Cod1CoverEntry cover[2048];
static C1DPGraphCandidate graph={8,nodes},*cod1GraphStaged=&graph;
static uint64_t G_Cod1PositionGoalGraph(uint64_t e){return e==57?9:0;}
static Cod1CoverEntry Cod1CoverRead(uint64_t receipt,unsigned index,const unsigned char*r){
    assert(receipt==9&&index<graph.count&&r==nodes+index*116);
    return cover[index];
}
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_navigation.h"
#include "g_cod1_node_follow.inc"

static uint32_t seed;
static int draws;
static int draw(void *u,int *result){
    assert(u==&seed);
    ++draws;
    seed=214013u*seed+2531011u;
    *result=(seed>>16)&32767;
    return 1;
}
static void half(unsigned char*p,int v){short h=(short)v;memcpy(p,&h,2);}
static void row(unsigned j,int group,int depth,int parent,float x,float radius){
    unsigned char*r=nodes+116*j;
    memset(r,0,116);
    half(r+0x50,group);half(r+0x52,depth);half(r+0x54,parent);
    memcpy(r+0x38,&x,4);memcpy(r+0x48,&radius,4);
    cover[j]=(Cod1CoverEntry){0,0,1};
}
static void matrix(int again){
    int k;
    FILE *f=fopen("input.bin","rb"),*o=fopen(again?"repeat.bin":"actual.bin","wb");
    FILE *orders=fopen("orders.bin","rb");
    assert(orders);
    assert(f&&o);
    for(k=0;k<6144;k++){
        int block[8],result[3];
        float values[5]={400,0,30,27,729};
        cod1FollowRequest_t q={57,9,119};
        cod1FollowResult_t choice={0};
        unsigned j;
        assert(fread(block,4,8,f)==8&&block[0]>0&&block[0]<=26);
        graph.count=block[0];
        q.anchor=block[1]+1;q.target[0]=block[2]*.5f;q.minimum=block[3];q.maximum=block[4];
        q.now=5000;q.refresh=1;seed=block[7];draws=0;
        for(j=0;j<graph.count;j++){
            int depth=fgetc(f),parent=fgetc(f);
            const float radii[3]={0,1.5f,50};
            row(j,1,depth,parent-1,100.f*j,radii[j%3]);
            if(block[5]&(1<<j))q.occupied[q.count++]=j+1;
            cover[j].globalUntil=block[6]&(1<<j)?5000:0;
        }
        if(again){
            int event[6];
            assert(fread(event,4,6,orders)==6);
            q.previous=event[0]+1;
            for(j=0;j<3;j++)q.origin[j]=(float)event[1+j];
            q.sameTick=event[4];q.back=event[5];
            values[0]=(float)event[0]*100;values[2]=0;
        }
        assert(Cod1FollowGroup(&graph,&q,draw,&seed,&choice));
        if(choice.destination)memcpy(values,choice.position,12);
        if(choice.radius){values[3]=choice.radius;values[4]=choice.square;}
        result[0]=choice.anchor;result[1]=choice.destination;result[2]=draws;
        if(again){
            int stamp=choice.kept&&q.sameTick?4900:5000;
            assert(fwrite(result,4,1,o)==1&&fwrite(&stamp,4,1,o)==1&&fwrite(result+1,4,2,o)==2);
        }else assert(fwrite(result,4,3,o)==3);
        assert(fwrite(values,4,5,o)==5);
    }
    assert(fgetc(f)==EOF);assert(!again||fgetc(orders)==EOF);fclose(orders);
    assert(!fclose(f)&&!fclose(o));
}
static void boundaries(void){
    cod1FollowRequest_t q={57,9,119};
    cod1FollowResult_t v,copy;
    unsigned i;
    graph.count=2048;
    for(i=0;i<2048;i++)row(i,2,i+1,i-1,(float)i,2);
    q.anchor=1;q.minimum=10;q.maximum=2300;q.now=5000;
    assert(G_Cod1FollowSelect(&q,&v)&&v.anchor==1&&v.destination==2048&&v.radius==4);
    graph.count=5;
    row(0,3,1,-1,50,0);
    row(1,2,1,-1,20,0);row(2,2,2,1,30,0);row(3,2,3,2,40,0);
    row(4,1,1,-1,49,0);
    q.anchor=2;q.target[0]=50;q.refresh=1;q.minimum=-2;q.maximum=-1;
    assert(G_Cod1FollowSelect(&q,&v)&&v.anchor==4&&v.destination==3);
    q.refresh=0;assert(G_Cod1FollowSelect(&q,&v)&&v.anchor==2&&v.destination==2);
    q.refresh=1;cover[2].globalUntil=5000;
    assert(G_Cod1FollowSelect(&q,&v)&&v.destination==2);
    cover[2].owner=119;assert(G_Cod1FollowSelect(&q,&v)&&v.destination==3);
    q.occupied[0]=3;q.count=1;assert(G_Cod1FollowSelect(&q,&v)&&v.destination==2);
    copy=v;
#define REFUSE(field,val) do{unsigned char prev[sizeof(field)];memcpy(prev,&field,sizeof(field));\
    field=(val);assert(!G_Cod1FollowSelect(&q,&v)&&!memcmp(&copy,&v,sizeof(v)));\
    memcpy(&field,prev,sizeof(field));}while(0)
    REFUSE(q.epoch,58);REFUSE(q.graph,10);REFUSE(q.now,4999);REFUSE(q.serial,0);
    REFUSE(q.anchor,0);REFUSE(q.anchor,6);REFUSE(q.count,37);REFUSE(q.occupied[0],6);
    REFUSE(q.target[1],NAN);REFUSE(q.minimum,1);REFUSE(q.maximum,INT_MAX);
    REFUSE(level.spawning,1);REFUSE(level.restarted,1);REFUSE(graph.count,2049);
    REFUSE(cover[1].valid,0);REFUSE(nodes[3*116+0x54],3);REFUSE(nodes[2*116+0x52],8);
#undef REFUSE
}
/* Drive the public goal owner with the same graph as the matrix. */
#define COD1_SENTIENT_CAPACITY 10
#define COD1_ACTOR_LEASE_PLAYER 1
#define COD1_ACTOR_LEASE_ACTOR 2
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity,target;int now_ms,positional;float position[3];struct {unsigned index;} node;} GscActorGoalRequest;
typedef struct {struct {float origin[3];} ps;} client_t;
typedef struct {client_t *client;struct {float currentOrigin[3];int linked;} r;} gentity_t;
typedef struct {
    GscEntityRef entity;uint64_t serial;unsigned kind,actorIndex,sentientIndex;
} cod1ActorLease_t;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
#include "g_cod1_actor_critical_core.h"
#include "../qcommon/cod1_actor_may_move14.h"
typedef struct {uint64_t epoch;unsigned index,generation;} GscNodeRef;
typedef struct {int assigned;GscNodeRef node;float position[3];uint64_t assignment;int changed;} cod1ActorGoalSnapshot_t;
typedef struct {
    uint64_t actorSerial,selectionSerial,lastSelectionFrame;
    int entered,invalid,force250,currentSource,nativeClass268,timer28,lastCategory258,requestedCategory260,criticalEnteredMs;
} cod1ActorScriptedController_t;
typedef struct {
    struct {struct {int followmin,followmax,cell0120,cell025c;} allocation;uint32_t pathWords[246],cell0774;} defaults;
    struct {struct {uint32_t word[5];} row[COD1_SENTIENT_CAPACITY];} observations;
    Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
    struct {int busy,active,model;} motion;
    int positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied;
    uint64_t positionAssignment,initialGoalAssignment,firstScriptedNodeSelection,positionRunSelection;
    struct {struct {float origin[3];} entity;} nativeData;
    struct {int linked;} spatial;
    struct {struct {uint64_t serial;} contact;uint64_t frame,goal,replacement;int kind,source,category,singleWait,timeout;} mapPath;
    cod1ActorScriptedController_t scriptedController;
    int nativeMode264;
    unsigned char rawGoalCell078f;
    unsigned sentientIndex;
    uint64_t serial;
    struct {int claimedNode40Known,claimedNode40,currentStack[4],currentTop,mounted;} turretMount;
    struct {int active,coverRoot;uint64_t receipt;GscEntityRef enemy;} combat;
    cod1ActorGoalSnapshot_t goal;
    GscEntityRef owner;
    uint64_t goalGraphReceipt,pathGraphReceipt;int alive,nativeDataInitialized,pathPlanning;
    uint32_t rawGoalCell07e4,goalObservationTail[4];int stationaryGoal;
    cod1ActorCriticalState_t critical;
} cod1ActorRecord_t;
typedef struct {
    GscEntityRef owner,enemy;
    uint64_t serial,claimGraph,chainGraph,followSerial;
    unsigned kind,node0044,observation54,followDirect,followPending,actorIndex;
    unsigned char observation58,observation59;
    uint64_t nearestGraphReceipt;
    int activation,anchorTime,followTime,enemyKnown;
    struct {unsigned team;float goalradius,goalradiusSquared,cell0020;} defaults;
    struct {GscEntityRef entityGoal;float position[3];unsigned node0040,node004c;} rawGoal;
} cod1SentientRecord_t;
static unsigned cod1SentientByEntity[COD1_SENTIENT_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[COD1_SENTIENT_CAPACITY];
static gentity_t g_entities[COD1_SENTIENT_CAPACITY];
static int cod1ActorGoalBusy,cod1ActorGoalCancelled;
static struct {int integer;} g_debugMove;
static void G_Printf(const char*fmt,...){(void)fmt;assert(0);}
static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef *a){return a->epoch==57&&a->slot<COD1_SENTIENT_CAPACITY&&a->generation==1;}
static int ActorPerceptionMemberLease(const cod1SentientRecord_t *s,cod1ActorLease_t *l){
    unsigned i=(unsigned)(s-cod1Sentients);
    *l=(cod1ActorLease_t){s->owner,s->serial,s->kind,i,i};
    return s->serial!=0&&G_Cod1EntitySameAllocation(&s->owner);
}
static int ActorGoalLease(const GscEntityRef *a,cod1ActorLease_t *l){
    return ActorPerceptionMemberLease(cod1Sentients+a->slot,l);
}
static void EntityError(char *s,size_t n,const char *msg){snprintf(s,n,"%s",msg);}
static int current(void *p){assert(cod1ActorGoalBusy);return *(int*)p;}
#define COD1_ACTOR_CAPACITY 6
static int G_Cod1NodeRetiringChain(uint64_t receipt){return receipt!=0;}
/* retire follow graph */
/* live cover binding */
#include "gsc_host/g_cod1_actor_entity_goal.inc"
static int SentientLeaseForEntity(const GscEntityRef*,cod1ActorLease_t*);
/* combat order */
static int cod1EntityReady=1,cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled;
static uint64_t cod1GraphTopologyRevision=11,cod1NodeEpoch=93;
typedef int cod1NavigationResource_t;
typedef struct {uint64_t receipt;int check;} GscMapExecutionCertificate;
enum { Cod1NodeScriptMapCurrent=3 };
static struct Header {uint64_t sessionId;} header={22},*cod1GraphPrepared=&header;
static int cod1GraphResource=47,checks,queries,released,fault;
static C1PNGraph nav;
static const C1PNGraph*Cod1RouteGraphView(void){return cod1GraphBusy?&nav:NULL;}
static int Cod1PublishedRouteOwner(uint64_t id,uint64_t graph,uint64_t revision,GscMapExecutionCertificate map){
 return id==22&&graph==9&&revision==cod1GraphTopologyRevision&&cod1GraphBusy&&!cod1GraphCancelled&&map.receipt==93;
}
static void Cod1GraphRelease(void){assert(cod1GraphBusy);cod1GraphCancelled=0;released++;}
static int Cod1GraphResourceCurrent(const int*r){
 assert(*r==47&&cod1GraphBusy);
 ++checks;
 if(fault==1&&checks==1)return 0;
 if(fault==2&&checks==2)return 0;
 if(fault==3)++cod1GraphTopologyRevision;
 if(fault==4)cod1GraphCancelled=1;
 if(fault==5)++cod1Sentients[0].serial;
 if(fault==6)++cod1Sentients[1].owner.generation;
 if(fault==7)++cod1Sentients[3].rawGoal.node004c;
 if(fault==8)++level.framenum;
 if(fault==9)g_entities[0].r.currentOrigin[1]++;
 if(fault==10)++cod1Actors[1].defaults.pathWords[10];
 if(fault==11)++cod1Sentients[1].observation54;
 if(fault==12)++cod1Sentients[1].nearestGraphReceipt;
 if(fault==13)++cod1Sentients[1].defaults.team;
 if(fault==18)++cod1Actors[1].pathGraphReceipt;
 if(fault==19)++cod1Actors[1].goal.assignment;
 if(fault==20)++cod1Actors[1].observations.row[0].word[1];
 if(fault==21)++cod1Actors[1].observationTargets[0].serial;
 if(fault==22)cod1Actors[1].motion.busy=1;
 if(fault==23)cod1Actors[1].alive=!cod1Actors[1].alive;
 if(fault==24)cod1Actors[1].critical.stack[0]=4;
 return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 cod1ActorLease_t v;
 return l->sentientIndex<COD1_SENTIENT_CAPACITY&&ActorPerceptionMemberLease(cod1Sentients+l->sentientIndex,&v)&&
  l->serial==v.serial&&l->kind==v.kind&&l->actorIndex==v.actorIndex&&ActorRefEqual(&l->entity,&v.entity);
}
static int ActorRouteSight(void*p,const float*a,const float*b,const float*c,const float*d,
                           unsigned pass,unsigned skip,unsigned mask,int*hit){
 assert(cod1GraphBusy&&pass==2047&&skip==2047&&mask==0x820011);
 *hit=0;return 1;
}
static int ActorRouteTrace(void*p,int cap,const float*a,const float*b,const float*lo,const float*hi,
                           int pass,uint32_t mask,c1mmp14Trace_t*t){
 assert(cod1GraphBusy&&cap==1&&pass==2047&&mask==0x820011);
 queries++;memset(t,0,sizeof(*t));t->world=1;t->normal[2]=1;
 t->fraction=b[2]<a[2]&&b[0]==a[0]&&b[1]==a[1]?0.f:1.f;memcpy(t->end,t->fraction?b:a,12);
 if(fault==14)return 0;
 if(fault==15)++cod1GraphTopologyRevision;
 if(fault==16)cod1GraphCancelled=1;
 return 1;
}
static int frame(void*p){return fault!=17||!checks;}
/* cached route code */

static int assign(unsigned i,int live){
    GscActorGoalRequest a={cod1Sentients[i].owner,cod1Sentients[0].owner},b=a;
    char error[128]={0};
    int ok=ActorSetEntityGoal(&a,&b,level.time,error,sizeof(error),current,&live);
    assert(!cod1ActorGoalBusy);
    return ok;
}
static void followers(void){
    cod1SentientRecord_t *s=cod1Sentients,prev[6];
    cod1ActorRecord_t *a=cod1Actors;
    unsigned i;
    client_t client={0};
    graph.count=4;
    for(i=0;i<4;i++)row(i,1,i+1,(int)i-1,10.f*i,i==2?2.f:0.f);
    for(i=0;i<6;i++){
        s[i].owner=(GscEntityRef){57,i,1};s[i].serial=22+i;
        s[i].kind=i?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
        a[i].owner=s[i].owner;a[i].serial=s[i].serial;a[i].sentientIndex=i;
        a[i].spatial.linked=g_entities[i].r.linked=1;
        s[i].defaults.team=2;s[i].defaults.goalradius=12;s[i].defaults.goalradiusSquared=144;
        s[i].rawGoal.position[0]=555;
        cod1SentientByEntity[i]=i+1;
        a[i].defaults.allocation.followmin=-3;a[i].defaults.allocation.followmax=-1;
        a[i].observations.row[0].word[0]=99;
        a[i].observations.row[0].word[4]=88;
    }
    g_entities[0].client=&client;g_entities[0].r.currentOrigin[0]=33;
    s[0].node0044=1;s[0].chainGraph=9;
    memcpy(prev,s,sizeof(prev));
    assert(!assign(1,0)&&!memcmp(prev,s,sizeof(prev)));
    a[1].observationTargets[0].serial=245;
    assert(!assign(1,1)&&!memcmp(prev,s,sizeof(prev)));
    a[1].observationTargets[0].serial=0;
    s[1].observation54=7;assert(!assign(1,1));s[1].observation54=0;
    assert(!memcmp(prev,s,sizeof(prev)));
    assert(assign(1,1)&&s[0].node0044==4&&s[0].anchorTime==5000);
    assert(s[1].followTime==5000&&s[1].chainGraph==9&&s[1].rawGoal.node004c==3);
    assert(s[1].rawGoal.position[0]==20&&s[1].defaults.goalradius==4&&s[1].defaults.goalradiusSquared==16);
    assert(a[1].rawGoalCell07e4==99&&a[1].goalObservationTail[3]==88);
    g_entities[0].r.currentOrigin[0]=0;
    s[1].chainGraph=13;assert(!assign(2,1)&&!s[2].followTime);s[1].chainGraph=9;
    assert(assign(2,1)&&s[0].node0044==4&&s[2].rawGoal.node004c==2&&s[2].defaults.goalradius==12);
    level.time++;
    assert(assign(1,1)&&s[0].anchorTime==5000&&s[1].followTime==5000&&s[1].rawGoal.node004c==3);
    assert(assign(3,1)&&s[0].node0044==1&&s[0].anchorTime==5001&&s[3].rawGoal.node004c==1);
    assert(assign(4,1)&&s[4].rawGoal.node004c==4);
    assert(assign(5,1)&&!s[5].rawGoal.node004c&&s[5].rawGoal.position[0]==555&&s[5].followTime==5001);
    assert(ActorRefEqual(&s[5].rawGoal.entityGoal,&s[0].owner));
    {
        char error[120]={0};
        unsigned old;
        s[2].rawGoal.node004c=s[3].rawGoal.node004c=s[4].rawGoal.node004c=0;
        a[1].goal.assignment=1;a[1].goalGraphReceipt=9;
        memcpy(a[1].goal.position,s[1].rawGoal.position,12);
        g_entities[0].r.currentOrigin[0]=33;g_entities[1].r.currentOrigin[0]=-200;
        a[1].defaults.allocation.followmin=0;a[1].defaults.allocation.followmax=4;
        level.time++;
        assert(ActorFollowTarget(s+1)==s);
        assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        assert(s[1].rawGoal.node004c==4&&a[1].goal.position[0]==30&&s[1].rawGoal.position[0]==30);
        assert(a[1].goal.assignment==1&&s[0].node0044==4&&s[1].followTime==level.time);
        /* A cover reservation must not consume the formation reference.
         * Use real follow allocation and graph checks in both orders. */
        s[1].enemy=s[5].owner;
        for(int claim=0;claim<2;claim++){
            s[1].rawGoal.node0040=claim?8:0;s[1].claimGraph=claim?9:0;
            assert(ActorMapCombatOrder(a+1,s+1));
#define REJECT_ORDER(x,v) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(v); \
 assert(!ActorMapCombatOrder(a+1,s+1));memcpy(&(x),b,sizeof(x));assert(ActorMapCombatOrder(a+1,s+1));}while(0)
            REJECT_ORDER(s[0].serial,500);REJECT_ORDER(s[0].defaults.team,1);
            REJECT_ORDER(s[1].enemy,s[0].owner);REJECT_ORDER(s[1].chainGraph,10);
            REJECT_ORDER(s[1].rawGoal.entityGoal.generation,5);REJECT_ORDER(s[1].rawGoal.node004c,0);
            REJECT_ORDER(s[1].defaults.team,1);REJECT_ORDER(s[1].defaults.team,3);
            REJECT_ORDER(a[1].owner.generation,0);REJECT_ORDER(a[1].goal.assignment,0);
            REJECT_ORDER(a[1].goal.assigned,1);REJECT_ORDER(a[1].goalGraphReceipt,1);
            REJECT_ORDER(a[1].goal.position[0],200);
#undef REJECT_ORDER
        }
        s[1].rawGoal.node0040=0;s[1].claimGraph=0;
        puts("PASS allied formation with and without a cover claim, 26 stale or crossed orders");
        a[1].combat.active=1;a[1].combat.receipt=9;a[1].combat.enemy=s[1].enemy;
        a[1].turretMount.claimedNode40Known=a[1].turretMount.claimedNode40=1;
        s[1].claimGraph=9;a[1].defaults.pathWords[0x380/4]=7;
        for(i=0;i<256;i++){
            unsigned point=3+(i&1);
            s[1].rawGoal.node0040=point;
            cover[point-1].owner=s[1].serial;
            ++level.time;
            assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
            assert(s[1].followTime==level.time&&s[0].anchorTime==level.time);
            assert(s[1].rawGoal.node004c==4&&s[1].rawGoal.node0040==point&&s[1].claimGraph==9);
            assert(a[1].goal.assignment==1&&a[1].goal.position[0]==30&&a[1].defaults.pathWords[0x380/4]==7);
            assert(cover[point-1].owner==s[1].serial&&ActorMapCombatOrder(a+1,s+1));
            cover[point-1].owner=0;
        }
#define BAD_REFRESH(x,v) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(v); \
 memcpy(prev,s,sizeof(prev));assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL)); \
 assert(!memcmp(prev,s,sizeof(prev))&&a[1].defaults.pathWords[0x380/4]==7);memcpy(&(x),b,sizeof(x));}while(0)
        BAD_REFRESH(a[1].combat.active,0);BAD_REFRESH(a[1].combat.receipt,10);
        BAD_REFRESH(a[1].serial,0);BAD_REFRESH(a[1].sentientIndex,6);
        BAD_REFRESH(a[1].turretMount.claimedNode40Known,0);BAD_REFRESH(a[1].turretMount.claimedNode40,0);
        BAD_REFRESH(s[1].claimGraph,0);BAD_REFRESH(s[1].claimGraph,10);
        BAD_REFRESH(s[1].enemy.generation,2);BAD_REFRESH(a[1].combat.enemy.generation,2);
        BAD_REFRESH(s[0].defaults.team,3);BAD_REFRESH(s[1].defaults.team,3);
        BAD_REFRESH(s[1].rawGoal.node004c,0);BAD_REFRESH(s[1].followSerial,0);
        s[1].enemy=s[0].owner;BAD_REFRESH(a[1].combat.enemy,s[0].owner);s[1].enemy=s[5].owner;
        /* The target is detached before this observer exits cover. */
        s[1].enemy=a[1].combat.enemy=(GscEntityRef){0};
        s[1].enemyKnown=1;
        assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        assert(s[1].rawGoal.node0040&&s[1].claimGraph==9&&ActorFollowTarget(s+1)==s);
        BAD_REFRESH(s[1].enemyKnown,0);BAD_REFRESH(s[1].enemy.generation,1);
        BAD_REFRESH(a[1].combat.enemy,s[5].owner);
        s[1].enemy=a[1].combat.enemy=s[5].owner;
        puts("PASS formation refresh on detached enemy before EXIT and three stale owners");
#undef BAD_REFRESH
        assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        s[1].rawGoal.node0040=0;s[1].claimGraph=0;a[1].turretMount.claimedNode40=0;
        ++level.time;assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        puts("PASS 256 simultaneous formation and cover refreshes, 15 refusals, claim release");
        old=s[0].anchorTime;
        ++s[0].serial;level.time++;
        assert(!ActorFollowTarget(s+1)&&!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        assert(s[0].anchorTime==old&&s[1].rawGoal.node004c==4&&a[1].goal.position[0]==30);
        --s[0].serial;a[1].goalGraphReceipt=6;
        assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
        a[1].goalGraphReceipt=9;s[1].rawGoal.entityGoal.generation++;
        assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error),frame,NULL));
    }
}

static void followTravel(void){
 C1PSNode vertices[4]={0};
 C1PSLink edges[4]={0};
 cod1SentientRecord_t*s=cod1Sentients;
 cod1ActorRecord_t*a=cod1Actors+1;
 char why[120]={0};
 graph.count=4;
 for(int i=0;i<4;i++){
  row(i,1,i+1,i-1,400.f*i,i==2?7.f:19.f);
  vertices[i].first=i;vertices[i].active=1;vertices[i].origin[0]=400.f*i;
  edges[i].distance=400;edges[i].target=i^1;
  nodes[i*116+0x20]=nodes[i*116+0x24]=1;
 }
 C1NTree*tree=C1NTreeBuild(nodes,4*116,4);
 nav=(C1PNGraph){nodes,4,tree,vertices,edges,4};
 assert(tree&&C1PNGraphMatchesSearch(&nav));
 for(int i=0;i<=22;i++){
  unsigned char saved[C1PF_BYTES];
  unsigned char*path=(unsigned char*)a->defaults.pathWords;
  memset(s,0,sizeof(cod1Sentients));memset(cod1Actors,0,sizeof(cod1Actors));
  memset(g_entities,0,sizeof(g_entities));checks=queries=released=fault=0;
  level.time=6000;level.framenum=65;level.previousTime=5950;
  for(unsigned k=0;k<6;k++){
   s[k].serial=k+22;s[k].owner=(GscEntityRef){57,k,1};
   s[k].kind=k?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
   s[k].defaults.team=2;cod1SentientByEntity[k]=k+1;
  }
  a->owner=s[1].owner;a->serial=s[1].serial;a->sentientIndex=1;
  a->alive=a->nativeDataInitialized=1;a->defaults.allocation.followmin=-3;
  a->defaults.allocation.followmax=-1;
  C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x3b0,32768);
  s[0].node0044=4;s[0].chainGraph=9;
  s[1].rawGoal.position[0]=1100;s[1].defaults.goalradius=12;s[1].defaults.goalradiusSquared=144;
  s[1].observation54=4;s[1].nearestGraphReceipt=9;
  g_entities[0].r.currentOrigin[0]=1200;
  g_entities[1].r.currentOrigin[0]=1160;
  assert(assign(1,1)&&checks==2&&!cod1GraphBusy);
  assert(s[1].rawGoal.node004c==3&&s[1].defaults.goalradius==7&&s[1].rawGoal.position[0]==800);
  a->goal.assignment=1;a->goalGraphReceipt=9;a->goal.position[0]=800;
  a->defaults.allocation.followmax=0;
  s[1].observation54=3;
  ++level.time;
  checks=queries=0;memcpy(saved,path,sizeof(saved));
  fault=i;
  if(fault){
   assert(!ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&!cod1GraphBusy);
   assert(a->goal.position[0]==800&&s[1].rawGoal.node004c==3&&s[1].followTime==6000);
   assert(s[1].defaults.goalradius==7&&s[0].anchorTime==6000);
   assert(released==(i==4||i==16));
   if(i!=10)assert(!memcmp(saved,path,sizeof(saved)));
   continue;
  }
  edges[2].blocked[2]=1;
  assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&checks==2&&!queries);
  assert(s[1].followTime==6001&&s[1].rawGoal.node004c==3&&s[1].defaults.goalradius==7);
  assert(a->goal.position[0]==800&&!memcmp(saved,path,sizeof(saved)));
  ++level.time;edges[2].blocked[2]=0;checks=0;
  assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&checks==2&&queries);
  assert(s[1].rawGoal.node004c==4&&a->goal.position[0]==1200&&s[1].defaults.goalradius==19);
  assert(s[1].defaults.goalradiusSquared==361&&a->goal.assignment==1&&!memcmp(saved,path,sizeof(saved)));
  checks=0;queries=0;
  assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&!checks&&!queries);
  ++level.time;g_entities[1].r.currentOrigin[0]=400;s[1].rawGoal.position[1]=-0.f;
  a->goal.position[1]=-0.f;
  assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&!checks&&!queries);
 }
 C1NTreeFree(tree);
 puts("PASS entity assignment and refresh through cached start, preserved blocked order, 22 failed providers or stale owners");
}

static void pending(void){
 cod1SentientRecord_t*s=cod1Sentients;
 cod1ActorRecord_t*a=cod1Actors+1;
 char why[120]={0};
 unsigned char*path=(unsigned char*)a->defaults.pathWords;
 C1PSNode vertices[4]={0};
 C1PSLink edges[4]={0};
 graph.count=4;
 memset(s,0,sizeof(cod1Sentients));memset(cod1Actors,0,sizeof(cod1Actors));
 memset(g_entities,0,sizeof(g_entities));checks=queries=released=fault=0;
 level.time=7000;level.framenum=81;level.previousTime=6950;
 for(unsigned k=0;k<6;k++){
  s[k].serial=k+22;s[k].owner=(GscEntityRef){57,k,1};
  s[k].kind=k?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
  s[k].defaults.team=2;cod1SentientByEntity[k]=k+1;
  s[k].actorIndex=k;
  if(k<4){
   row(k,1,k+1,k-1,400.f*k,k==2?7.f:19.f);
   vertices[k].first=k;vertices[k].active=1;vertices[k].origin[0]=400.f*k;
   edges[k].distance=400;edges[k].target=k^1;
   nodes[k*116+0x20]=nodes[k*116+0x24]=1;
  }
 }
 C1NTree*tree=C1NTreeBuild(nodes,4*116,4);
 nav=(C1PNGraph){nodes,4,tree,vertices,edges,4};
 assert(tree&&C1PNGraphMatchesSearch(&nav));
 a->owner=s[1].owner;a->serial=s[1].serial;a->sentientIndex=1;
 a->alive=a->nativeDataInitialized=1;a->defaults.allocation.followmin=-3;a->defaults.allocation.followmax=-1;
 C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x3b0,32768);
 s[0].node0044=4;s[0].chainGraph=9;
 s[1].rawGoal.position[0]=1100;s[1].defaults.goalradius=12;s[1].defaults.goalradiusSquared=144;
 s[1].observation54=4;s[1].nearestGraphReceipt=9;
 g_entities[0].r.currentOrigin[0]=1200;g_entities[1].r.currentOrigin[0]=1160;
 for(unsigned k=2;k<6;k++){s[k].rawGoal.node004c=k-1;s[k].chainGraph=9;}
 /* The new leader is real even when no member can yield a point. */
 assert(assign(1,1)&&s[1].followPending&&ActorFollowTarget(s+1)==s);
 assert(!s[1].rawGoal.node004c&&s[1].chainGraph==9&&s[1].followTime==7000);
 assert(s[1].rawGoal.position[0]==1100&&s[1].defaults.goalradius==12&&!checks);
 a->goal.position[0]=1100;a->goal.assignment=1;a->goalGraphReceipt=9;
 assert(ActorMapCombatOrder(a,s+1));
 s[1].followPending=0;assert(!ActorFollowTarget(s+1));s[1].followPending=1;
 ++s[0].serial;assert(!ActorFollowTarget(s+1));--s[0].serial;
 level.time+=50;
 assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&s[1].followPending);
 assert(!checks&&s[1].followTime==7050);
 /* The newly vacant point must still be physically reachable. */
 s[4].rawGoal.node004c=0;edges[3].blocked[2]=1;level.time+=50;
 assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&s[1].followPending);
 assert(s[1].followTime==7100&&checks==2&&!queries&&a->goal.position[0]==1100&&s[1].defaults.goalradius==12);
 edges[3].blocked[2]=0;level.time+=50;
 assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&!s[1].followPending);
 assert(s[1].rawGoal.node004c==3&&s[1].defaults.goalradius==7&&a->goal.position[0]==800&&a->goal.assignment==1);
 s[1].followPending=1;assert(!ActorFollowTarget(s+1));s[1].followPending=0;
 s[0].anchorTime=7000;
 assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&s[0].anchorTime==7000);
 /* Move the anchor to another chain. Its only point is taken. */
 half(nodes+3*116+0x50,2);half(nodes+3*116+0x52,1);half(nodes+3*116+0x54,-1);
 level.time+=50;
 assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL)&&s[1].followPending);
 assert(s[1].followTime==7200&&!s[1].rawGoal.node004c&&a->goal.position[0]==800&&s[1].defaults.goalradius==7);
 G_Cod1SentientGraphReleased(10);assert(ActorFollowTarget(s+1)==s);
 G_Cod1SentientGraphReleased(9);assert(!s[1].followPending&&!s[1].chainGraph&&!s[1].followTime&&!s[1].followSerial);
 assert(!ActorFollowTarget(s+1)&&!s[1].nearestGraphReceipt&&!s[1].observation54);
 C1NTreeFree(tree);
 puts("PASS exhausted chain, blocked candidate, later assignment, repeated tick, new group and retirement");
}

/* The reference observations varied the result of the nearest-point
 * provider. With no candidate the same chain still exists, but no node
 * participates in the navigation query (the index mask omits type 0). */
static void mappedCached(void);
static void replayFollow(void){
 FILE*f=fopen("cached.bin","wb");
 C1PSNode vertices[8]={0};
 C1PSLink edges[8]={0};
 cod1SentientRecord_t*s=cod1Sentients;
 cod1ActorRecord_t*a=cod1Actors+1;
 char why[120]={0};
 int searches=0;
 assert(f);
 graph.count=8;fault=0;
 for(int k=0;k<8;k++){
  row(k,1,k+1,k-1,100.f*k,k%3==0?0.f:k%3==1?1.5f:50.f);
  vertices[k].first=k;vertices[k].active=1;vertices[k].origin[0]=100.f*k;
  edges[k].distance=100;edges[k].target=k^1;
  nodes[k*116+0x20]=nodes[k*116+0x24]=1;
 }
 C1NTree*tree=C1NTreeBuild(nodes,8*116,8);
 nav=(C1PNGraph){nodes,8,tree,vertices,edges,8};
 assert(tree&&C1PNGraphMatchesSearch(&nav));
 for(int full=0;full<=1;full++)
 for(int cached=0;cached<=1;cached++)
 for(int valid=0;valid<=1;valid++)
 for(int fallback=0;fallback<=1;fallback++)
 for(int miss=0;miss<=1;miss++)
 for(int rank=1;rank<=7;rank++)
 for(int tick=0;tick<400;tick+=50){
  unsigned char*path=(unsigned char*)a->defaults.pathWords;
  memset(s,0,sizeof(cod1Sentients));memset(cod1Actors,0,sizeof(cod1Actors));memset(g_entities,0,sizeof(g_entities));
  for(unsigned k=0;k<COD1_SENTIENT_CAPACITY;k++){
   s[k].serial=k+22;s[k].owner=(GscEntityRef){57,k,1};
   s[k].kind=k?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
   s[k].defaults.team=2;cod1SentientByEntity[k]=k+1;
   if(k>=2&&full){s[k].rawGoal.node004c=k-1;s[k].chainGraph=9;}
  }
  a->owner=s[1].owner;a->serial=s[1].serial;a->sentientIndex=1;
  a->alive=a->nativeDataInitialized=1;a->defaults.allocation.followmin=-3;a->defaults.allocation.followmax=-1;
  C1PFSetFloat(path,0x3b0,32768);
  s[0].node0044=rank+1;s[0].anchorTime=4900;s[0].chainGraph=9;
  s[1].rawGoal.position[0]=183;s[1].rawGoal.position[1]=17;s[1].rawGoal.position[2]=45;
  s[1].defaults.goalradius=27;s[1].defaults.goalradiusSquared=729;
  s[1].observation54=cached?rank:0;s[1].nearestGraphReceipt=9;
  s[1].observation58=(unsigned char)valid;s[1].observation59=(unsigned char)fallback;
  g_entities[0].r.currentOrigin[0]=rank*100.f;
  g_entities[1].r.currentOrigin[0]=-600;g_entities[1].r.currentOrigin[1]=30;g_entities[1].r.currentOrigin[2]=20;
  for(int phase=0;phase<=1;phase++){
   for(unsigned k=0;k<8;k++){
    if(phase)s[2+k].rawGoal.node004c=0;
    nodes[116*k+0x24]=(!phase&&miss)?0:1;
   }
   level.time=5000+tick+50*phase;checks=queries=0;
   if(!phase){
    assert(assign(1,1));
    a->goal.assignment=1;a->goalGraphReceipt=9;
    memcpy(a->goal.position,s[1].rawGoal.position,12);
   }else assert(ActorRefreshFollowGoal(a,s+1,why,sizeof(why),frame,NULL));
   int row[13]={full,cached,valid,fallback,miss,rank,tick,phase,!!checks,
    (int)s[0].node0044-1,s[0].anchorTime,(int)s[1].rawGoal.node004c-1,s[1].followTime};
   const float radius[2]={s[1].defaults.goalradius,s[1].defaults.goalradiusSquared};
   assert(!checks||checks==2);searches+=!!checks;
   assert(!memcmp(a->goal.position,s[1].rawGoal.position,12)&&ActorFollowTarget(s+1)==s);
   assert(fwrite(row,4,13,f)==13&&fwrite(s[1].rawGoal.position,4,3,f)==3&&fwrite(radius,4,2,f)==2);
  }
 }
 assert(!fclose(f)&&searches==1120);
 mappedCached();
 C1NTreeFree(tree);
}

#include "g_cod1_actor_postinit_target.h"
typedef struct {int index;} C1AC14Node;
typedef struct {uint64_t selection;} C1MapGoalOwner;
static int swapped,replacementFault,orderMode=2;
#define ActorMapFollowCapture ActorMapGoalCapture
#define ActorMapPositionCapture ActorMapGoalCapture
#define ActorClockLease ActorGoalLease
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*o){
 o->selection=replacementFault==9?45:44;
 return orderMode;
}
static int ActorMapAvailable(void){return 1;}
static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t size){
 return p&&n==sizeof(GscActorGoalRequest);
}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 return G_Cod1EntitySameAllocation(r)&&ActorPerceptionMemberLease(cod1Sentients+r->slot,l);
}
static int ActorClaimRead(const cod1ActorLease_t*l,int now,C1AC14Node*n){
 return now==level.time&&ActorCoverBinding(cod1Actors+l->actorIndex);
}
static int ActorClaimChange(const cod1ActorLease_t*l,int now,const C1AC14Node*n){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 assert(!n&&ActorCoverBinding(a)&&s->rawGoal.node0040==s->rawGoal.node004c);
 if(replacementFault==8)return 0;
 swapped++;
 s->rawGoal.node0040=0;s->claimGraph=0;a->turretMount.claimedNode40=0;
 return 1;
}
/* mapped destination methods */
static int editCurrent(void*ctx){
 assert(cod1ActorGoalBusy);
 switch(replacementFault){
 case 1:return 0;
 case 2:cod1ActorGoalCancelled=1;break;
 case 3:++cod1Sentients[0].serial;break;
 case 4:++cod1Sentients[2].node0044;break;
 case 5:++cod1Actors[1].observations.row[0].word[2];break;
 case 6:++cod1Sentients[0].anchorTime;break;
 case 7:g_entities[0].r.currentOrigin[1]++;break;
 case 10:++cod1Sentients[3].rawGoal.node004c;break;
 case 11:++((GscActorGoalRequest*)ctx)->target.generation;break;
 case 12:cod1Actors[1].critical.stack[0]=1;break;
 }
 return 1;
}
static int mappedFor(int leader,int same,unsigned target){
 cod1ActorLease_t l;
 GscActorGoalRequest in={cod1Sentients[1].owner,cod1Sentients[target].owner},q;
 C1MapGoalOwner owner={44};
 char why[128]={0};
 in.now_ms=level.time;in.positional=leader?2:1;
 if(!leader){
  memset(&in.target,0,sizeof(in.target));
  in.position[0]=same?400.f:10.f;in.position[1]=same?0.f:20.f;in.position[2]=30.f;
 }
 q=in;
 assert(ActorGoalLease(&in.entity,&l));
 int ok=ActorMapSetDestination(&in,&q,&l,orderMode,&owner,level.time,editCurrent,&in,why,sizeof(why));
 assert(!cod1ActorGoalBusy&&!cod1ActorGoalCancelled);
 if(!ok&&!replacementFault&&!fault)fprintf(stderr,"mapped order refusal %s self=%u old=%u claim=%u ready=%d busy=%d\n",
   why,in.entity.slot,cod1Sentients[1].rawGoal.node004c,cod1Sentients[1].rawGoal.node0040,cod1EntityReady,cod1GraphBusy);
 assert(ok?!why[0]:!!why[0]);
 return ok;
}
static int mappedTarget(int leader,int same){return mappedFor(leader,same,0);}
static int mappedOrder(void){return mappedTarget(1,0);}
static void setupOrder(unsigned state,unsigned previous,int claim,unsigned count,int when,int inrange,float x){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1SentientRecord_t*s=cod1Sentients;
 const uint32_t data[5]={73,4,103,103,0x106};
 memset(cod1Actors,0,sizeof(cod1Actors));memset(s,0,sizeof(cod1Sentients));
 memset(g_entities,0,sizeof(g_entities));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
 graph.count=8;level.time=5000;level.previousTime=4950;level.framenum=83;
 a->critical.stack[0]=4;
 fault=replacementFault=swapped=0;
 for(unsigned i=0;i<8;i++)row(i,1,i+1,(int)i-1,100.f*i,i%3==0?0.f:i%3==1?1.5f:50.f);
 for(unsigned i=0;i<4;i++){
  s[i].owner=(GscEntityRef){57,i,1};s[i].serial=22+i;
  s[i].kind=i?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
  s[i].defaults.team=2;cod1SentientByEntity[i]=i+1;
 }
 a->owner=s[1].owner;a->serial=s[1].serial;a->sentientIndex=1;
 a->alive=a->nativeDataInitialized=a->placedTargetApplied=a->targetAttempted=a->positionPostinit=1;
 a->defaults.allocation.followmin=-5;a->defaults.allocation.followmax=-1;
 s[0].node0044=6;s[0].anchorTime=4900;s[0].chainGraph=9;
 s[2].node0044=7;s[2].anchorTime=4900;s[2].chainGraph=9;
 s[1].rawGoal.position[0]=400;s[1].rawGoal.position[2]=30;
 s[1].defaults.goalradius=27;s[1].defaults.goalradiusSquared=729;
 s[1].defaults.cell0020=124;s[1].enemyKnown=1;
 g_entities[0].r.currentOrigin[0]=x;
 g_entities[1].r.currentOrigin[0]=-600;g_entities[1].r.currentOrigin[1]=30;g_entities[1].r.currentOrigin[2]=20;
 memcpy(a->nativeData.entity.origin,g_entities[1].r.currentOrigin,12);
 a->goal.assignment=8;a->goal.assigned=!state;a->goalGraphReceipt=9;
 memcpy(a->goal.position,s[1].rawGoal.position,12);
 if(state){
  unsigned old=state==1?0:2;
  s[1].rawGoal.entityGoal=s[old].owner;s[1].followSerial=s[old].serial;
  s[1].rawGoal.node004c=previous;s[1].followTime=when;
  s[1].followPending=!previous;s[1].chainGraph=9;a->positionAssignment=8;
 }
 if(claim){
  s[1].claimGraph=a->combat.receipt=9;s[1].rawGoal.node0040=4;
  a->turretMount.claimedNode40Known=a->turretMount.claimedNode40=a->combat.active=1;
  cover[3]=(Cod1CoverEntry){a->serial,INT_MAX,1};
 }
 a->defaults.pathWords[0x380/4]=count|(count<<16);
 a->defaults.pathWords[0x384/4]=count?(count-1)<<16:0;
 if(count)a->pathGraphReceipt=9;
 a->defaults.cell0774=1000;a->rawGoalCell07e4=0x11223344;
 a->rawGoalCell078f=(unsigned char)inrange;
 memcpy(a->observations.row[0].word,data,sizeof(data));
}
static void mappedCached(void){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1SentientRecord_t*s=cod1Sentients+1;
 for(int miss=0;miss<2;miss++)for(int fail=0;fail<=5;fail++){
  static const int errors[]={0,1,2,7,10,20};
  setupOrder(2,4,1,7,5000,0,500);
  s->observation54=5;s->nearestGraphReceipt=9;
  C1PFSetFloat((unsigned char*)a->defaults.pathWords,0x3b0,32768);
  C1PFSetShort((unsigned char*)a->defaults.pathWords,0x38a,2047);
  for(unsigned k=0;k<8;k++){
   nodes[116*k+0x20]=1;nodes[116*k+0x24]=(unsigned char)!miss;
  }
  checks=queries=0;fault=errors[fail];
  int ok=mappedOrder();
  assert(ok==!fail&&checks&&!cod1GraphBusy);
  if(fail){
   assert(!swapped&&s->rawGoal.node004c==4&&s->rawGoal.node0040==4);
   assert(a->goal.assignment==8&&a->pathGraphReceipt==9&&s->rawGoal.entityGoal.slot==2);
   assert(a->defaults.pathWords[0x380/4]==(7|(7<<16)));
  }else{
   assert(swapped==1&&s->rawGoal.entityGoal.slot==0&&a->positionAssignment==9);
   assert(!a->defaults.pathWords[0x380/4]&&!a->pathGraphReceipt&&s->followPending==(unsigned)miss);
   assert(s->rawGoal.node004c==(miss?0:5));
   assert(s->rawGoal.position[2]==(miss?30:0));
  }
 }
 fault=0;
 puts("PASS releasing a shared point with cached route, new destination, blocked path and ten failures");
 /* A lethal order can still have a cached starting node. Do the real
  * graph trial with retired counts, retaining the outgoing combat claim. */
 for(int miss=0;miss<2;miss++)for(int fail=0;fail<7;fail++){
  static const int errors[]={0,1,7,10,20,23,24};
  setupOrder(0,0,1,7,5000,0,500);
  a->alive=0;a->turretMount.currentStack[0]=1;a->critical.stack[0]=6;
  a->mapPath.goal=a->goal.assignment;
  s->observation54=5;s->nearestGraphReceipt=9;
  C1PFSetFloat((unsigned char*)a->defaults.pathWords,0x3b0,32768);
  C1PFSetShort((unsigned char*)a->defaults.pathWords,0x38a,2047);
  for(unsigned k=0;k<8;k++){
   nodes[116*k+0x20]=1;nodes[116*k+0x24]=(unsigned char)!miss;
  }
  checks=queries=0;fault=errors[fail];
  int ok=mappedOrder();
  assert(ok==!fail&&checks&&!cod1GraphBusy);
  assert(!swapped&&s->rawGoal.node0040==4&&s->claimGraph==9);
  if(fail){
   assert(a->goal.assignment==8&&a->pathGraphReceipt==9&&!s->rawGoal.entityGoal.epoch);
   assert(a->defaults.pathWords[0x380/4]==(7|(7<<16)));
  }else{
   assert(a->mapPath.goal==9&&a->goal.assignment==9&&!a->pathGraphReceipt);
   assert(!a->alive&&a->critical.stack[0]==6&&ActorFollowTarget(s)==cod1Sentients);
   assert(!a->defaults.pathWords[0x380/4]&&s->followPending==(unsigned)miss);
  }
 }
 fault=0;
 puts("PASS cached follow trial after lethal damage, two results and twelve stale callbacks");
}
/* 739A0 and 73810 read the projected base, even between a request
 * and its consumption. Neither the physical base nor an overlay owns
 * the decision. Include the graph and both path counts in this test. */
static void dyingOrder(void){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1SentientRecord_t*s=cod1Sentients+1;
 for(int i=0;i<3;i++){
  setupOrder(0,0,1,7,5000,0,350);
  a->alive=0;a->turretMount.currentStack[0]=1;a->critical.stack[0]=6;
  a->mapPath.goal=a->goal.assignment;
  replacementFault=i==1?9:i==2?12:0;
  assert(mappedOrder()==!i);
  assert(!a->alive&&!swapped&&s->rawGoal.node0040==4&&s->claimGraph==9);
  assert(a->turretMount.currentStack[0]==1&&a->turretMount.claimedNode40);
  assert(a->mapPath.goal==a->goal.assignment);
  if(i){
   assert(a->goal.assignment==8&&a->pathGraphReceipt==9&&!s->rawGoal.entityGoal.epoch);
   assert(a->defaults.pathWords[0x380/4]==(7|(7<<16)));
  }else{
   assert(a->critical.stack[0]==6&&a->goal.assignment==9&&a->positionAssignment==9);
   assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]&&ActorFollowTarget(s)==cod1Sentients);
   assert(s->defaults.cell0020==-1.f);
  }
 }
 replacementFault=0;
}
static void baseClaims(void){
 static const int physical[]={1,2,4,5};
 static const unsigned counts[]={0,2,32};
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1SentientRecord_t*s=cod1Sentients+1;
 for(int lead=0;lead<=1;lead++){
  FILE*f=fopen(lead?"leaders.bin":"positions.bin","wb");assert(f);
  for(int base=1;base<=11;base++)for(int actual=0;actual<4;actual++)
  for(int top=0;top<=1;top++)for(int planned=0;planned<=1;planned++)
  for(int c=0;c<3;c++)for(int shared=0;shared<=1;shared++)for(int same=0;same<=1;same++){
   setupOrder(lead&&same?1:2,shared?4:3,1,counts[c],4930,1,350);
   a->critical.stack[0]=base;a->critical.stack[1]=8;a->critical.top=planned;
   a->turretMount.currentStack[0]=physical[actual];a->turretMount.currentStack[1]=8;
   a->turretMount.currentTop=top;
   assert(mappedTarget(lead,same));
   assert(swapped==(!same&&shared&&base!=1&&base!=5));
   assert(s->claimGraph==(swapped?0:9)&&a->turretMount.claimedNode40==!swapped);
   assert(a->critical.stack[0]==base&&a->critical.top==planned);
   assert(a->turretMount.currentStack[0]==physical[actual]&&a->turretMount.currentTop==top);
   const uint32_t result[]={s->rawGoal.node0040,s->rawGoal.node004c,
    a->defaults.pathWords[0x380/4],a->defaults.pathWords[0x384/4]>>16};
   assert(fwrite(result,sizeof(result),1,f)==1);
  }
  assert(!fclose(f));
 }
}
/* selected position predicates */
static void terminalTravel(void){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1SentientRecord_t*s=cod1Sentients+1;
 /* node to point, node to player, node to ally, player to ally,
  * ally to player, reissuing either leader without replacement, and
  * a new point after a previous detour has expired. */
 static const unsigned previous[]={0,0,0,1,2,1,2,0},targets[]={0,0,2,2,0,0,2,0};
 for(int src=2;src<=3;src++)for(int k=0;k<8;k++){
  const unsigned target=targets[k];
  cod1SentientRecord_t*t=cod1Sentients+target;
  cod1ActorLease_t lease;
  setupOrder(previous[k],previous[k]?3:0,0,2,4930,0,350);
  assert(ActorGoalLease(&s->owner,&lease));
  m->actorSerial=a->serial;m->selectionSerial=44;m->entered=1;m->timer28=500;
  m->lastSelectionFrame=a->mapPath.frame=23;m->currentSource=a->mapPath.source=src;
  m->lastCategory258=a->defaults.allocation.cell025c=a->mapPath.category=1;
  a->defaults.allocation.cell0120=2;a->mapPath.goal=a->goal.assignment;
  a->turretMount.currentStack[0]=4;a->turretMount.currentTop=a->critical.top=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=COD1_CRITICAL_STATE;
  a->critical.native_cell02a4=1;
  if(k==7){
   a->goal.assigned=0;a->positionAssignment=a->goal.assignment;
   a->mapPath.timeout=level.time-500;a->defaults.cell0774=0;
   C1PFSetShort((unsigned char*)a->defaults.pathWords,0x38a,1588);
  }
  assert(mappedFor(k!=0&&k!=7,0,target));
  assert(ActorMapPositionOnGraph(&lease,a,9)&&!ActorMapPendingPositionPop(a));
  assert(Cod1ActorCriticalEnd(&a->critical,0)==COD1_CRITICAL_LEFT);
  if(k==5||k==6){
   assert(a->goal.assignment==8&&a->pathGraphReceipt==9&&a->defaults.pathWords[0x380/4]==0x20002);
   assert(ActorFollowTarget(s)==t&&!ActorMapPendingPositionPop(a));
   continue;
  }
  assert(a->positionAssignment==9&&a->goal.assignment==9&&a->mapPath.goal==8);
  assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]&&ActorMapPendingPositionPop(a));
  a->mapPath.contact.serial=1;assert(!ActorMapPendingPositionPop(a));a->mapPath.contact.serial=0;
  if(k==7){
   cod1ActorRecord_t bad,before=*a;
   assert(a->mapPath.timeout==level.time-500&&
          C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)==1588);
   assert(ActorMapPendingPositionPop(a)&&!memcmp(a,&before,sizeof(before)));
#define BAD_LEAVE(change) do{bad=before;change;assert(!ActorMapPendingPositionPop(&bad));}while(0)
   BAD_LEAVE(bad.mapPath.timeout=level.time);BAD_LEAVE(bad.mapPath.timeout=level.time+1);
   BAD_LEAVE(bad.mapPath.timeout=-1);BAD_LEAVE(++bad.defaults.cell0774);
   BAD_LEAVE(++bad.mapPath.singleWait);BAD_LEAVE(++bad.mapPath.contact.serial);
   BAD_LEAVE(++bad.pathGraphReceipt);BAD_LEAVE(++bad.defaults.pathWords[0x380/4]);
   BAD_LEAVE(--bad.mapPath.goal);BAD_LEAVE(++bad.positionAssignment);
   BAD_LEAVE(++bad.scriptedController.lastSelectionFrame);BAD_LEAVE(++bad.scriptedController.actorSerial);
   BAD_LEAVE(++bad.turretMount.claimedNode40);BAD_LEAVE(++bad.combat.active);
   BAD_LEAVE(++bad.critical.command_count);BAD_LEAVE(--bad.critical.commands[0].operation);
   BAD_LEAVE(++bad.critical.commands[0].state);BAD_LEAVE(++bad.critical.top);
   BAD_LEAVE(bad.defaults.allocation.cell0120=4);
   BAD_LEAVE(C1PFSetShort((unsigned char*)bad.defaults.pathWords,0x38a,0));
   BAD_LEAVE(C1PFSetShort((unsigned char*)bad.defaults.pathWords,0x38a,2046));
   BAD_LEAVE(C1PFSetShort((unsigned char*)bad.defaults.pathWords,0x38a,-1));
   for(testYield=-1;testYield<=2;testYield++)assert(ActorMapPendingPositionPop(a)==!testYield);
   testYield=0;
#undef BAD_LEAVE
  }
  if(!k||k==7){assert(!s->rawGoal.entityGoal.epoch);continue;}
  assert(ActorFollowTarget(s)==t);
#define STALE_LEADER(field) do{++(field);assert(!ActorMapPositionOnGraph(&lease,a,9));--(field);}while(0)
  STALE_LEADER(s->rawGoal.entityGoal.generation);STALE_LEADER(s->rawGoal.entityGoal.epoch);
  STALE_LEADER(s->followSerial);STALE_LEADER(t->serial);
  STALE_LEADER(s->chainGraph);STALE_LEADER(t->chainGraph);STALE_LEADER(cod1SentientByEntity[target]);
  STALE_LEADER(s->followTime);STALE_LEADER(lease.serial);
#undef STALE_LEADER
  s->rawGoal.entityGoal.slot=target?0:2;assert(!ActorMapPositionOnGraph(&lease,a,9));
  s->rawGoal.entityGoal.slot=target;assert(ActorMapPositionOnGraph(&lease,a,9));
 }
 puts("PASS 16 live travel POP transitions, physical positions, player, peer, repeat, expired detours and stale leaders");
}
static void mappedOrders(void){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1SentientRecord_t*s=cod1Sentients+1;
 const unsigned previous[4]={0,3,4,8},counts[4]={0,1,7,32};
 const float origins[4]={-120,350,540,780};
 unsigned released=0,repeat=0,total=0;
 orderMode=1;
 for(unsigned cursor=1;cursor<32;cursor++){
  setupOrder(0,0,0,0,4930,0,350);
  a->defaults.pathWords[0x384/4]=cursor<<16;
  assert(mappedOrder()&&ActorFollowTarget(s)==cod1Sentients&&a->positionAssignment==9);
  assert(!a->defaults.pathWords[0x380/4]&&!a->pathGraphReceipt&&a->defaults.pathWords[0x384/4]==cursor<<16);
 }
 orderMode=2;
 puts("PASS 31 follow orders while a scripted record owns a cleared route");
 FILE*f=fopen("replacement.bin","wb");assert(f);
 for(unsigned state=0;state<3;state++)for(unsigned j=0;j<(state?4u:1u);j++)
 for(int claim=0;claim<2;claim++)for(unsigned c=0;c<4;c++)
 for(int tick=0;tick<2;tick++)for(int range=0;range<2;range++)for(unsigned pos=0;pos<4;pos++){
  setupOrder(state,previous[j],claim,counts[c],tick?5000:4930,range,origins[pos]);
  if(!mappedOrder()){fprintf(stderr,"case %u %u %d %u %d %d %u\n",state,j,claim,c,tick,range,pos);assert(0);}
  assert(ActorFollowTarget(s)==cod1Sentients&&s->defaults.cell0020==-1);
  assert(!a->goal.assigned&&a->positionAssignment==a->goal.assignment&&a->goal.assignment==(state==1?8:9));
  assert(a->pathGraphReceipt==(state==1&&c?9:0)&&a->goalGraphReceipt==9);
  assert(!memcmp(s->rawGoal.position,a->goal.position,12));
  uint32_t result[19]={s->rawGoal.node0040,s->rawGoal.node004c,s->followTime,
     cod1Sentients->node0044,cod1Sentients->anchorTime};
  memcpy(result+5,s->rawGoal.position,12);memcpy(result+8,&s->defaults.goalradius,4);
  memcpy(result+9,&s->defaults.goalradiusSquared,4);
  memcpy(result+10,a->defaults.pathWords+0x380/4,8);
  result[12]=a->defaults.cell0774;result[13]=a->rawGoalCell07e4;
  memcpy(result+14,a->goalObservationTail,16);result[18]=a->rawGoalCell078f;
  assert(fwrite(result,sizeof(result),1,f)==1);
  released+=swapped;repeat+=state==1;total++;
 }
 assert(!fclose(f)&&total==1152&&released==64&&repeat==512);
 baseClaims();
 /* Ambush spawns issue SetGoalEntity before choosing a combat target.
  * Even a leader with a valid chain must not grant an opponent a node. */
 for(unsigned team=1;team<=2;team++)for(int chain=0;chain<2;chain++)
 for(int range=0;range<2;range++){
  client_t client={0};
  char why[96]={0};
  setupOrder(0,0,0,0,4930,0,350);
  s->defaults.team=team;cod1Sentients->defaults.team=3-team;
  if(!chain)cod1Sentients->node0044=cod1Sentients->chainGraph=0;
  if(range)a->defaults.allocation.followmin=0;
  g_entities[0].client=&client;client.ps.origin[0]=375;
  cod1SentientRecord_t leader=*cod1Sentients;
  assert(mappedOrder()&&s->followDirect&&s->followPending&&!s->rawGoal.node004c);
  assert(!memcmp(&leader,cod1Sentients,sizeof(leader))&&ActorFollowTarget(s)==cod1Sentients);
  assert(a->goal.assignment==9&&a->goal.position[0]==375&&s->rawGoal.position[0]==375);
  s->enemy=leader.owner;assert(ActorMapCombatOrder(a,s));
  client.ps.origin[0]=390;level.time+=50;
  assert(ActorRefreshFollowGoal(a,s,why,sizeof(why),frame,NULL)&&a->goal.position[0]==390);
  assert(s->rawGoal.position[0]==390&&s->followTime==level.time&&a->goal.assignment==9);
  assert(!memcmp(&leader,cod1Sentients,sizeof(leader)));
  ++cod1Sentients->serial;
  assert(!ActorRefreshFollowGoal(a,s,why,sizeof(why),frame,NULL)&&a->goal.position[0]==390);
  g_entities[0].client=NULL;
 }
 puts("PASS 8 opposing player orders with and without a chain or formation range");
 /* Powcamp turns off formation spacing on the existing player order.
  * Keep the order and movement receipt. Do not edit the leader or a
  * separately held cover reservation. */
 for(int pending=0;pending<2;pending++)for(int claim=0;claim<2;claim++)
 for(int bad=0;bad<6;bad++){
  client_t client={0};
  char why[96]={0};
  setupOrder(1,pending?0:5,claim,2,4930,0,350);
  g_entities[0].client=&client;client.ps.origin[0]=375;
  a->defaults.allocation.followmin=1;a->defaults.allocation.followmax=-1;
  s->defaults.goalradius=256;s->defaults.goalradiusSquared=65536;
  switch(bad){
  case 1:cod1Sentients->serial++;break;
  case 2:cod1Sentients->chainGraph++;break;
  case 3:client.ps.origin[0]=NAN;break;
  case 4:cod1Sentients->defaults.team=1;break;
  case 5:a->goal.position[0]++;break;
  }
  cod1SentientRecord_t old=*s,leader=*cod1Sentients;
  cod1ActorRecord_t before=*a;
  assert(ActorRefreshFollowGoal(a,s,why,sizeof(why),frame,NULL)==!bad);
  assert(!memcmp(&leader,cod1Sentients,sizeof(leader)));
  if(bad){
   assert(!memcmp(&old,s,sizeof(old))&&!memcmp(&before,a,sizeof(before)));
  }else{
   assert(s->followDirect&&s->followPending&&!s->rawGoal.node004c&&s->followTime==level.time);
   assert(ActorFollowTarget(s)==cod1Sentients&&s->rawGoal.position[0]==375&&a->goal.position[0]==375);
   assert(a->goal.assignment==8&&a->pathGraphReceipt==before.pathGraphReceipt);
   assert(s->rawGoal.node0040==old.rawGoal.node0040&&s->claimGraph==old.claimGraph);
   assert(s->defaults.goalradius==256&&s->defaults.goalradiusSquared==65536);
   assert(!memcmp(a->defaults.pathWords,before.defaults.pathWords,sizeof(a->defaults.pathWords)));
   client.ps.origin[0]=390;level.time+=50;
   assert(ActorRefreshFollowGoal(a,s,why,sizeof(why),frame,NULL)&&a->goal.position[0]==390);
  }
  g_entities[0].client=NULL;
 }
 puts("PASS live conversion from formation to direct player follow, 4 orders and 20 stale inputs");
 /* Direct leader without any formation node, including movement
  * after dispatch, a recycled slot and a foreign graph. */
 {
  client_t client={0};
  setupOrder(0,0,0,2,4930,0,350);
  a->defaults.allocation.followmin=0;
  cod1Sentients->node0044=0;cod1Sentients->chainGraph=0;
  g_entities[0].client=&client;client.ps.origin[0]=375;
  assert(mappedOrder()&&s->followDirect&&s->followPending&&!s->rawGoal.node004c);
  assert(ActorFollowTarget(s)==cod1Sentients&&a->goal.position[0]==375);
  client.ps.origin[0]=390;level.time+=50;
  char reason[96]={0};
  assert(ActorRefreshFollowGoal(a,s,reason,sizeof(reason),frame,NULL)&&a->goal.position[0]==390);
  assert(a->goal.assignment==9&&s->rawGoal.position[0]==390);
   for(unsigned team=1;team<=2;team++){
    s->defaults.team=team;cod1Sentients->defaults.team=3-team;
    s->enemy=cod1Sentients->owner;s->enemyKnown=1;
    assert(ActorMapCombatOrder(a,s));
#define BAD_PURSUIT(x,v) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(v); \
 assert(!ActorMapCombatOrder(a,s));memcpy(&(x),b,sizeof(x));assert(ActorMapCombatOrder(a,s));}while(0)
    BAD_PURSUIT(s->enemyKnown,0);BAD_PURSUIT(s->enemy.generation,0);
    BAD_PURSUIT(s->enemy.slot,1);BAD_PURSUIT(s->followDirect,0);BAD_PURSUIT(s->followPending,0);
    BAD_PURSUIT(s->rawGoal.node004c,4);BAD_PURSUIT(cod1Sentients->chainGraph,8);
    BAD_PURSUIT(cod1Sentients->defaults.team,team);BAD_PURSUIT(cod1Sentients->defaults.team,3);
    BAD_PURSUIT(s->followSerial,0);BAD_PURSUIT(a->goal.position[0],391);
    s->enemy=cod1Sentients[2].owner;cod1Sentients[2].defaults.team=3-team;
    assert(ActorMapCombatOrder(a,s)&&ActorFollowTarget(s)==cod1Sentients);
    BAD_PURSUIT(cod1Sentients[2].serial,0);BAD_PURSUIT(cod1Sentients[2].defaults.team,team);
    BAD_PURSUIT(cod1Sentients[2].owner.generation,2);
#undef BAD_PURSUIT
   }
   puts("PASS direct pursuit, switched combat target on either team and 28 stale or crossed commands");
  ++cod1Sentients->serial;assert(!ActorFollowTarget(s));--cod1Sentients->serial;
  cod1Sentients->chainGraph=8;assert(!ActorFollowTarget(s));
  g_entities[0].client=NULL;
 }
 for(int i=1;i<=12;i++){
  setupOrder(2,4,1,7,5000,0,350);replacementFault=i;
  assert(!mappedOrder()&&!swapped&&s->rawGoal.node0040==4&&s->rawGoal.node004c==4);
  assert(s->rawGoal.entityGoal.slot==2&&a->goal.assignment==8&&a->pathGraphReceipt==9);
  assert(s->defaults.cell0020==124&&a->defaults.pathWords[0x380/4]==(7|(7<<16)));
  assert(a->defaults.cell0774==1000&&a->rawGoalCell07e4==0x11223344);
 }
 puts("PASS active follow, shared claims and 12 rejected changes during selection");
}
int main(void){
    matrix(0);matrix(1);boundaries();followers();followTravel();pending();replayFollow();mappedOrders();terminalTravel();dyingOrder();
    return 0;
}
"""

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    flags=['/Od','/Zi','/fsanitize=address'] if args.asan else ['/O2']
    data=feed()
    assert hashlib.sha256(data).hexdigest()=='6f3d42cfa350d6837b6a53fd8441457944bcbf91c38f7cc143facd8d8bb87f10'
    with tempfile.TemporaryDirectory() as work:
        out=Path(work)
        (out/'input.bin').write_bytes(data)
        orders=replay_data()
        assert hashlib.sha256(orders).hexdigest()=='773bbbcfffab7b389c6c077f276217644a6a66a1cfc6b2f1d0f7cc80b99f9fe6'
        (out/'orders.bin').write_bytes(orders)
        combat=(ROOT/'tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_map_combat.inc').read_text('utf-8')
        start=combat.index('static int ActorMapCombatOrder(')
        order=combat[start:combat.index('\n}',start)+2]
        registry=(ROOT/'tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_registry.inc').read_text('utf-8')
        start=registry.index('static int ActorCoverBinding(')
        binding=registry[start:registry.index('\n}',start)+2]
        code=FIXTURE.replace('/* combat order */',order).replace('/* live cover binding */',binding)
        start = registry.index('void G_Cod1SentientGraphReleased(')
        code = code.replace('/* retire follow graph */', registry[start:registry.index('\n}',start)+2])
        host = ROOT / "tools/source-revisions/campaign/src/game"
        api = (SRC / "g_cod1_navigation_route.h").read_text("utf-8")
        stage = (host / "g_cod1_node_graph_stage.inc").read_text("utf-8")
        route = (SRC / "gsc_host/g_cod1_actor_route.inc").read_text("utf-8")
        probe = api[api.index("typedef struct {"):api.index("int G_Cod1NodeGraphPlanActorPath(")]
        probe += api[api.index("/* 52050 checks"):api.index("/* The native caller")]
        probe += stage[stage.index("/* Follow orders may"):stage.index("/* Stationary movement")]
        probe += route[route.index("/* 52050 asks"):route.index("static int ActorRoutePublishBody(")]
        code = code.replace("/* cached route code */", probe)
        goal = (host / "gsc_host/g_cod1_actor_goal.inc").read_text("utf-8")
        def method(src, name, kind="int"):
            at = src.index("static " + kind + " " + name + "(")
            return src[at:src.index("\n}", at)+2]
        mapped = [method(route, "ActorSameSenseOwner"), method(goal, "ActorGoalReadPosition"),
                  method(goal, "ActorGoalFailure"), method(goal, "ActorGoalPublishPosition", "void"),
                  method(goal, "ActorGoalReleasePoint", "void"),
                  method(goal, "ActorMapSetDestination")]
        code = code.replace("/* mapped destination methods */", "\n".join(mapped))
        selection = (host / "gsc_host/g_cod1_actor_locomotion_select.inc").read_text("utf-8")
        controller = (host / "gsc_host/g_cod1_actor_scripted_controller.inc").read_text("utf-8")
        route_owner = (SRC / "gsc_host/g_cod1_actor_map_route.inc").read_text("utf-8")
        shape = [method(selection, name) for name in (
            "ActorMapGoalReplaced", "ActorMapChangedTravelOwner", "ActorMapChangedTravelShape", "ActorMapPendingPositionPop")]
        shape.extend([method(controller, "ActorMapRawGoalCurrent"),
                      method(route_owner, "ActorMapPositionFields"), method(route_owner, "ActorMapPositionOnGraph")])
        code = code.replace("/* selected position predicates */", "static int testYield;\n#define ActorMapYieldState(a) testYield\n" + "\n".join(shape))
        (out/'follow.c').write_text(code,encoding='utf-8')
        subprocess.run(['cl','/nologo','/std:c11','/MT','/W3','/fp:precise','/I',ROOT/'tools/source-revisions/campaign/src/game','/I',SRC/'gsc_host','/I',SRC,
                        *flags,'follow.c','/link','/incremental:no'],cwd=out,check=True)
        subprocess.run([out/'follow.exe'],cwd=out,check=True)
        for order, expected in (
            ('positions','36753cda55511e5d625344672fece938b53dd2a41ebace4fa923e8a664a02054'),
            ('leaders','e75b7d5f145a5552bff23497a4008c17904dccb923dda107ebd15b2fe44c476a'),
        ):
            rows = (out / (order + '.bin')).read_bytes()
            assert len(rows)==2112*16 and hashlib.sha256(rows).hexdigest()==expected
            print('PASS 2112 GAME projected base and cover comparisons for', order)
        replacement=(out/'replacement.bin').read_bytes()
        assert len(replacement)==1152*76
        assert hashlib.sha256(replacement).hexdigest()=='bdb9caf416d760700dd8540e265eee7829497979bf110ccb3b0c8cdfb7d79e40'
        print('PASS 1152 GAME leader assignments, 512 repeated identities and 64 shared claim releases')
        actual=(out/'actual.bin').read_bytes()
        assert len(actual)==6144*32
        assert hashlib.sha256(actual).hexdigest()=='6226ab8f8e4ab6692086a63c4097ce3bf8783ff6e1f78bf210666eb6a455a6d0'
        cached=(out/'cached.bin').read_bytes()
        assert len(cached)==3584*72
        assert hashlib.sha256(cached).hexdigest()=='bb1b97bf8c80ae75f05d855b146e46e615bd6a9fd1bce8e26ad1c1e41279e6bf'
        print('PASS 3584 GAME formation updates including 1120 cached-start searches')
        repeated=(out/'repeat.bin').read_bytes()
        assert len(repeated)==6144*36
        assert hashlib.sha256(repeated).hexdigest()=='1614d171a0c41df0539d7fe4b5c4c0c46da7b63622a68c0e7af954bec5ed3215'
        print('PASS 6144 first and 6144 repeat goals, 1587 tie draws, 2048-point branch, live goal ownership, stale and invalid inputs')

if __name__=='__main__':
    main()

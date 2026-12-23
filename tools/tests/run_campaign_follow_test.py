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
static struct {int time,spawning,restarted;} level={5000};
static unsigned char nodes[116*2048];
static Cod1CoverEntry cover[2048];
static C1DPGraphCandidate graph={8,nodes},*cod1GraphStaged=&graph;
static uint64_t G_Cod1PositionGoalGraph(uint64_t e){return e==57?9:0;}
static Cod1CoverEntry Cod1CoverRead(uint64_t receipt,unsigned index,const unsigned char*r){
    assert(receipt==9&&index<graph.count&&r==nodes+index*116);
    return cover[index];
}
static float C1NQFloat(const unsigned char*r){float value;memcpy(&value,r,4);return value;}
#define C1NQU16 C1NAV14_SortU16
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
#define COD1_SENTIENT_CAPACITY 6
#define COD1_ACTOR_LEASE_PLAYER 1
#define COD1_ACTOR_LEASE_ACTOR 2
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity,target;} GscActorGoalRequest;
typedef struct {struct {float origin[3];} ps;} client_t;
typedef struct {client_t *client;struct {float currentOrigin[3];} r;} gentity_t;
typedef struct {
    GscEntityRef entity;uint64_t serial;unsigned kind,actorIndex,sentientIndex;
} cod1ActorLease_t;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {
    struct {struct {int followmin,followmax;} allocation;uint32_t pathWords[240],cell0774;} defaults;
    struct {struct {uint32_t word[5];} row[6];} observations;
    Cod1ObservationTarget observationTargets[6];
    struct {int busy;} motion;
    unsigned sentientIndex;
    uint64_t serial;
    struct {int claimedNode40Known,claimedNode40;} turretMount;
    struct {int active;uint64_t receipt;GscEntityRef enemy;} combat;
    struct {int assigned;uint64_t assignment;float position[3];} goal;
    GscEntityRef owner;
    uint64_t goalGraphReceipt;
    uint32_t rawGoalCell07e4,goalObservationTail[4];int stationaryGoal;
} cod1ActorRecord_t;
typedef struct {
    GscEntityRef owner,enemy;
    uint64_t serial,claimGraph,chainGraph,followSerial;
    unsigned kind,node0044,observation54;
    int activation,anchorTime,followTime;
    struct {unsigned team;float goalradius,goalradiusSquared,cell0020;} defaults;
    struct {GscEntityRef entityGoal;float position[3];unsigned node0040,node004c;} rawGoal;
} cod1SentientRecord_t;
static unsigned cod1SentientByEntity[6];
static cod1SentientRecord_t cod1Sentients[6];
static cod1ActorRecord_t cod1Actors[6];
static gentity_t g_entities[6];
static int cod1ActorGoalBusy,cod1ActorGoalCancelled;
static struct {int integer;} g_debugMove;
static void G_Printf(const char*fmt,...){(void)fmt;assert(0);}
static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef *a){return a->epoch==57&&a->slot<6&&a->generation==1;}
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
/* live cover binding */
#include "gsc_host/g_cod1_actor_entity_goal.inc"
/* combat order */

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
        assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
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
            assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
            assert(s[1].followTime==level.time&&s[0].anchorTime==level.time);
            assert(s[1].rawGoal.node004c==4&&s[1].rawGoal.node0040==point&&s[1].claimGraph==9);
            assert(a[1].goal.assignment==1&&a[1].goal.position[0]==30&&a[1].defaults.pathWords[0x380/4]==7);
            assert(cover[point-1].owner==s[1].serial&&ActorMapCombatOrder(a+1,s+1));
            cover[point-1].owner=0;
        }
#define BAD_REFRESH(x,v) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(v); \
 memcpy(prev,s,sizeof(prev));assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error))); \
 assert(!memcmp(prev,s,sizeof(prev))&&a[1].defaults.pathWords[0x380/4]==7);memcpy(&(x),b,sizeof(x));}while(0)
        BAD_REFRESH(a[1].combat.active,0);BAD_REFRESH(a[1].combat.receipt,10);
        BAD_REFRESH(a[1].serial,0);BAD_REFRESH(a[1].sentientIndex,6);
        BAD_REFRESH(a[1].turretMount.claimedNode40Known,0);BAD_REFRESH(a[1].turretMount.claimedNode40,0);
        BAD_REFRESH(s[1].claimGraph,0);BAD_REFRESH(s[1].claimGraph,10);
        BAD_REFRESH(s[1].enemy.generation,2);BAD_REFRESH(a[1].combat.enemy.generation,2);
        BAD_REFRESH(s[0].defaults.team,3);BAD_REFRESH(s[1].defaults.team,3);
        BAD_REFRESH(s[1].rawGoal.node004c,0);BAD_REFRESH(s[1].followSerial,0);
        s[1].enemy=s[0].owner;BAD_REFRESH(a[1].combat.enemy,s[0].owner);s[1].enemy=s[5].owner;
#undef BAD_REFRESH
        assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
        s[1].rawGoal.node0040=0;s[1].claimGraph=0;a[1].turretMount.claimedNode40=0;
        ++level.time;assert(ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
        puts("PASS 256 simultaneous formation and cover refreshes, 15 refusals, claim release");
        old=s[0].anchorTime;
        ++s[0].serial;level.time++;
        assert(!ActorFollowTarget(s+1)&&!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
        assert(s[0].anchorTime==old&&s[1].rawGoal.node004c==4&&a[1].goal.position[0]==30);
        --s[0].serial;a[1].goalGraphReceipt=6;
        assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
        a[1].goalGraphReceipt=9;s[1].rawGoal.entityGoal.generation++;
        assert(!ActorRefreshFollowGoal(a+1,s+1,error,sizeof(error)));
    }
}

int main(void){
    matrix(0);matrix(1);boundaries();followers();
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
        (out/'follow.c').write_text(code,encoding='utf-8')
        subprocess.run(['cl','/nologo','/std:c11','/MT','/W3','/fp:precise','/I',ROOT/'tools/source-revisions/campaign/src/game','/I',SRC/'gsc_host','/I',SRC,
                        *flags,'follow.c','/link','/incremental:no'],cwd=out,check=True)
        subprocess.run([out/'follow.exe'],cwd=out,check=True)
        actual=(out/'actual.bin').read_bytes()
        assert len(actual)==6144*32
        assert hashlib.sha256(actual).hexdigest()=='6226ab8f8e4ab6692086a63c4097ce3bf8783ff6e1f78bf210666eb6a455a6d0'
        repeated=(out/'repeat.bin').read_bytes()
        assert len(repeated)==6144*36
        assert hashlib.sha256(repeated).hexdigest()=='1614d171a0c41df0539d7fe4b5c4c0c46da7b63622a68c0e7af954bec5ed3215'
        print('PASS 6144 first and 6144 repeat goals, 1587 tie draws, 2048-point branch, live goal ownership, stale and invalid inputs')

if __name__=='__main__':
    main()

"""Exercise deferred publication of a live actor's teleport."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
#define VectorCompare(a,b) (!memcmp(a,b,12))
enum {MAX_GENTITIES=4,COD1_ACTOR_CAPACITY=2};
typedef struct {unsigned slot,generation;} GscEntityRef;
typedef struct {unsigned actorIndex;GscEntityRef entity;unsigned sentientIndex;} cod1ActorLease_t;
typedef struct {struct {int linked,linkcount;float currentOrigin[3],currentAngles[3];}r;} gentity_t;
typedef struct {
    int teleportLinkCount;
    struct {int linked;} spatial;
    struct {struct {float origin[3],angles[3];} entity;struct {int lastActionTime;} actor;} nativeData;
} cod1ActorRecord_t;
static struct {int time,framenum;} level={550,11};
static gentity_t g_entities[MAX_GENTITIES];
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned generation=5;
static int effect,calls,cod1Sight,cod1Sentients[1],sights,threats;
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){return q->slot==2 && q->generation==generation;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->actorIndex==1 && G_Cod1EntitySameAllocation(&l->entity);}
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){
    l->entity=*r;l->actorIndex=1;return ActorLeaseValid(l);
}
static int MotionLink(const cod1ActorLease_t*l){
    assert(ActorLeaseValid(l));++calls;
    switch(effect){
        case 1:return 0;
        case 2:++generation;break;
        case 3:++level.framenum;break;
        case 4:return 1;
        case 5:g_entities[2].r.currentAngles[2]=30;break;
        case 6:++cod1Sentients[0];break;
        case 7:cod1Sight=1;break;
        case 8:cod1Actors[1].spatial.linked=0;break;
    }
    ++g_entities[2].r.linkcount;return 1;
}
@PUBLISH@
typedef struct {cod1ActorLease_t actor;} cod1ActorGrenadeCall_t;
static int checks,deny;
static int ActorGrenadeCurrent(cod1ActorGrenadeCall_t*q){
    return ++checks!=deny&&ActorLeaseValid(&q->actor);
}
@TRACE@
enum {GSC_ACTOR_LOOK_CAN_SHOOT=8,GSC_ACTOR_LOOK_SHOOT,GSC_ACTOR_LOOK_MELEE};
typedef struct {cod1ActorLease_t lease;GscEntityRef entity;int now;} C1ALCall;
static struct {int integer;} g_debugMove;
#define G_Printf(...) ((void)0)
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorLookFence(C1ALCall*c){
    return ++checks!=deny&&c->now==level.time&&ActorLeaseValid(&c->lease)&&
           ActorRefEqual(&c->entity,&c->lease.entity)&&!cod1Sight&&!cod1Sentients[0];
}
@LOOK@
typedef struct {
    struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} frame;
    cod1ActorRecord_t actor;
    int sentient,returned;
} C1MapPathOperation;
typedef struct {C1MapPathOperation*path;} C1MapPerception;
static int ActorMapPathSightSame(C1MapPathOperation*c){
    return ++checks!=deny&&c->sentient==cod1Sentients[0]&&
           ActorLeaseValid(&c->frame.clock.owner.lease)&&!memcmp(&c->actor,cod1Actors+1,sizeof(c->actor));
}
static int ActorVisibilityProcess(const cod1ActorLease_t*l,char*msg,size_t cap,C1MapPerception*p){
    assert(l==&p->path->frame.clock.owner.lease&&!p->path->actor.teleportLinkCount);
    assert(g_entities[l->entity.slot].r.linkcount==23);
    ++sights;return effect!=9;
}
static int ActorThreatProcess(const cod1ActorLease_t*l,char*msg,size_t cap,C1MapPerception*p){
    assert(sights==threats+1);++threats;return effect!=10;
}
@OBSERVE@
int main(void){
    GscEntityRef r={2,5};
    cod1ActorRecord_t*a=cod1Actors+1;
    gentity_t*e=g_entities+2;
    assert(ActorTeleportPublish(&r)&&!calls);
    cod1ActorByEntity[2]=2;
    a->spatial.linked=e->r.linked=1;
    a->teleportLinkCount=e->r.linkcount=14;
    assert(ActorTeleportPublish(&r)&&calls==1&&!a->teleportLinkCount&&e->r.linkcount==15);
    assert(ActorTeleportPublish(&r)&&calls==1);
    a->teleportLinkCount=14;
    assert(ActorTeleportPublish(&r)&&calls==1&&!a->teleportLinkCount);
    a->teleportLinkCount=16;
    assert(!ActorTeleportPublish(&r)&&calls==1&&a->teleportLinkCount==16);
    for(effect=1;effect<=5;effect++){
        generation=5;e->r.linkcount=a->teleportLinkCount=14;
        assert(!ActorTeleportPublish(&r)&&calls==effect+1&&a->teleportLinkCount==14);
    }
    cod1ActorGrenadeCall_t q={{1,{2,5}}};
    effect=calls=0;
    memset(e,0,sizeof(*e));e->r.linked=1;
    e->r.currentOrigin[2]=a->nativeData.entity.origin[2]=4.2619f;
    e->r.linkcount=a->teleportLinkCount=16;
    deny=1;
    assert(!ActorGrenadeTracePose(&q)&&!calls&&a->teleportLinkCount==16);
    deny=checks=0;
    assert(ActorGrenadeTracePose(&q)&&calls==1&&checks==2&&!a->teleportLinkCount);
    assert(ActorGrenadeTracePose(&q)&&ActorTeleportPublish(&r)&&calls==1&&checks==2);
    a->teleportLinkCount=e->r.linkcount;
    checks=0;deny=2;
    assert(!ActorGrenadeTracePose(&q)&&calls==2&&checks==2&&!a->teleportLinkCount);
    ++generation;
    assert(!ActorGrenadeTracePose(&q)&&calls==2);
    puts("PASS teleport before same-tick grenade traces, single publication, stale owners and callback failures");
    C1MapPathOperation c={0};
    c.frame.clock.owner.lease=q.actor;
    for(effect=0;effect<=8;effect++){
        calls=sights=threats=cod1Sight=deny=checks=0;generation=5;
        a->spatial.linked=1;
        a->teleportLinkCount=e->r.linkcount=22;
        e->r.currentAngles[2]=0;
        assert(ActorMapPathObserve(&c,NULL,0)==!effect);
        assert(calls==1&&sights==!effect&&threats==!effect);
        if(!effect)assert(ActorMapPathObserve(&c,NULL,0)&&calls==1&&sights==2&&threats==2);
    }
    effect=calls=sights=threats=checks=0;deny=1;
    a->spatial.linked=1;a->teleportLinkCount=e->r.linkcount=22;
    assert(!ActorMapPathObserve(&c,NULL,0)&&!calls&&!sights);
    checks=0;deny=2;
    assert(!ActorMapPathObserve(&c,NULL,0)&&calls==1&&!sights);
    puts("PASS ordinary perception after teleport, rejects unrelated actor and sentient edits");
    const char*phases[]={"lease","before teleport","teleport link","before visibility",
                         "visibility","after visibility","threat","after threat"};
    for(int k=0;k<8;k++)for(int prior=0;prior<=1;prior++){
        char error[96]={0},wanted[96];
        calls=sights=threats=checks=0;
        cod1Sight=k==0;
        deny=k==1||k==3?1:k==5?2:k==7?3:0;
        effect=k==2?1:k==4?9:k==6?10:0;
        a->teleportLinkCount=(k==1||k==2)?22:0;
        e->r.linkcount=a->teleportLinkCount?22:23;
        if(prior)memcpy(error,"provider refusal",sizeof("provider refusal"));
        assert(!ActorMapPathObserve(&c,error,sizeof(error)));
        snprintf(wanted,sizeof(wanted),"actor 2/5 observation: %s",phases[k]);
        assert(!strcmp(error,prior?"provider refusal":wanted));
        assert(calls==(k==2)&&sights==(k>=4)&&threats==(k>=6));
        assert(checks==(k==0?0:k<=4?1:k<=6?2:3));
    }
    effect=deny=cod1Sight=checks=calls=0;
    puts("PASS eight observation failure sites, preserve first error without repeating a provider");
    C1ALCall look={q.actor,r,level.time};
    for(effect=0;effect<=8;effect++){
        calls=checks=deny=cod1Sentients[0]=cod1Sight=0;
        generation=5;a->spatial.linked=1;
        a->teleportLinkCount=e->r.linkcount=22;
        e->r.currentAngles[2]=0;
        assert(ActorLookTracePose(&look,GSC_ACTOR_LOOK_CAN_SHOOT)==!effect);
        assert(calls==1);
        if(!effect){
            assert(e->r.linkcount==23&&!a->teleportLinkCount&&checks==2);
            assert(ActorLookTracePose(&look,GSC_ACTOR_LOOK_CAN_SHOOT)&&calls==1);
        }
    }
    effect=calls=checks=cod1Sight=cod1Sentients[0]=0;
    a->spatial.linked=1;a->teleportLinkCount=e->r.linkcount=22;deny=1;
    assert(!ActorLookTracePose(&look,GSC_ACTOR_LOOK_SHOOT)&&!calls);
    deny=2;checks=0;
    assert(!ActorLookTracePose(&look,GSC_ACTOR_LOOK_MELEE)&&calls==1);
    a->teleportLinkCount=e->r.linkcount;
    deny=calls=checks=0;
    ++look.entity.generation;
    assert(!ActorLookTracePose(&look,GSC_ACTOR_LOOK_CAN_SHOOT)&&!calls);
    look.entity=r;
    a->nativeData.actor.lastActionTime=level.time;
    assert(ActorLookTracePose(&look,GSC_ACTOR_LOOK_SHOOT)&&!calls);
    assert(ActorLookTracePose(&look,GSC_ACTOR_LOOK_MELEE)&&!calls);
    assert(a->teleportLinkCount==23);
    assert(ActorLookTracePose(&look,GSC_ACTOR_LOOK_CAN_SHOOT)&&calls==1&&e->r.linkcount==24);
    puts("PASS same-tick cover and combat traces, duplicate actions, owner fences and single relink");
    return 0;
}
"""

def source():
    text = (ROOT / "src/game/gsc_host/g_cod1_actor_teleport.inc").read_text(encoding="utf-8")
    start = text.index("static int ActorTeleportPublish(")
    grenade = (ROOT / "src/game/gsc_host/g_cod1_actor_grenade.inc").read_text(encoding="utf-8")
    a = grenade.index("static int ActorGrenadeTracePose(")
    fixture = FIXTURE.replace("@PUBLISH@", text[start:text.index("\n}",start)+2])
    fixture = fixture.replace("@TRACE@", grenade[a:grenade.index("\n}",a)+2])
    look = (GAME / "gsc_host/g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    a = look.index("static int ActorLookTracePose(")
    fixture = fixture.replace("@LOOK@", look[a:look.index("\n}",a)+2])
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    a = sight.index("static int ActorMapPathObserve(")
    return fixture.replace("@OBSERVE@", sight[a:sight.index("\n}",a)+2])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "publish.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        *flags, "publish.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "publish.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()

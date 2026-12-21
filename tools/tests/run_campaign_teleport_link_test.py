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
typedef struct {unsigned actorIndex;GscEntityRef entity;} cod1ActorLease_t;
typedef struct {struct {int linked,linkcount;float currentOrigin[3],currentAngles[3];}r;} gentity_t;
typedef struct {
    int teleportLinkCount;
    struct {int linked;} spatial;
    struct {struct {float origin[3],angles[3];} entity;} nativeData;
} cod1ActorRecord_t;
static struct {int time,framenum;} level={550,11};
static gentity_t g_entities[MAX_GENTITIES];
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned generation=5;
static int effect,calls;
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
    return 0;
}
"""

def source():
    text = (ROOT / "src/game/gsc_host/g_cod1_actor_teleport.inc").read_text(encoding="utf-8")
    start = text.index("static int ActorTeleportPublish(")
    grenade = (ROOT / "src/game/gsc_host/g_cod1_actor_grenade.inc").read_text(encoding="utf-8")
    a = grenade.index("static int ActorGrenadeTracePose(")
    fixture = FIXTURE.replace("@PUBLISH@", text[start:text.index("\n}",start)+2])
    return fixture.replace("@TRACE@", grenade[a:grenade.index("\n}",a)+2])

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

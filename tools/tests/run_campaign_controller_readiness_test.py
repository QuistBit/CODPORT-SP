"""x86. Exercise actual running path checks, short circuiting and failure-only receipts."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"


STUBS = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { FRESH_PREFIX_QUEUE_COMMITTED=1 };
typedef struct { unsigned actorIndex; uint64_t serial; struct {unsigned slot;} entity; } cod1ActorLease_t;
typedef struct { cod1ActorLease_t lease; } C1MCPrepared;
typedef struct { int value; } C1MapGoalOwner;
typedef struct {
    uint64_t selectionSerial,lastSelectionFrame;
    int nativeClass268,resumed4,timer28;
    unsigned currentSource;
} cod1ActorScriptedController_t;
typedef struct {
    int alive,pathPlanning;
    cod1ActorScriptedController_t scriptedController;
    struct {uint64_t frame,goal; unsigned source; int category,kind,timeout,singleWait; struct{uint64_t serial;} contact;} mapPath;
    struct {uint64_t assignment; int assigned;} goal;
    struct {int record,link,prefix;} scriptedAux;
    struct {int coverRoot,active; uint64_t receipt;} combat;
    struct {int busy,active;} motion;
    struct {int currentStack[2],currentTop,claimedNode40;} turretMount;
    struct {int top,stack[2],command_count; struct { int operation,state; } commands[2];} critical;
    struct {unsigned char pathWords[912]; struct {int cell0120;} allocation; int cell0774;} defaults;
 struct {uint64_t serial; struct {unsigned slot;} owner;} avoidance778,avoidance77c;
    uint64_t pathGraphReceipt,goalGraphReceipt;
} cod1ActorRecord_t;
static struct { int time; } level={225900};
static cod1ActorRecord_t cod1Actors[1];
static int calls, flags, logs;
static char why[1024];
static int C1PFShort(const unsigned char *p,int k){return p[k];}
static void G_Printf(const char *fmt,...){
    int n;va_list ap;
    va_start(ap,fmt);n=vsnprintf(why,sizeof(why),fmt,ap);va_end(ap);
    assert(n>0 && n<sizeof(why) && ++logs==1);
}
static int readBit(int bit) {
    assert(!(calls&bit) && bit>calls);
    calls |= bit;
    return !!(flags&bit);
}
static int ActorMapDeathReady(const C1MCPrepared *r,uint64_t f){return readBit(1);}
static int ActorMapRunningGoalOwner(const cod1ActorLease_t *l,C1MapGoalOwner *o,int w){return readBit(2)?2:-1;}
static int ActorMapFaceBound(unsigned i){return readBit(4);}
static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t *a,uint64_t n){return readBit(8);}
static int ActorMapRouteGoal(const cod1ActorLease_t *l,const cod1ActorRecord_t *a){return readBit(16);}
static int ActorMapControllerPath(const cod1ActorRecord_t *a){return readBit(32);}
static int ActorMapPendingCoverTransition(const cod1ActorLease_t *l,const cod1ActorRecord_t *a){return readBit(64);}
static int ActorMapWallRetired(const cod1ActorRecord_t *a){return readBit(128);}
"""

CHECK = r"""
static int expected(const cod1ActorRecord_t *a){
    const cod1ActorScriptedController_t *c=&a->scriptedController;
    if(!a->alive)return readBit(1)?3:-1;
    if(!a->mapPath.frame || !c->selectionSerial || !GscMapControllerSource(c->currentSource))return 0;
    if(a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED)return 0;
    if(a->mapPath.goal && a->goal.assignment>a->mapPath.goal)
        return c->lastSelectionFrame<20 && readBit(2)?3:-1;
    return readBit(4) && c->currentSource==a->mapPath.source &&
        c->lastSelectionFrame==a->mapPath.frame && c->lastSelectionFrame<20 &&
        c->nativeClass268==a->mapPath.kind && !c->resumed4 &&
        a->mapPath.goal==a->goal.assignment && readBit(8) && readBit(16) &&
        (readBit(32) || readBit(64) || readBit(128))?3:-1;
}
int main(void){
    static const char *reasons[]={"death","replaced-frame","replaced-goal","face","source",
                                  "frame","class","assignment","controller","goal","path"};
    C1MCPrepared r={0};
    unsigned seen=0,i,j,n=0;
    r.lease.entity.slot=595;
    for(i=0;i<2048;i++)for(flags=0;flags<256;flags++){
        cod1ActorRecord_t *a=cod1Actors, snapshot;
        int target,sequence,actual;
        memset(a,0,sizeof(*a));
        a->alive=!(i&1);
        a->mapPath.frame=(i&2)?0:19;
        a->mapPath.goal=(i&4)?0:10;
        a->goal.assignment=(i&8)?11:10;
        a->mapPath.source=13;
        a->mapPath.kind=1;
        a->scriptedController.selectionSerial=!(i&16);
        a->scriptedController.currentSource=(i&32)?4:((i&64)?14:13);
        a->scriptedController.lastSelectionFrame=(i&128)?20:19;
        a->scriptedController.nativeClass268=!(i&256);
        a->scriptedController.resumed4=!!(i&512);
        a->scriptedAux.prefix=!!(i&1024);
        a->mapPath.timeout=225850;a->defaults.cell0774=226000;a->defaults.allocation.cell0120=4;
  a->defaults.pathWords[0x380]=19;a->defaults.pathWords[0x382]=21;a->defaults.pathWords[0x38a]=91;
  a->avoidance778.serial=51;a->avoidance77c.serial=76;a->avoidance77c.owner.slot=91;
  a->mapPath.contact.serial=44;
  snapshot=*a;calls=logs=0;
        target=expected(a);sequence=calls;calls=0;
        actual=ActorMapRunningPath(&r,20);
        assert(actual==target && calls==sequence && logs==(target<0));
        assert(!memcmp(a,&snapshot,sizeof(*a)));
        if(logs){
            assert(strstr(why,"owner=595 tick=225900 reason="));
   assert(strstr(why,"route=19/21 tail=91 orient=4 wait=225850 single=0 pair=51/76 peer=91 contact=44 retry=226000"));
            for(j=0;j<sizeof(reasons)/sizeof(reasons[0]);j++){
                char key[64];sprintf(key,"reason=%s ",reasons[j]);
                if(strstr(why,key))seen|=1u<<j;
            }
        }
        n++;
    }
    assert(seen==2047);
    printf("PASS %u readiness decisions, 11 causes, unchanged actor and single-call ordering\n",n);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    src = (GAME/"gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    code = src[src.index("static int ActorMapRunningReject("):src.index("static int ActorMapControllerReady(")]
    with tempfile.TemporaryDirectory() as temp:
        where = Path(temp)
        (where/"check.c").write_text(STUBS + code + CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/Gy",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(GAME), "check.c",
                        "/link", "/incremental:no", "/opt:ref"], cwd=where, check=True)
        subprocess.run([where/"check.exe"], cwd=where, check=True)


if __name__ == "__main__":
    main()

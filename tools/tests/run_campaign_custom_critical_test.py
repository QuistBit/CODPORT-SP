"""Exercise the pending and physical 4/10/8 stack through the GAME state consumer."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"


def extract(name, *functions):
    file = f"g_cod1_actor_{name}.inc"
    path = GAME / "gsc_host" / file
    body = (path if path.exists() else HOST / file).read_text(encoding="utf-8")
    result = []
    for fn in functions:
        pos = re.search(r"^static \w+ " + fn + r"\([^;{}]*\)\s*\{", body, re.M).start()
        result.append(body[pos:body.index("\n}", pos)+2])
    return "\n".join(result)


HEADER = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_actor_state_consumer_core.h"

typedef struct {
 int force250,criticalEnteredMs,base_entered_ms,nativeClass268,requestedClass269,timer28;
 unsigned requestedCategory260,lastCategory258;
} cod1ActorScriptedController_t;
typedef struct {
 struct {int currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY];} turretMount;
 cod1ActorCriticalState_t critical;
 cod1ActorScriptedController_t scriptedController;
 struct {unsigned slot;} owner;
 struct {int active,coverRoot;uint64_t receipt;} combat;
 uint64_t goalGraphReceipt;
 struct {
   struct {unsigned cell025c;} allocation;
   unsigned cell0774,lifeWords[15],pathWords[226];
 } defaults;
 struct {struct {float history[4];} orientation;struct {unsigned nativeEntityFlags;} entity;} nativeData;
 int criticalHasLabel,alive;
 char criticalLabel[32];
 unsigned nativeMode264,sentientIndex;
} cod1ActorRecord_t;

static struct {int time;} level;
enum { COD1_SENTIENT_CAPACITY=1 };
static struct { struct { unsigned node0040; } rawGoal; } cod1Sentients[COD1_SENTIENT_CAPACITY];
static int ActorCoverBinding(const cod1ActorRecord_t*a){(void)a;abort();}
#define G_Printf printf
"""

TEST = r"""
static int calls;
static int route(void *ctx,int phase,int state,int related,int*out){
 calls++;
 return ActorCustomCriticalTransition(ctx,phase,state,related,out);
}
static void consume(cod1ActorRecord_t*a,int now,int count){
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t q=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t cb={a,route};
 assert(ActorCustomStack(a));
 ActorControllerActualRead(a,&actual);
 level.time=now;calls=0;
 assert(Cod1ActorStateConsume(&actual,&q,now,&cb));
 assert(calls==count&&!q.command_count&&actual.top==q.top);
 ActorControllerActualCommit(a,&actual);
 ActorStateQueueCommit(a,&q);
 assert(ActorCustomStack(a)&&a->scriptedController.base_entered_ms==250);
}
static void exercise(int timeout,int repeat){
 cod1ActorRecord_t object={0},*a=&object;
 cod1ActorCriticalState_t q;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 int out,stateBefore,i;
 a->alive=1;
 a->turretMount.currentTop=a->critical.top=1;
 a->turretMount.currentStack[0]=a->critical.stack[0]=4;
 a->turretMount.currentStack[1]=a->critical.stack[1]=10;
 a->defaults.lifeWords[(0x2a4-0x26c)/4]=1;
 a->defaults.cell0774=53;
 a->defaults.allocation.cell025c=4;
 a->nativeMode264=7;
 m->base_entered_ms=250;m->nativeClass268=1;
 assert(ActorCustomStack(a)&&ActorCustomRequested(a));
 q=ActorStateQueueKernel(a);
 assert(Cod1ActorCriticalBegin(&q,0)==COD1_CRITICAL_READ_LABEL);
 ActorStateQueueCommit(a,&q);
 assert(ActorCustomStack(a)&&a->critical.top==2&&a->turretMount.currentTop==1);
 for(i=0;i<12;i++){
  a->critical.commands[0].state=i;
  assert(ActorCustomStack(a)==(i==8));
 }
 a->critical.commands[0].state=8;
 ++a->critical.command_count;assert(!ActorCustomStack(a));--a->critical.command_count;
 a->critical.stack[2]=7;assert(!ActorCustomStack(a));a->critical.stack[2]=8;
 assert(!ActorCustomCriticalTransition(a,COD1_ACTOR_STATE_RESUME,10,7,&out));
 consume(a,6350,2);
 assert(m->criticalEnteredMs==6350&&!m->force250&&a->defaults.cell0774==53);
 ActorSelectCategory(a,4,1,a->turretMount.currentTop==2);
 assert(m->requestedCategory260==4&&m->requestedClass269==1);
 ActorFinishCategory(a);
 assert(m->lastCategory258==4&&!m->requestedCategory260);
 consume(a,6400,0);
 if(repeat){
  q=ActorStateQueueKernel(a);
  assert(Cod1ActorCriticalEnd(&q,0)==COD1_CRITICAL_LEFT);
  assert(Cod1ActorCriticalBegin(&q,0)==COD1_CRITICAL_READ_LABEL);
  assert(q.command_count==1&&q.commands[0].operation==1&&q.commands[0].state==8);
  ActorStateQueueCommit(a,&q);
  consume(a,6450,2);
  assert(m->criticalEnteredMs==6450&&!m->force250);
 }
 stateBefore=m->criticalEnteredMs;
 assert(!ActorCustomCriticalTimeout(a,stateBefore-1));
 if(timeout){
  assert(ActorCustomCriticalTimeout(a,stateBefore+10000)&&a->critical.top==2);
  assert(ActorCustomCriticalTimeout(a,stateBefore+10001));
 }else{
  q=ActorStateQueueKernel(a);
  assert(Cod1ActorCriticalEnd(&q,0)==COD1_CRITICAL_LEFT);
  ActorStateQueueCommit(a,&q);
 }
 assert(a->critical.command_count==1&&a->critical.top==1&&a->turretMount.currentTop==2);
 assert(ActorCustomCriticalTimeout(a,stateBefore+10051)&&a->critical.command_count==1);
 a->critical.commands[0].state=8;assert(!ActorCustomStack(a));a->critical.commands[0].state=0;
 a->defaults.pathWords[224]=123;
 consume(a,stateBefore+(timeout?10050:100),2);
 assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==10);
 assert(m->force250&&m->criticalEnteredMs==stateBefore);
 assert(!a->defaults.cell0774&&!a->defaults.pathWords[224]&&a->defaults.lifeWords[14]==1);
 a->turretMount.currentStack[1]=9;assert(!ActorCustomStack(a));
 assert(Cod1ActorCriticalAppend(&a->critical,1,10)&&ActorCustomStack(a));
}
int main(void){
 int n;
 for(int base=1;base<=4;base++)for(int top=1;top<=2;top++){
  if(base==3)continue;
  cod1ActorRecord_t a={0};
  a.turretMount.currentStack[0]=base;a.turretMount.currentStack[1]=10;
  a.turretMount.currentTop=top;a.turretMount.currentStack[2]=8;
  a.critical.native_cell02a4=1;a.critical.top=1;a.critical.stack[0]=base;a.critical.stack[1]=9;
  if(top==2)assert(Cod1ActorCriticalAppend(&a.critical,3,0));
  assert(Cod1ActorCriticalAppend(&a.critical,1,9)&&ActorCustomScriptQueue(&a));
  a.critical.stack[0]=5-base;assert(!ActorCustomScriptQueue(&a));a.critical.stack[0]=base;
  a.critical.stack[0]=a.turretMount.currentStack[0]=3;assert(!ActorCustomScriptQueue(&a));
  a.critical.stack[0]=a.turretMount.currentStack[0]=base;
  a.critical.commands[top-1].state=10;assert(!ActorCustomScriptQueue(&a));
  a.critical.commands[top-1].state=9;a.critical.commands[0].operation=2;
  assert(!ActorCustomScriptQueue(&a));
 }
 for(n=0;n<4;n++)exercise(n&1,n&2);
 puts("PASS linked custom PUSH8, REPLACE8, POP8, timeout and RESUME10");
 return 0;
}
"""


def source():
    return "\n".join((
        HEADER,
        extract("registry", "ActorStateQueueKernel", "ActorStateQueueCommit",
                "ActorSelectCategory", "ActorFinishCategory"),
        extract("scripted_controller", "ActorControllerActualRead", "ActorControllerActualCommit",
                "ActorControllerRouteEmptyEnter"),
        extract("locomotion_select", "ActorLocomotionState"),
        extract("map_route", "ActorMapCriticalLimit"),
        extract("custom_select", "ActorCustomScriptQueue", "ActorCustomRequested", "ActorCustomSet", "ActorCustomStack",
                "ActorCustomCriticalTransition"),
        extract("custom_visit", "ActorCustomCriticalTimeout"),
        TEST,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "custom.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "custom.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "custom.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

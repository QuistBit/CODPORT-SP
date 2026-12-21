"""Verify live vehicle contacts against the registered trigger and map queue."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define MAX_CLIENTS 2
#define MAX_GENTITIES 32
#define GSC_SESSION_ERROR_CAP 128
#define GSC_EVENT_ENTITY 1
typedef float vec3_t[3];
typedef struct {unsigned slot,generation;uint64_t epoch;} GscEntityRef;
typedef struct {int kind;GscEntityRef entity;} GscEventValue;
typedef struct entity_s {
 int inuse,spawnflags,nextthink;
 float wait,random;
 const char *classname;
 struct {int contents;}r;
 void(*touch)(void);
 void(*think)(struct entity_s*);
 struct entity_s*activator;
}gentity_t;
typedef struct {
 struct {vec3_t origin;}record;
 struct {struct {vec3_t mins,maxs;}firstModelBounds;}topology;
} Row;
typedef struct {struct {GscEntityRef owner;}q;Row*row;} GscVehicleMethodLease;
static gentity_t g_entities[MAX_GENTITIES];
static struct {int time,num_entities;} level;
static struct {int integer;} g_debugMove;
static unsigned gen[MAX_GENTITIES];
static int session,*gscTestSession=&session;
static uint64_t gscTestId=81;
static int linked,active,map,match,count,fail,changes,steps,randomReady,draws;
static int emitted[20],receiver[20],source[20],contacts,dead;
static uint32_t randomValue;
static void G_Printf(const char*fmt,...){(void)fmt;}
static void multi_wait(gentity_t *e){e->nextthink=0;}
static void G_FreeEntity(gentity_t*e){e->inuse=0;dead++;}
static void player(void){}
static int GscVehicleRef(const GscEntityRef*x,const GscEntityRef*y){return !memcmp(x,y,sizeof(*y));}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){
 unsigned i=(unsigned)(e-g_entities);
 *out=(GscEntityRef){i,gen[i],91};return e->inuse&&i<MAX_GENTITIES&&gen[i];
}
static int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*b){
 return linked&&b->epoch==91&&b->slot==4&&b->generation==gen[4]&&g_entities[4].inuse;
}
static int GscVehicleMethodCurrent(GscVehicleMethodLease*l){
 return active&&l->q.owner.slot==2&&l->q.owner.generation==gen[2]&&l->q.owner.epoch==91;
}
static int GscMapTriggerSelected(void){return map;}
static int G_Cod1RngOwnerReady(void){return randomReady;}
static int G_Cod1RngDraw15(uint32_t*val){*val=randomValue;draws++;if(changes==7)gen[4]++;return randomReady&&fail!=6;}
static int trap_EntitiesInBox(vec3_t lo,vec3_t hi,int*ids,int cap){
 assert(cap==MAX_GENTITIES && lo[0]==-39 && hi[2]==55);
 ids[0]=ids[1]=4;
 if(changes==1)lo[0]++;
 return count;
}
static int trap_EntityContact(vec3_t lo,vec3_t hi,const gentity_t*brush){
 assert(lo[0]==-61 && lo[2]==3 && hi[1]==46 && brush==g_entities+4);
 contacts++;
 if(changes==2)gen[4]++;
 if(changes==3)hi[1]++;
 return match;
}
static int issue(const GscEntityRef*recv,const GscEntityRef*src,int type){
 assert(steps<20);receiver[steps]=recv->slot;source[steps]=src->slot;emitted[steps++]=type;
 if(changes==4&&steps==1)gen[4]++;
 if(changes==5&&steps==2)gen[2]++;
 if(changes==6&&steps==3)g_entities[4].random=1;
 return steps!=fail;
}
static int gsc_session_notify_entity_with_payload(int*s,uint64_t id,const GscEntityRef*r,
 const char*n,const GscEventValue*v,int num,int*awake,char*err,size_t cap){
 assert(s==gscTestSession&&id==gscTestId&&num==1&&v->kind==GSC_EVENT_ENTITY);
 assert(!strcmp(n,"touch") && err && cap>1);*awake=(fail==5?-1:0);
 return issue(r,&v->entity,1);
}
static int GscMapTriggerOffer(const GscEntityRef*r,const GscEntityRef*a,int fromVm){
 assert(!fromVm);return issue(r,a,2);
}
@BRIDGE@
static GscVehicleMethodLease l={.q.owner={2,1,91}};
static Row row={.record.origin={1,2,3},.topology.firstModelBounds={{-62,-40,0},{62,44,150}}};
static gentity_t*reset(void){
 gentity_t*e=g_entities+4;
 memset(g_entities,0,sizeof(g_entities));memset(gen,0,sizeof(gen));gen[2]=gen[4]=1;
 level.time=10100;level.num_entities=5;
 l.row=&row;map=active=linked=count=match=randomReady=1;
 randomValue=16384;dead=steps=contacts=changes=draws=fail=0;
 e->wait=.5f;e->random=.125f;e->inuse=1;e->spawnflags=24;e->r.contents=8;e->classname="trigger_multiple";
 return e;
}
static void verify(int start){
 assert(steps==start+3);
 assert(receiver[start]==4&&source[start]==2&&emitted[start]==1);
 assert(receiver[start+1]==2&&source[start+1]==4&&emitted[start+1]==1);
 assert(receiver[start+2]==4&&source[start+2]==2&&emitted[start+2]==2);
}
int main(void){
 int i;
 gentity_t*e=reset();
 assert(GscVehicleTouches(&l));verify(0);
 assert(e->activator==g_entities+2&&e->think==multi_wait&&e->nextthink==10600&&draws==1);
 level.time+=50;assert(GscVehicleTouches(&l));verify(3);
 assert(draws==1&&e->nextthink==10600);
 level.time=10600;run_due(e);assert(!e->nextthink);
 randomValue=0;assert(GscVehicleTouches(&l));verify(6);assert(e->nextthink==10975&&draws==2);
 for(i=16;i<32;i++){
  e=reset();e->spawnflags=i;if(!(i&8))e->touch=player;
  e->wait=(i%2)?-1.0f:0.0f;assert(GscVehicleTouches(&l));verify(0);
  assert(!draws&&!e->touch&&e->nextthink==10200&&e->think==G_FreeEntity);
  assert(GscVehicleTouches(&l)&&steps==3&&contacts==1);
  level.time=10199;run_due(e);assert(!dead);
  level.time++;run_due(e);assert(dead==1&&!e->inuse);
 }
 e=reset();level.time=16777217;e->wait=.5f;assert(GscVehicleTouches(&l));
 level.time+=499;run_due(e);assert(e->nextthink==level.time+1);
 ++level.time;run_due(e);assert(!e->nextthink);
 e=reset();match=0;assert(GscVehicleTouches(&l)&&contacts==1&&!steps&&!e->nextthink);
 e=reset();count=0;assert(GscVehicleTouches(&l)&&!contacts&&!steps);
 e=reset();count=2;assert(!GscVehicleTouches(&l)&&!contacts&&!steps);
 e=reset();match=-1;assert(!GscVehicleTouches(&l)&&contacts==1&&!steps);
 e=reset();active=0;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();linked=0;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();map=0;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();e->r.contents=0;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();e->classname="trigger_damage";assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();e->spawnflags=8;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();e->think=G_FreeEntity;e->nextthink=123;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();e->nextthink=123;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();randomReady=0;assert(!GscVehicleTouches(&l)&&!steps);
 e=reset();level.time=INT_MAX-40;assert(!GscVehicleTouches(&l)&&!e->nextthink);
 e=reset();e->wait=1e20f;assert(!GscVehicleTouches(&l)&&!e->nextthink);
 for(i=1;i<=7;i++){
  e=reset();changes=i;assert(!GscVehicleTouches(&l)&&!e->activator&&!e->nextthink);
  assert(steps==((i<=3)?0:(i<=6)?i-3:3));
 }
 for(i=1;i<=6;i++){
  if(i==4)continue;
  e=reset();fail=i;assert(!GscVehicleTouches(&l)&&!e->nextthink&&!e->activator);
  assert(steps==(i==5?1:i==6?3:i));
 }
 puts("PASS paired touches, activator, repeated queue, 16 vehicle channels, integer delay, one-shot, stale contact and timer rejection");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    frame = (GAME / "gsc_host/g_cod1_vehicle_frame.inc").read_text(encoding="utf-8")
    main = (GAME / "g_main.c").read_text(encoding="utf-8")
    tick = main[main.index("    /* A vehicle enters the multiple"):main.index("    if (ent->think==G_Cod1NativeDamageTriggerThink)")]
    code = CHECK.replace("@BRIDGE@", frame[frame.index("/* 11E10"):frame.index("static int GscVehicleRootZero")] +
                         "\n#define G_Cod1MapEntities() 1\nstatic void run_due(gentity_t *ent){\n" + tick + "}\n")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "bridge.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "bridge.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "bridge.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

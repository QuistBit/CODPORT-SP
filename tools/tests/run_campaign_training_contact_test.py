"""Exercise Training state 9 beside a registered grenade, including both native area calls."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_native_grenade.h"
#include "g_cod1_player_lifetime.h"
#include "gsc_host/foley_state9_brushes.h"

level_locals_t level;
vmCvar_t g_debugMove;
gentity_t g_entities[MAX_GENTITIES];
static int cod1EntityActive=1;
static uint64_t cod1EntityEpoch=19;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
typedef struct {GscEntityRef ref;} C1GrenadeForecastOwner;
static C1GrenadeForecastOwner nativeGrenadeForecasts[MAX_GENTITIES];
@OWNERS@

typedef struct {gentity_t *entity;int now;struct {GscEntityRef entity;} lease;} C1ControllerOperation;
enum {ACTOR=80, SHOT=233, SECOND=234};
static int list[]={ACTOR,SHOT,SECOND},listed=2,passes,changeAt,fault;
static C1ControllerOperation op;
static int ActorControllerCurrent(void *o){return o==&op;}
static int G_Cod1TeleportEffectCurrent(const GscEntityRef *r){return 0;}
static int TrainingRigReceiverCurrent(const GscEntityRef *r,uint64_t serial){return 0;}
static int TrainingState9Brush(C1ControllerOperation *o,const gentity_t *e,unsigned team,GscEntityRef *r,int *n){return 0;}
static int G_Cod1TowerDamageBrushCurrent(const GscEntityRef *r){return 0;}
int G_Cod1PlayerLifetimeRead(const GscEntityRef *r,cod1PlayerLifetime_t *life){return 0;}
int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t *life){return 0;}
void QDECL G_Printf(const char *fmt,...){}
void trap_Cvar_VariableStringBuffer(const char *name,char *value,int bytes){
 assert(!strcmp(name,"sv_mapChecksum")&&bytes>=12);
 strcpy_s(value,bytes,"-1596928511");
}
int trap_EntitiesInBox(const vec3_t low,const vec3_t high,int *slots,int capacity){
 assert(capacity>=listed&&low[0]==4273.f&&high[1]==-4965.f);
 memcpy(slots,list,listed*sizeof(*slots));return listed;
}
int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t *q,int *slots,int capacity,int *count){
 assert(capacity==MAX_GENTITIES&&passes<2);
 assert(q->contentsMask==(passes?0x800000u:0x80000u));
 *count=0;
 if(++passes==changeAt)switch(fault){
  case 1:slots[0]=SHOT;*count=1;break;
  case 2:g_entities[SHOT].r.contents=CONTENTS_TRIGGER;break;
  case 3:nativeGrenadeForecasts[SHOT].ref.generation=++cod1EntityGeneration[SHOT];break;
  case 4:nativeGrenadeForecasts[SECOND].ref.epoch=0;break;
 }
 return COD1_SPATIAL_OK;
}
@CONTACTS@
static void touch(gentity_t *a,gentity_t *b,trace_t *t){}
static void use(gentity_t *a,gentity_t *b,gentity_t *c){}
static int check(void){
 GscEntityRef hit={0};
 passes=0;
 int ok=ActorState9Contacts(&op,2,&hit);
 assert(!hit.epoch);
 return ok;
}
static void launch(int slot){
 gentity_t *e=g_entities+slot;
 memset(e,0,sizeof(*e));e->s.number=slot;e->inuse=e->r.linked=qtrue;
 e->classname="grenade";e->s.eType=ET_MISSILE;e->clipmask=0x0280e091;
 e->s.pos.trType=TR_GRAVITY;e->nextthink=14000;
 ++cod1EntityGeneration[slot];
 assert(G_Cod1EntityCapture(e,&nativeGrenadeForecasts[slot].ref));
}
int main(void){
 level.num_entities=SECOND+1;level.maxclients=1;level.time=11700;
 op.entity=g_entities+ACTOR;op.now=level.time;
 op.lease.entity=(GscEntityRef){19,ACTOR,1};
 VectorSet(op.entity->r.currentOrigin,4313.f,-5005.f,-87.9f);
 launch(SHOT);
 gentity_t *e=g_entities+SHOT,valid=*e;
 assert(check()&&passes==2);
#define BAD(field,value) do{e->field=value;assert(!check()&&!passes);*e=valid;}while(0)
 BAD(s.eType,ET_GENERAL);BAD(s.number,SECOND);BAD(inuse,qfalse);BAD(r.linked,qfalse);
 BAD(classname,NULL);BAD(classname,"rocket");BAD(freeAfterEvent,qtrue);BAD(unlinkAfterEvent,qtrue);
 BAD(takedamage,qtrue);BAD(touch,touch);BAD(use,use);BAD(client,(gclient_t*)e);BAD(r.bmodel,qtrue);
 BAD(r.contents,CONTENTS_TRIGGER);BAD(r.contents,CONTENTS_BODY);BAD(r.contents,CONTENTS_SOLID);
#undef BAD
 ++cod1EntityGeneration[SHOT];assert(!check());launch(SHOT);
 ++nativeGrenadeForecasts[SHOT].ref.epoch;assert(!check());launch(SHOT);
 ++op.lease.entity.epoch;assert(!check());--op.lease.entity.epoch;
 listed=3;list[2]=SHOT;assert(!check());list[2]=SECOND;
 launch(SECOND);assert(check()&&passes==2);
 for(changeAt=1;changeAt<=2;changeAt++)for(fault=1;fault<=4;fault++){
  launch(SHOT);launch(SECOND);
  assert(!check()&&passes==changeAt);
 }
 puts("PASS Training state 9 grenade contacts, stale allocations, slot reuse and both area masks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    entity = (host / "g_cod1_entity_host.c").read_text(encoding="utf-8")
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    flight = (ROOT / "src/game/g_cod1_native_grenade_forecast.inc").read_text(encoding="utf-8")
    tail = (host / "foley_state9_tail.inc").read_text(encoding="utf-8")

    def function(source, name):
        start = source.index(name)
        return source[start:source.index("\n}", start) + 2]

    owners = "\n".join([
        function(entity, "int G_Cod1EntitySameAllocation("),
        function(entity, "int G_Cod1EntityCapture("),
        function(registry, "static int ActorRefEqual("),
        function(flight, "static C1GrenadeForecastOwner *NativeGrenadeForecastOwner("),
        function(flight, "static int NativeGrenadeRegistered("),
        function(flight, "int G_Cod1NativeGrenadeFrameRef("),
    ])
    contacts = tail[tail.index("static int TrainingContactRefused("):tail.index("/* The record writes")]
    code = CHECK.replace("@OWNERS@", owners).replace("@CONTACTS@", contacts)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/qcommon"), "target.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

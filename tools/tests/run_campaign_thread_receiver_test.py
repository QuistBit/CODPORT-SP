"""Exercise live script thread receiver selection and revalidation on reused slots."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {MAX_GENTITIES=32, ET_INVISIBLE=3, SVF_NOCLIENT=1, CONTENTS_TRIGGER=8, COD1_TURRET_WIRE_VERSION=6};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef owner;uint64_t serial;int(*current)(const GscEntityRef*,uint64_t);} GscEntityExecutionCertificate;
typedef struct {uint64_t completion;} cod1PlayerLifetime_t;
typedef struct {int modelIndex;} C1TRecord;
typedef struct {int birth,kind,present;GscEntityRef entity;} C1PathEntityRecord;
typedef struct {
 int client,spawnflags,use;
 const char*classname;
 void (*touch)(void);
 struct {int linked,bmodel,contents,svFlags;}r;
 struct {int eType,modelindex,cod1TurretVersion;uint32_t cod1TurretGeneration,cod1TurretEpochLo,cod1TurretEpochHi;}s;
}gentity_t;
static struct {int spawning,restarted;}level;
static uint64_t cod1TurretResourceEpoch;
static int cod1EntityReady=1,cod1TurretAnimatedSkeleton=1,g_cod1MapEntities=1;
static int cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static gentity_t g_entities[MAX_GENTITIES];
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static GscEntityRef cod1LookAtRefs[MAX_GENTITIES],live;
static unsigned char cod1LookAtOwned[MAX_GENTITIES];
static C1TRecord turret={53};
static int role,foreign,checks;
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 ++checks;
 if(!r||memcmp(r,&live,sizeof(live))){++foreign;return 0;}
 return r->slot<MAX_GENTITIES&&r->epoch&&r->generation;
}
static int validate(void*u,const GscEntityRef*r){assert(!u);return G_Cod1EntitySameAllocation(r);}
struct Host{int(*validate)(void*,const GscEntityRef*);};
static struct Host*G_Cod1EntityHost(void){static struct Host h={validate};return &h;}
static void G_Cod1TriggerMultipleTouch(void){}
static int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*r){return role==1&&G_Cod1EntitySameAllocation(r);}
static C1TRecord*TurretFind(const GscEntityRef*r){return role==0&&G_Cod1EntitySameAllocation(r)?&turret:NULL;}
static int TurretBodyClass(const C1TRecord*t,const char*s){return t==&turret&&!strcmp(s,"misc_mg42");}
#define ActorMapAvailable() 1
#define G_Cod1MapEntities() g_cod1MapEntities
#define ActorGoalBuffers(...) 1
#define ScriptThreadPlayerRead(...) 0
#define PlayerNativePlayer(...) 0
#define G_Cod1VehicleThreadRead(...) 0
#define G_Cod1TurretFactoryThreadRead(...) 0
#define ActorThreadResolve(...) 0
static int other(const GscEntityRef*r,uint64_t serial){return 0;}
#define ScriptThreadPlayerCurrent other
#define TrainingRigReceiverCurrent other
#define G_Cod1UseThreadCurrent other
#define G_Cod1DamageTriggerThreadCurrent other
#define ScriptModelThreadCurrent other
#define G_Cod1PlacedModelThreadCurrent other
#define ScriptBrushThreadCurrent other
#define G_Cod1BspHealthThreadCurrent other
typedef struct {
 int (*turret_current)(const GscEntityRef*,uint64_t);
 int (*touch_current)(const GscEntityRef*,uint64_t);
 int (*placed_model_current)(const GscEntityRef*,uint64_t);
} GscReadOnlyContext;
@CALLS@
static void setup(unsigned generation,int kind){
 live=(GscEntityRef){UINT64_C(0x1234567887654321),7,generation};
 cod1TurretResourceEpoch=live.epoch;
 gentity_t*e=g_entities+7;
 memset(e,0,sizeof(*e));
 e->classname=role==0?"misc_mg42":role==1?"trigger_multiple":"trigger_lookat";
 e->s.modelindex=53;e->s.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
 e->s.cod1TurretGeneration=generation;e->s.cod1TurretEpochLo=(uint32_t)live.epoch;
 e->s.cod1TurretEpochHi=(uint32_t)(live.epoch>>32);
 e->s.eType=ET_INVISIBLE;e->r.linked=e->r.bmodel=1;e->r.contents=CONTENTS_TRIGGER;e->r.svFlags=SVF_NOCLIENT;
 if(role==1)e->touch=G_Cod1TriggerMultipleTouch;
 cod1PathEntities[7]=(C1PathEntityRecord){3,kind,role==1,live};
 cod1LookAtOwned[7]=role==2;cod1LookAtRefs[7]=live;
}
static int resolve(const GscEntityRef*r,GscEntityExecutionCertificate*c){
 return ScriptThreadResolve(NULL,r,c,NULL,0);
}
int main(void){
 int count=0;
 GscReadOnlyContext context={0};
 G_Cod1BindReadOnlyBspReceivers(NULL);
 G_Cod1BindReadOnlyBspReceivers(&context);
 assert(context.turret_current==ScriptThreadTurretCurrent&&
        context.touch_current==G_Cod1TouchThreadCurrent&&
        context.placed_model_current==G_Cod1PlacedModelThreadCurrent&&!checks);
 for(role=0;role<3;role++)for(unsigned i=0;i<512;i++){
  const int kind=i&1?2:14;
  setup(i==511?UINT32_MAX:i+1,kind);
  GscEntityRef ref=live,stale;
  GscEntityExecutionCertificate c={0},before={0},out;
  checks=foreign=0;
  assert(resolve(&ref,&c)&&!foreign&&checks>0);
  assert(!memcmp(&c.owner,&ref,sizeof(ref))&&c.serial==ref.generation&&
         c.current==(role==0?ScriptThreadTurretCurrent:role==1?G_Cod1TouchThreadCurrent:G_Cod1SignThreadCurrent));
  assert(c.current(&ref,c.serial)&&!foreign);
  assert(!c.current(&ref,c.serial+1)&&!c.current(&ref,0));
  for(unsigned j=0;j<4;j++){
   stale=ref;
   if(!j)stale.generation^=1;
   if(j==1)stale.epoch^=1;
   if(j==2)stale.epoch^=UINT64_C(1)<<32;
   if(j==3)stale.slot=MAX_GENTITIES;
   assert(!c.current(&stale,stale.generation)&&!c.current(&stale,c.serial));
   memset(&before,0x55,sizeof(before));memcpy(&out,&before,sizeof(out));
   assert(!resolve(&stale,&out)&&!memcmp(&out,&before,sizeof(before)));
  }
  level.spawning=1;assert(!c.current(&ref,c.serial));level.spawning=0;
  level.restarted=1;assert(!c.current(&ref,c.serial));level.restarted=0;
  if(role==0)g_entities[7].s.cod1TurretEpochHi++;
  if(role==1)cod1PathEntities[7].entity.generation++;
  if(role==2)cod1LookAtRefs[7].epoch++;
  assert(!c.current(&ref,c.serial)&&!resolve(&ref,&out));
  setup(i+9,kind);
  assert(!c.current(&ref,c.serial)&&!c.current(&live,c.serial)&&!resolve(&ref,&out));
  assert(resolve(&live,&out)&&out.current(&live,out.serial));
  ++count;
 }
 printf("PASS %d thread receivers, no foreign probes, stale epochs, generations, slot, serial, body and reuse checked\n",count);
 return 0;
}
"""


def source():
    def function(path, signature):
        text = path.read_text(encoding="utf-8")
        start = text.index(signature)
        return text[start:text.index("\n}", start) + 2]

    host = GAME / "gsc_host"
    calls = [
        function(host / "g_cod1_entity_host.c", "static int ScriptThreadTurretCurrent(const GscEntityRef *ref,"),
        function(GAME / "g_spawn.c", "int G_Cod1TouchThreadCurrent("),
        function(ROOT / "src/game/g_cod1_trigger_lookat.inc", "static int Cod1LookAtSame("),
        function(GAME / "g_trigger.c", "int G_Cod1SignThreadCurrent("),
        function(host / "g_cod1_script_thread_authority.inc", "static int ScriptThreadResolve("),
        function(host / "g_cod1_script_thread_authority.inc", "void G_Cod1BindReadOnlyBspReceivers("),
    ]
    return CHECK.replace("@CALLS@", "\n".join(calls))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "receiver.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "receiver.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "receiver.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

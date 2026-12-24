"""Check SetAimAnims and animMode stores against the current map controller."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_immediate_host.inc"

FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define G_Printf printf
#include "bg_cod1_actor_immediate14.h"
/* animation methods */
typedef struct { unsigned ordinal, runtime; } Binding;
typedef Binding GscAnimationLengthRequest;
typedef struct {unsigned actorIndex;struct {unsigned slot;} entity;} cod1ActorLease_t;
typedef struct {
 int method,precision_bits,rounding,now_ms;
 unsigned scalar_bits[3],runtime_identity,catalog_identity;
 char notify[64];
 struct { unsigned slot,generation; } entity;
 Binding animation[6];
} GscActorAnimationRequest;
typedef struct {
 unsigned sentinel,aimNodes154[6],aimNodesRuntime,aimNodesCatalog,aimNodesSet;
 uint32_t nativeMode264,orientAngles138[3];
 struct {struct {uint32_t cell0134;} allocation;} defaults;
 struct { struct { unsigned nativeEntityFlags; } entity; } nativeData;
} cod1ActorRecord_t;
typedef struct { int sentinel; } gentity_t;
typedef struct { unsigned used,runtime,catalog,revision; } C1GARecord;
typedef struct { cod1ActorRecord_t actor;gentity_t entity;C1GARecord graph; } C1MapInitialSnapshot;
typedef struct { unsigned revision; } C1MapSetReview;
typedef struct {
 const GscActorAnimationRequest*q;
 cod1ActorLease_t lease;
 int (*current)(void*); void*ctx;
} C1ActorMapCommand;
static C1MapSetReview*cod1MapReview;
static C1GARecord cod1GenericActors[2];
static cod1ActorRecord_t cod1Actors[2];
static gentity_t g_entities[4];
static struct { int busy; } cod1GenericOperation,cod1ActorImmediateOperation;
static struct { int integer; } g_debugMove;
static GscActorAnimationRequest q;
static int scenario,consumed,calls;
enum { COD1_ACTOR_CAPACITY=2, C1GA_COUNT=17 };
static unsigned cod1GenericMapOwner=3;
static unsigned cod1GenericReceipt,cod1NativeAnimEnabled,cod1NativeDObjEnabled;
static struct { int busy; } cod1ActorAnimationMotionOperation;
static struct { int used; } cod1ActorAnimationMotions[2];
static int G_Cod1ActorPlacedMapDataCurrent(unsigned*b,unsigned n){
 return b==&cod1GenericMapOwner&&n==16&&!cod1GenericReceipt&&scenario!=19&&!(scenario==20&&calls);
}
static int ActorControllerForeignMutationAllowed(void){return scenario!=27&&!(scenario==28&&calls);}
static int ActorMapReviewOwner(C1ActorMapCommand*m,C1MapSetReview*r,int finish){
 if(!finish)r->revision=cod1GenericActors[1].revision;
 return m->q==&q&&r->revision==7&&scenario!=1+finish;
}
static int ActorMapPathCommandCurrent(C1ActorMapCommand*m,int take){
 if(m->q!=&q||consumed||scenario==3+take)return 0;
 consumed+=take;return 1;
}
static int ActorGenericBinding(const Binding*b,unsigned rt){return rt==b->runtime&&b->ordinal<100;}
/* The reserved path has its own integration test in prediction_reserve. */
static int G_Cod1ActorReserveSettled(void){return 1;}
static int ActorMapPredictionEdit(C1ActorMapCommand*m){abort();return 0;}
static int ActorMapReviewCore(C1ActorMapCommand*m,C1MapSetReview*r,int finish){abort();return 0;}
/* registration */
static int current(void*x){
 assert(x==&q&&cod1MapReview&&cod1GenericOperation.busy);
 ++calls;
 if(scenario==5)cod1Actors[1].sentinel++;
 if(scenario==6)cod1GenericActors[1].revision++;
 if(scenario==7)g_entities[3].sentinel++;
 if(scenario==8)q.animation[4].ordinal++;
 if(scenario==17)cod1Actors[1].nativeMode264=4;
 if(scenario==18)cod1Actors[1].nativeData.entity.nativeEntityFlags^=8;
 return scenario!=9;
}
int main(void){
 unsigned i;
 C1ActorMapCommand m={&q,{1,{3}},current,&q};
 for(scenario=0;scenario<31;scenario++){
  memset(&q,0,sizeof(q));memset(cod1Actors,0,sizeof(cod1Actors));
  cod1GenericActors[1]=(C1GARecord){1,2,3,7};
  q.method=GSC_ACTOR_ANIMATION_AIM_NODES;q.precision_bits=53;q.runtime_identity=2;q.catalog_identity=3;
  for(i=0;i<6;i++)q.animation[i]=(Binding){42-i,2};
  if(scenario==10)q.precision_bits=24;
  if(scenario==11)q.rounding=1;
  if(scenario==12)q.notify[0]='x';
  if(scenario==13)q.method=3;
  if(scenario==14)q.runtime_identity++;
  if(scenario==15)q.catalog_identity++;
  if(scenario==16)cod1GenericActors[1].used=0;
  if(scenario>=17&&scenario<23)q.animation[scenario-17].runtime++;
  if(scenario>=23&&scenario<29)q.animation[scenario-23].ordinal=0;
  if(scenario==29)q.scalar_bits[2]=1;
  if(scenario==30)cod1ActorImmediateOperation.busy=1;
  calls=consumed=0;
  assert(ActorMapPathFields(&m)==(scenario==0));
  assert(!cod1MapReview&&!cod1GenericOperation.busy&&!cod1Actors[0].aimNodesSet);
  assert(consumed==(scenario==0)&&cod1Actors[1].aimNodesSet==(scenario==0));
  if(!scenario){
   assert(calls==1&&cod1Actors[1].aimNodesRuntime==2&&cod1Actors[1].aimNodesCatalog==3);
   assert(!ActorMapPathFields(&m)&&calls==1);
  }
  for(i=0;i<6;i++)assert(cod1Actors[1].aimNodes154[i]==(scenario?0:42-i));
 }
 puts("PASS six ordered aim declarations, single use and 30 refused variants");
 cod1ActorImmediateOperation.busy=0;
 for(unsigned k=0;k<5;k++)for(scenario=0;scenario<=29;scenario++){
  const char*names[]={"none","gravity","nogravity","angle deltas","nophysics"};
  const unsigned modes[]={0,4,6,3,8};
  cod1ActorRecord_t*a=cod1Actors+1;
  memset(&q,0,sizeof(q));memset(cod1Actors,0,sizeof(cod1Actors));
  cod1GenericActors[1]=(C1GARecord){1,2,3,7};
  a->nativeMode264=9;a->nativeData.entity.nativeEntityFlags=0x10005;
  q.method=GSC_ACTOR_ANIMATION_ANIM_MODE;q.precision_bits=53;
  q.runtime_identity=2;q.catalog_identity=3;strcpy(q.notify,names[k]);
  if(scenario==10)q.precision_bits=24;
  if(scenario==11)q.rounding=1;
  if(scenario==12)memset(q.notify,'X',sizeof(q.notify));
  if(scenario==13)q.method=3;
  if(scenario==14)q.runtime_identity++;
  if(scenario==15)q.catalog_identity++;
  if(scenario==16)cod1GenericActors[1].used=0;
  if(scenario==21)q.scalar_bits[0]=1;
  if(scenario==22)q.animation[2].ordinal=4;
  cod1NativeAnimEnabled=scenario==23;
  cod1NativeDObjEnabled=scenario==24;
  cod1ActorAnimationMotionOperation.busy=scenario==25;
  cod1ActorAnimationMotions[1].used=scenario==26;
  cod1GenericReceipt=scenario==29;
  calls=consumed=0;
  assert(ActorMapPathFields(&m)==(scenario==0));
  assert(!cod1MapReview&&!cod1GenericOperation.busy&&!cod1Actors[0].nativeMode264&&!a->aimNodesSet);
  assert(consumed==(scenario==0));
  assert(a->nativeMode264==(!scenario?modes[k]:scenario==17?4:9));
  assert(a->nativeData.entity.nativeEntityFlags==(!scenario&&modes[k]!=8?5:scenario==18?0x1000d:0x10005));
  if(!scenario)assert(calls==1&&!ActorMapPathFields(&m)&&calls==1);
 }
 puts("PASS five map modes, entity flags, single use and 145 refused variants");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = HOST.read_text(encoding="utf-8")
    start = source.index("static void ActorStoreAimNodes(")
    end = source.index("static int ActorImmediateInvokeCore(", start)
    motion = HOST.with_name("g_cod1_actor_animation_motion.inc").read_text(encoding="utf-8")
    modes = motion[motion.index("static int ActorModeNumber("):motion.index("extern int MapModeSessionTake(")]
    registry = HOST.with_name("g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    first = registry.index("typedef struct {int known144,tick;")
    last = registry.index(";", registry.index("static C1AIRecord cod1ActorImmediate[", first)) + 1
    route = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    review = route[route.index("static int ActorMapPathReview("):route.index("static int ActorMapPathApply(")]
    header = (HOST.parents[1] / "cod1_gsc/gsc_fixture.h").read_text(encoding="utf-8")
    enum = header.index("enum {GSC_ACTOR_ANIMATION_CLEAR=")
    fixture = FIXTURE.replace("/* animation methods */", header[enum:header.index("};", enum) + 2])
    fixture = fixture.replace("/* registration */", "\n".join((registry[first:last], review, modes, source[start:end])))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "registration.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        *flags, "/I", ROOT / "src/game", "registration.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "registration.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

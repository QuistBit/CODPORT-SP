"""Exercise the path-bound GAME sight call at the paired ENGINE boundary."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "cod1_spatial.h"
typedef struct {unsigned actorIndex,sentientIndex;struct {unsigned slot;} entity;} Lease;
typedef struct {Lease lease;int valid,direction,tick;float origin[3];} C1ActorEyeCache;
typedef struct {
 uint32_t nativeVisibilityQueriesF0;
 struct {struct {uint32_t word[6];} row[3];} observations;
} cod1ActorRecord_t;
typedef struct {cod1ActorRecord_t *before,*stage;} C1ControllerOperation;
typedef struct {cod1ActorRecord_t actor;} Path;
typedef struct {C1ControllerOperation*owner;Path*path;} Perception;
typedef struct {
 int queryIssued,now;
 Lease observer,target;
 cod1ActorRecord_t actor;
 Perception*update;
} C1ActorSight;
static cod1ActorRecord_t cod1Actors[2];
static C1ActorSight*cod1Sight;
static int mutate,calls,check,first;
static int local,changed;
static int ActorSightSynchronous(const C1ActorSight*o){return o==cod1Sight&&local;}
static uint32_t expected;
static int ActorVisibilityBinding(cod1ActorRecord_t*a,const Lease*t){
 assert(a==cod1Actors+1&&t==&cod1Sight->target);
 return mutate!=2;
}
static int ActorSightCurrent(C1ActorSight*o){
 ++check;
 return o==cod1Sight&&!changed&&!(mutate==1&&check==1)&&!(mutate==9&&check==2);
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int previous,int*result){
 C1ActorSight*o=cod1Sight;
 assert(o->queryIssued&&!calls++);
 assert(o->actor.nativeVisibilityQueriesF0==expected);
 assert(cod1Actors[1].nativeVisibilityQueriesF0==expected);
 assert(o->update->path->actor.nativeVisibilityQueriesF0==expected);
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->passEntity[0]==17&&!q->passEntity[1]&&q->contentsMask==0x0280d003);
 assert(q->start[2]==71&&q->end[1]==45&&previous==first);
 if(mutate==7)q->start[1]++;
 if(mutate==8)o->queryIssued=0;
 if(mutate==12)changed=1;
 *result=mutate==6?-2:first;
 return mutate==5?COD1_SPATIAL_OK+1:COD1_SPATIAL_OK;
}
#include "g_cod1_actor_point_sight.inc"
int main(void){
 int n=0,fails=0;
 for(int route=0;route<3;route++)for(first=-1;first<=2;first++)for(mutate=0;mutate<13;mutate++){
  Path path={0};
  Perception p={0,&path};
  C1ActorSight o={0};
  C1ActorEyeCache eye={0};
  float end[3]={10,45,19};
  uint32_t hit=12345,start=first<0?UINT32_MAX:98;
  calls=check=changed=0;cod1Sight=&o;expected=start+1;local=route==1;
  o.observer.actorIndex=1;o.observer.entity.slot=17;o.target.sentientIndex=2;
  o.now=3000;o.update=&p;
  eye.lease=o.observer;eye.valid=eye.direction=1;eye.tick=o.now;eye.origin[2]=71;
  if(mutate==3)eye.tick--;
  if(mutate==4)eye.lease.actorIndex--;
  if(mutate==10)eye.direction=0;
  if(mutate==11)o.queryIssued=1;
  cod1Actors[1].nativeVisibilityQueriesF0=start;
  memcpy(&cod1Actors[1].observations.row[2].word[4],&first,4);
  path.actor=o.actor=cod1Actors[1];
  /* route 0 has no proof. Route 1 starts local and route 2
   * loses its local classification before entering the query. */
  int held=route!=0;
  int ok=(!held||ActorSightCurrent(&o))&&ActorSightQuery(&o,&eye,end,&hit,held);
  if(!mutate){
   assert(ok&&hit==(uint32_t)first&&calls==1&&check==2+(route==2));
   assert(!ActorSightQuery(&o,&eye,end,&hit,0)&&calls==1);
   ++n;
  }else{
   assert(!ok&&hit==12345);
   int sent=(mutate>=5&&mutate<=9)||mutate==12;
   if(route==2&&mutate==9)sent=0;
   assert(calls==sent);++fails;
  }
  assert(cod1Actors[1].nativeVisibilityQueriesF0==(calls?expected:start));
  assert(!memcmp(&cod1Actors[1],&path.actor,sizeof(path.actor)));
  assert(!memcmp(&o.actor,&path.actor,sizeof(o.actor)));
 }
 printf("PASS moving observer=%d refusals=%d counter wrap and one trace per scan\n",n,fails);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    sample = sight[sight.index("static int ActorSightSample("):sight.index("static int ActorSpawnSight(")]
    # Only the local arithmetic may separate a post-fog check from the trace.
    fog = sample[sample.index(' why="fog";'):sample.index(' why="changed owner";')]
    assert fog.index("G_Cod1DirectFogVisibility(&fog)") < fog.index("held=ActorSightSynchronous(o)")
    assert fog.index("held=ActorSightSynchronous(o)") < fog.index("!ActorSightCurrent(o)")
    assert fog.index("!ActorSightCurrent(o)") < fog.index("required=ActorSightRequired(")
    assert fog.index("required=ActorSightRequired(") < fog.index("!ActorSightQuery(o,&eye,end,&hit,held)")
    assert sight.count("ActorSightQuery(") == 1
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "sight.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(HOST),
                        "sight.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "sight.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

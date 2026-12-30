"""Fresh, zero-extent Actor sight requests on the paired Windows campaign ABI."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"
TEST = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#include <stdio.h>
#include "cod1_spatial.h"
typedef float vec3_t[3];
typedef struct {unsigned slot;} GscEntityRef;
typedef struct {GscEntityRef entity;} cod1ActorLease_t;
typedef struct {vec3_t origin;} cod1NativeGrenadeForecast_t;
typedef struct {struct {vec3_t currentOrigin;}r;float splashRadius;} gentity_t;
typedef enum {COD1_ACTOR_GRENADE_UNAVAILABLE=-1,COD1_ACTOR_GRENADE_UNDEFINED,
 COD1_ACTOR_GRENADE_READY} cod1ActorGrenadeResult_t;
typedef struct {GscEntityRef viewer;cod1ActorLease_t actor;} ActorTeleportCall;
typedef struct {GscEntityRef viewer;cod1ActorLease_t *source;} ActorSpawnQuery;
enum { ENTITYNUM_NONE=1023 };
static gentity_t g_entities[4];
static int calls,reply,status,stale,valid=1;
static cod1SpatialTraceQuery_t got;
static int trap_Cod1SpatialPointSight(const cod1SpatialTraceQuery_t*q,int old,int*out){
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&old==0);
 for(int j=0;j<3;j++)assert(!q->mins[j]&&!q->maxs[j]);
 got=*q;calls++;
 if(stale==1)((cod1SpatialTraceQuery_t*)q)->contentsMask=3;
 if(stale==2)g_entities[1].r.currentOrigin[1]+=1;
 if(stale==3)g_entities[2].splashRadius+=1;
 if(stale!=4)*out=reply;
 return status;
}
#include "g_cod1_actor_point_blocked.h"
#define VectorCopy(s,d) memcpy((d),(s),sizeof(vec3_t))
#define VectorCompare(a,b) (!memcmp((a),(b),sizeof(vec3_t)))
static int C1AG_FiniteVector(const vec3_t v){return isfinite(v[0])&&isfinite(v[1])&&isfinite(v[2]);}
static int ActorGrenadeObservationCurrent(const cod1ActorLease_t*a,const GscEntityRef*m,
 const GscEntityRef*l,const vec3_t o,int time){
 return valid&&a->entity.slot==1&&m->slot==2&&l->slot==3&&o[0]==9&&time==150;
}
static int ActorSpawnQueryCurrent(const ActorSpawnQuery*q){return valid;}
static int ActorTeleportLocal(const ActorTeleportCall*c){return valid!=2;}
static int ActorTeleportCurrent(const ActorTeleportCall*c){return valid;}
/* providers */
int main(void){
 cod1ActorLease_t actor={{1}};
 GscEntityRef missile={2},launcher={3};
 cod1NativeGrenadeForecast_t forecast={{10,20,30}};
 ActorSpawnQuery spawn={{0},&actor};
 ActorTeleportCall teleport={{0},{{1}}};
 vec3_t pos={9,11,12},target={6,2,1};
 int codes[]={0,-1,1,23,31,INT_MAX};
 int b,count;
 cod1SpatialTraceQuery_t q={0};
 g_entities[2].splashRadius=100;
 VectorCopy(forecast.origin,g_entities[1].r.currentOrigin);
 g_entities[1].r.currentOrigin[2]=150;
 status=COD1_SPATIAL_OK;
#define DANGER() ActorGrenadePositionDanger(&actor,&missile,&launcher,pos,&forecast,150)
 for(int i=0;i<6;i++){
  reply=codes[i];
  assert(DANGER()==(i?COD1_ACTOR_GRENADE_UNDEFINED:COD1_ACTOR_GRENADE_READY));
  assert(got.contentsMask==0x11&&got.passEntity[0]==1&&got.passEntity[1]==ENTITYNUM_NONE);
  assert(got.start[0]==10&&got.start[1]==20&&got.start[2]==66&&got.end[2]==186);
  b=-1;assert(ActorTeleportSight(&teleport,pos,target,&b)&&b==!!reply);
  assert(got.contentsMask==1&&got.passEntity[0]==0&&got.passEntity[1]==1);
  assert(VectorCompare(got.start,pos)&&VectorCompare(got.end,target));
  b=-1;assert(ActorSpawnSample(&spawn,pos,target,&b)&&b==!!reply);
  assert(got.contentsMask==1&&got.passEntity[0]==0&&got.passEntity[1]==1);
  assert(VectorCompare(got.start,pos)&&VectorCompare(got.end,target));
 }
 count=calls;assert(count==18);
 g_entities[1].r.currentOrigin[2]=150.01f;
 assert(DANGER()==COD1_ACTOR_GRENADE_UNDEFINED&&calls==count);
 g_entities[1].r.currentOrigin[2]=150;
 for(int k=0;k<6;k++){
  memset(&q,0,sizeof(q));b=19;
  if(k<3)q.mins[k]=-1;else q.maxs[k-3]=1;
  assert(!ActorPointBlocked(&q,&b)&&b==19&&calls==count);
 }
 reply=-2;
 assert(DANGER()==COD1_ACTOR_GRENADE_UNAVAILABLE);
 reply=0;status=COD1_SPATIAL_STALE;
 assert(DANGER()==COD1_ACTOR_GRENADE_UNAVAILABLE);
 b=-1;assert(!ActorTeleportSight(&teleport,pos,target,&b)&&b==-1);
 assert(!ActorSpawnSample(&spawn,pos,target,&b)&&b==-1);
 status=COD1_SPATIAL_OK;
 for(stale=1;stale<=4;stale++){
  assert(DANGER()==COD1_ACTOR_GRENADE_UNAVAILABLE);
  g_entities[1].r.currentOrigin[1]=20;g_entities[2].splashRadius=100;
 }
 stale=0;valid=0;
 assert(DANGER()==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!ActorSpawnSample(&spawn,pos,target,&b)&&!ActorTeleportSight(&teleport,pos,target,&b));
 valid=2;count=calls;assert(!ActorTeleportSight(&teleport,pos,target,&b)&&calls==count);
 puts("PASS 18 Actor point sight calls, grenade range and masks, spawn and teleport samples, stale and failed traces");
 return 0;
}
"""


def function(path, name):
    text = path.read_text(encoding="utf-8")
    start = text.index(name)
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    bodies = "\n".join((
        function(HOST / "g_cod1_actor_grenade.inc", "static cod1ActorGrenadeResult_t ActorGrenadePositionDanger("),
        function(HOST / "g_cod1_actor_teleport.inc", "static int ActorTeleportSight("),
        function(GAME / "gsc_host/g_cod1_actor_spawn_factory.inc", "static int ActorSpawnSample("),
    ))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "sight.c").write_text(TEST.replace("/* providers */", bodies), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME), "/I" + str(HOST), "sight.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "sight.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

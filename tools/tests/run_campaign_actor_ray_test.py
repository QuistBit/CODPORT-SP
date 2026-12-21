"""Exercise the campaign Actor ray with isolated traces and advancing owners."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_dropped_item.h"
#include "bg_cod1_actor_bullet14.h"
#include "gsc_actor_hit14.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
#include "bg_cod1_bullet_priority14.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_turret_shot.h"
vmCvar_t g_knockback;
static gclient_t client;
typedef struct { int mapEye; GscEntityRef entity; } C1ALCall;
typedef struct { int kind,serial,actorIndex,sentientIndex; GscEntityRef entity; } cod1ActorLease_t;
typedef struct {
 int alive,nativeDataInitialized,modelBusy,modelMethodBusy;
 struct { struct { int takedamage; } entity; } nativeData;
 struct { int linked,busy; } spatial;
 struct { int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary; } dobj;
} cod1ActorRecord_t;
enum { COD1_ACTOR_LEASE_ACTOR=1, COD1_ACTOR_LEASE_PLAYER=2 };
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {int team;}defaults;} cod1Sentients[1];
static int calls,mode,rifle,valid,fence;
static cod1ActorLease_t lease,player;
static cod1SpatialActorKey_t key;
static int ActorLeaseValid(const cod1ActorLease_t*l){return valid&&!memcmp(l,&lease,sizeof(lease));}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){assert(ActorLeaseValid(l));return key;}
static int ActorLookFence(C1ALCall*c){return fence;}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*out){
 if(t!=g_entities&&t!=g_entities+71)return 0;
 *out=t==g_entities?player.entity:lease.entity;return 1;
}
static int TurretShotSentient(const GscEntityRef*r,cod1ActorLease_t*l,int*team){
 assert(!r->slot);*l=player;*team=2;return 1;
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 assert(r->slot==71);*l=lease;return 1;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 int n=calls++;
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->owner==(n==0?72:n==1?71:0)&&q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->start[0]==n*10&&q->end[0]==100);
 assert(q->priorities[0]==1&&q->priorities[1]==(rifle?9:3)&&q->priorities[10]==(rifle?5:3)&&
        q->priorities[17]==3&&!q->priorities[18]&&!q->priorities[19]);
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 out->trace.fraction=0.1f;
 out->trace.entityNum=n==0?71:n==1?0:ENTITYNUM_WORLD;
 out->trace.endpos[0]=(float)((n+1)*10);
 if(!n){
  out->part.kind=COD1_LOCATION_BOX;out->part.model=2;out->part.bone=9;
  out->part.actor=key;out->part.topology=13;
  switch(mode){
  case 1:out->part.bone=10;break;
  case 2:out->part.model=3;break;
  case 3:out->part.topology++;break;
  case 4:out->part.actor.generation++;break;
  case 5:out->part.actor.slot=72;break;
  case 6:out->trace.fraction=NAN;break;
  case 7:out->bytes--;break;
  case 8:return COD1_SPATIAL_STALE;
  case 9:cod1Sentients[0].defaults.team=2;break;
  case 10:cod1Actors[0].alive=0;break;
  case 11:cod1Actors[0].spatial.busy=1;break;
  case 12:cod1Actors[0].nativeData.entity.takedamage=0;break;
  case 13:cod1Actors[0].dobj.busy=1;break;
  case 14:out->trace.startsolid=1;break;
  case 15:out->part.kind=0;break;
  case 16:out->part.kind=3;break;
  }
 }else if(n==1){
  if(mode==17)valid=0;
  if(mode==18)cod1Sentients[0].defaults.team=2;
  if(mode==19)cod1Actors[0].dobj.summary.topologySerial++;
  if(mode==20)fence=0;
 }
 return COD1_SPATIAL_OK;
}
@RAY@
int main(void){
 level.num_entities=73;g_knockback.value=1000;
 lease.entity.slot=71;lease.entity.epoch=5;lease.entity.generation=3;
 lease.kind=COD1_ACTOR_LEASE_ACTOR;lease.serial=8;
 key.slot=71;key.epoch=5;key.generation=3;key.lease=8;
 player.serial=1;player.kind=COD1_ACTOR_LEASE_PLAYER;player.entity.epoch=5;
 g_entities[0].client=&client;g_entities[0].takedamage=qtrue;
 g_entities[0].health=600;client.ps.origin[0]=20;
 for(rifle=0;rifle<=1;rifle++)for(mode=0;mode<=20;mode++){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;
  trace_t trace={0};int stage=0,ok;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  cod1ActorRecord_t*a=cod1Actors;
  memset(a,0,sizeof(*a));calls=0;valid=fence=1;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  a->nativeDataInitialized=a->alive=a->spatial.linked=a->dobj.present=a->nativeData.entity.takedamage=1;
  a->dobj.summary.topologySerial=13;a->dobj.summary.boneCount=10;a->dobj.summary.modelCount=3;
  cod1Sentients[0].defaults.team=1;
  C1B14TraceRequest(&q,72,rifle,start,end);
  ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage);
  assert(ok==!mode&&g_entities[0].health==600);
  if(!mode){
   assert(calls==2+rifle&&v.allies==1&&v.damage==125&&v.after.remaining==475);
   assert(ActorBulletContactCurrent(&v)&&trace.entityNum==(rifle?ENTITYNUM_WORLD:0));
   g_entities[0].flags++;assert(!ActorBulletContactCurrent(&v));g_entities[0].flags--;
   a->modelBusy=1;assert(!ActorBulletContactCurrent(&v));
  }
 }
 puts("PASS 2 player hits through an ally, 40 refused owners, poses, teams and trace replies");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    a = source.index("typedef struct {\n cod1ActorLease_t player;")
    b = source.index("static int ActorBulletTrace(")
    code = CHECK.replace("@RAY@", source[a:source.index("\n}", b) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

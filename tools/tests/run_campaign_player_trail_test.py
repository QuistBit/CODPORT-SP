"""Exercise player eye samples across release from a moving attachment."""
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
#include <math.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "g_cod1_player_trail.h"

typedef struct {uint32_t epoch,slot,generation;} GscEntityRef;
typedef struct {GscEntityRef born;struct {GscEntityRef entity;uint64_t completion;} receipt;uint64_t connection;} C1PlayerLife;
typedef struct {playerState_t ps;int cameraPortal;} Client;
typedef struct {Client*client;int health;struct {vec3_t currentOrigin;} r;} gentity_t;
static C1PlayerLife cod1PlayerLife[1];
static gentity_t g_entities[2];
static struct {int time;} level;
static vmCvar_t g_playerTrailTime,g_reloading;
static c1TrailOwner_t cod1TrailOwner;
enum {C1LINK_BOUND=1,C1LINK_DEAD_BOUND=5};
static int Cod1PlayerLifeRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int Cod1PlayerLifeCompleted(const GscEntityRef*r){return Cod1PlayerLifeRefEqual(r,&cod1PlayerLife->receipt.entity);}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return Cod1PlayerLifeCompleted(r)&&serial==cod1PlayerLife->connection;
}
static int registeredDead;
static int G_Cod1DeadPlayer(const gentity_t*e){return registeredDead&&e==g_entities;}
/* player trail */
int main(void){
 C1PlayerLife*p=cod1PlayerLife;
 Client player={0};
 playerState_t*ps=&player.ps;
 GscEntityRef ref={4,0,9};
 int stamp;
 vec3_t pos;
 g_playerTrailTime.integer=500;
 p->born=p->receipt.entity=ref;
 p->receipt.completion=42;p->connection=8;
 g_entities->client=&player;
 g_entities->r.currentOrigin[2]=24;
 ps->mins[2]=-24;ps->cod1EyeTarget=60;ps->cod1EyeHeight=60;
 ps->stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
 level.time=600;ps->commandTime=580;ps->cod1LinkMode=C1LINK_BOUND;
 assert(G_Cod1PlayerFreeTrail(g_entities,550)&&!cod1TrailOwner.epoch);
 assert(Cod1PlayerTrailRecord(p,&ref,ps));
 assert(G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp)&&!stamp);
 ps->cod1LinkMode=0;
 for(int i=1;i<=2000;i++){
  int oldTime=ps->commandTime;
  c1TrailOwner_t before=cod1TrailOwner;
  level.time+=500;
  ps->commandTime=level.time;
  g_entities->r.currentOrigin[0]=(float)i;
  assert(G_Cod1PlayerFreeTrail(g_entities,oldTime)&&!memcmp(&before,&cod1TrailOwner,sizeof(before)));
  level.time++;
  assert(G_Cod1PlayerFreeTrail(g_entities,ps->commandTime)&&!memcmp(&before,&cod1TrailOwner,sizeof(before)));
  ps->commandTime++;
  assert(G_Cod1PlayerFreeTrail(g_entities,oldTime));
  assert(G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp));
  assert(pos[0]==i-1&&pos[1]==0&&pos[2]==60&&stamp==level.time-501);
 }
 {
  c1TrailOwner_t before=cod1TrailOwner;
  const int lastLiveTime=level.time;
  ps->cod1EyeTarget=0;
  ps->pm_type=PM_FREEZE;
  level.time+=550;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  g_reloading.integer=RELOAD_SAVEGAME;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  g_reloading.integer=RELOAD_NEXTMAP_WAITING;
  for(int j=0;j<24;j++){
   level.time+=50;ps->commandTime+=50;
   assert(G_Cod1PlayerFreeTrail(g_entities,0)&&!memcmp(&before,&cod1TrailOwner,sizeof(before)));
  }
  ++p->born.generation;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  --p->born.generation;
  g_reloading.integer=RELOAD_ENDGAME;
  assert(G_Cod1PlayerFreeTrail(g_entities,0)&&!memcmp(&before,&cod1TrailOwner,sizeof(before)));
  g_reloading.integer=0;player.cameraPortal=1;
  assert(G_Cod1PlayerFreeTrail(g_entities,0)&&!memcmp(&before,&cod1TrailOwner,sizeof(before)));
  player.cameraPortal=0;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  ps->pm_type=PM_DEAD;
  ps->stats[STAT_COD1_EDGES]=0;
  ps->deadViewHeight=-16;
  ps->viewheight=36;
  ps->stats[STAT_HEALTH]=g_entities->health=-25;
  level.time+=550;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  registeredDead=1;
  g_entities->health=1;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  g_entities->health=-25;ps->stats[STAT_HEALTH]=1;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  ps->stats[STAT_HEALTH]=-25;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  ps->viewheight=-16;
  {
   int time=level.time;
   ps->cod1LinkMode=C1LINK_DEAD_BOUND;
   assert(!Cod1PlayerTrailRecord(p,&ref,ps));
   ps->cod1EyeTarget=60;ps->cod1EyeHeight=51;
   assert(!Cod1PlayerTrailRecord(p,&ref,ps));
   ps->stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
   ps->cod1EyeStart=1;assert(!Cod1PlayerTrailRecord(p,&ref,ps));ps->cod1EyeStart=0;
   ps->cod1LinkMode=0;assert(!Cod1PlayerTrailRecord(p,&ref,ps));
   ps->cod1LinkMode=C1LINK_DEAD_BOUND;
   assert(Cod1PlayerTrailRecord(p,&ref,ps));
   level.time+=550;ps->cod1EyeHeight=8;
   assert(Cod1PlayerTrailRecord(p,&ref,ps)&&G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp));
   assert(stamp==time&&pos[2]==51);
   level.time+=550;assert(Cod1PlayerTrailRecord(p,&ref,ps));
   assert(G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp)&&stamp==time+550&&pos[2]==8);
   cod1TrailOwner=before;level.time=time;
   ps->cod1LinkMode=0;ps->cod1EyeTarget=ps->stats[STAT_COD1_EDGES]=0;
  }
  for(int j=0;j<90;j++){
   int oldTime=ps->commandTime;
   level.time+=50;ps->commandTime=level.time;
   g_entities->r.currentOrigin[0]=3000.0f+j;
   assert(G_Cod1PlayerFreeTrail(g_entities,oldTime));
   if(j%11)assert(!memcmp(&before,&cod1TrailOwner,sizeof(before)));
   else{
    assert(cod1TrailOwner.record.last==level.time);
    assert(G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp));
    if(j)assert(pos[0]==3000.0f+j-11&&pos[1]==0&&pos[2]==8&&stamp==level.time-550);
     else assert(pos[0]==2000.0f&&pos[2]==60&&stamp==lastLiveTime);
    before=cod1TrailOwner;
   }
  }
  p->born.generation++;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  p->born=ref;
  ps->pm_type=PM_NORMAL;registeredDead=0;
  level.time+=550;
  ps->stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
  assert(!G_Cod1PlayerFreeTrail(g_entities,0));
  ps->stats[STAT_HEALTH]=g_entities->health=600;
  ps->cod1EyeTarget=60;
 }
 p->receipt.completion++;
 assert(!G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp));
 level.time+=550;
 assert(G_Cod1PlayerFreeTrail(g_entities,0));
 assert(G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp)&&!stamp);
 p->connection++;
 assert(!G_Cod1PlayerTrailPrevious(&ref,8,pos,&stamp));
 assert(!G_Cod1PlayerTrailPrevious(&ref,9,pos,&stamp));
 puts("PASS 2000 command pairs, frozen transition and camera, bound release, repeated input, 90 dead commands with timed eyes, respawn and allocation change");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    body = (GAME / "g_cod1_player_lifetime.inc").read_text(encoding="utf-8")
    a = body.index("static uint64_t cod1TrailConnection")
    code = CHECK.replace("/* player trail */", body[a:body.index("int G_Cod1LinkCommand(", a)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(GAME.parent / "qcommon"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

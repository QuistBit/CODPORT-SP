"""Exercise combat visibility misses after the ranked scan has used its trace on another actor."""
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
enum { COD1_SENTIENT_CAPACITY=4, C1PER14_WORDS=16, COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct {uint32_t epoch,slot,generation;} Ref;
typedef struct {Ref owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {uint32_t word[C1PER14_WORDS];} c1per14Row_t;
typedef struct {
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
 struct {c1per14Row_t row[COD1_SENTIENT_CAPACITY];} observations;
 uint32_t nativeVisibilityQueriesF0;
} cod1ActorRecord_t;
typedef struct {int enemyKnown;Ref enemy;struct {unsigned team;} defaults;} cod1SentientRecord_t;
typedef struct {
 struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} frame;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t sentient;
 int cover,interrupt;
} C1MapPathOperation;
typedef struct {C1MapPathOperation*path;} C1MapPerception;
typedef struct {cod1ActorLease_t observer;int frame,now;uint32_t queries;} C1VisibilityPlan;
typedef struct {
 const cod1ActorLease_t *owner;
 cod1ActorRecord_t *actor;
 const cod1SentientRecord_t *member;
 int now;
 C1MapPathOperation *operation;
} C1MapEngagement;
static struct {int time,framenum;} level;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static C1MapPathOperation op;
static cod1ActorLease_t owner,target;
static int cod1Sight,queries,change,validQuest,alive;
static float answer;
#define G_Printf printf
static int ActorRefEqual(const Ref*x,const Ref*y){return !memcmp(x,y,sizeof(*x));}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,&owner,sizeof(*l))||(alive&&!memcmp(l,&target,sizeof(*l)));
}
static int SentientLeaseForEntity(const Ref*r,cod1ActorLease_t*t){
 if(!alive||!ActorRefEqual(r,&target.entity))return 0;
 *t=target;return 1;
}
static int ActorMapPathSightSame(const C1MapPathOperation*c){
 return c==&op&&ActorLeaseValid(&c->frame.clock.owner.lease)&&validQuest&&
  !memcmp(&c->actor,cod1Actors,sizeof(c->actor))&&!memcmp(&c->sentient,cod1Sentients,sizeof(c->sentient));
}
static int ActorSpawnSight(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*err,size_t cap,
                           const C1MapPerception*update){
 cod1ActorRecord_t*a=cod1Actors;
 uint32_t*w=a->observations.row[t->sentientIndex].word;
 assert(!queries&&!cod1Sight&&err&&cap&&update->path==&op&&ActorMapPathSightSame(&op));
 assert(ActorLeaseValid(t)&&ActorRefEqual(&target.entity,&t->entity));
 assert(!memcmp(&p->observer,&owner,sizeof(owner))&&p->frame==level.framenum&&p->now==level.time);
 assert(p->queries==a->nativeVisibilityQueriesF0&&a->observations.row[3].word[2]==(uint32_t)level.time);
 ++queries;
 if(change==1)return 0;
 if(change!=9)++a->nativeVisibilityQueriesF0;
 a->observationTargets[t->sentientIndex]=(Cod1ObservationTarget){t->entity,t->serial};
 w[2]=(uint32_t)p->now;memcpy(w+1,&answer,sizeof(answer));
 if(change==2)validQuest=0;
 if(change==3)alive=0;
 if(change==4)w[2]--;
 if(change==5)a->observationTargets[t->sentientIndex].serial++;
 if(change==6)cod1Sight=1;
 if(change==7)op.sentient.enemy.generation++;
 if(change!=8)op.actor=*a;
 return 1;
}
enum { COD1_ACTOR_LEASE_PLAYER=1, YAW=1 };
typedef struct {float viewangles[3],leanf,height;} playerState_t;
typedef struct {playerState_t ps;} Client;
typedef struct {Client*client;struct {float currentOrigin[3];} r;} gentity_t;
typedef struct {int tick;} C1MapEyeRead;
typedef struct {cod1ActorLease_t lease;int valid,tick,direction;float origin[3],forward[3];} C1ActorEyeCache;
static gentity_t g_entities[600];
static C1ActorEyeCache cod1ActorEyes[4];
static int ActorGoalLease(const Ref*r,cod1ActorLease_t*out){
 return target.kind==COD1_ACTOR_LEASE_ACTOR&&SentientLeaseForEntity(r,out);
}
static int ActorMapEyeRead(const cod1ActorLease_t*t,int now,C1MapEyeRead*f,int verify){
 assert(!verify&&now==level.time);f->tick=now;
 return validQuest&&ActorLeaseValid(t);
}
static const gentity_t*G_Cod1CompletedLocalPlayer(void){return g_entities;}
static float BG_Cod1LeanEyeHeight(const playerState_t*p){return p->height;}
static int C1TeleportFinite(const float*p){return isfinite(p[0])&&isfinite(p[1])&&isfinite(p[2]);}
/* production */
static C1MapEngagement reset(unsigned team,unsigned index,uint32_t stamp){
 cod1ActorRecord_t*a=cod1Actors;
 float half=.5f;
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));memset(&op,0,sizeof(op));
 level.time=250050;level.framenum=4997;
 owner=(cod1ActorLease_t){{7,562,1},111,0,0,COD1_ACTOR_LEASE_ACTOR};
 target=(cod1ActorLease_t){{7,571,4},222,index,1,COD1_ACTOR_LEASE_ACTOR};
 op.frame.clock.owner.lease=owner;
 cod1Sentients[0].enemyKnown=1;cod1Sentients[0].enemy=target.entity;
 cod1Sentients[0].defaults.team=team;cod1Sentients[index].defaults.team=3-team;
 a->nativeVisibilityQueriesF0=UINT32_MAX;
 a->observations.row[3].word[2]=level.time;a->observations.row[3].word[4]=3234;
 if(stamp){
  a->observationTargets[index]=(Cod1ObservationTarget){target.entity,target.serial};
  a->observations.row[index].word[2]=stamp;
  memcpy(a->observations.row[index].word+1,&half,4);
 }
 op.actor=*a;op.sentient=cod1Sentients[0];
 cod1Sight=change=queries=0;validQuest=alive=1;
 return (C1MapEngagement){&owner,a,cod1Sentients,level.time,&op};
}
static void enemyEyes(void){
 Client player={0};
 float got[3],point[3];
 int count=0;
 for(unsigned i=0;i<4;i++)for(unsigned age=0;age<64;age++){
  C1ActorEyeCache*eye=cod1ActorEyes+i;
  cod1ActorLease_t copy;
  reset(1,1,0);target.actorIndex=i;level.time+=(int)age*50;
  copy=target;eye->lease=copy;eye->valid=eye->direction=1;eye->tick=level.time;
  eye->origin[0]=-1919.625f+age;eye->origin[1]=6087.375f;eye->origin[2]=53.125f;
  assert(ActorMapReacquireEye(&copy,got)&&!memcmp(got,eye->origin,12));
  assert(ActorMapReacquirePoint(&copy,point)&&point[0]==got[0]&&point[1]==got[1]&&point[2]==got[2]-16);
#define DENY_EYE(field,value) do{unsigned char prev[sizeof(field)];memcpy(prev,&field,sizeof(field)); \
 field=(value);got[0]=got[1]=got[2]=11;assert(!ActorMapReacquireEye(&copy,got)); \
 assert(got[0]==11&&got[1]==11&&got[2]==11);memcpy(&field,prev,sizeof(field));++count;}while(0)
  DENY_EYE(eye->tick,level.time-50);DENY_EYE(eye->tick,level.time+50);
  DENY_EYE(eye->valid,0);DENY_EYE(eye->direction,0);
  DENY_EYE(eye->origin[2],NAN);DENY_EYE(eye->origin[1],INFINITY);
  DENY_EYE(eye->lease.entity.generation,5);DENY_EYE(eye->lease.serial,0);
  DENY_EYE(eye->lease.sentientIndex,2);DENY_EYE(copy.actorIndex,4);
  DENY_EYE(copy.serial,1111);DENY_EYE(validQuest,0);DENY_EYE(alive,0);
  DENY_EYE(g_entities[571].client,&player);
#undef DENY_EYE
 }
 target=(cod1ActorLease_t){{7,0,1},987,0,0,COD1_ACTOR_LEASE_PLAYER};
 g_entities[0].client=&player;g_entities[0].r.currentOrigin[2]=11;player.ps.height=36;
 assert(ActorMapReacquirePoint(&target,point)&&point[2]==31&&point[1]==0);
 player.ps.leanf=1;assert(ActorMapReacquirePoint(&target,point)&&point[2]<31&&point[1]<-19);
 player.ps.leanf=2;assert(!ActorMapReacquirePoint(&target,point));
 g_entities[0].client=NULL;
 printf("PASS 256 current peer eyes and shot offsets, %d invalid peers, player and lean\n",count);
}
int main(void){
 enemyEyes();
 int total=0,bad=0;
 int ages[]={-1,0,1,249,250,251,1999,2000,2001,250050};
 int duration[]={0,250,2000};
 float values[]={0,.25f,.7f,1};
 for(unsigned team=1;team<=2;team++)for(unsigned j=1;j<=2;j++){
  cod1ActorLease_t result;
  C1MapEngagement c;
  float out;
  for(unsigned k=0;k<10;k++)for(int l=0;l<3;l++)for(int m=0;m<4;m++){
   int age=ages[k],latency=duration[l],ask=age>latency;
   c=reset(team,j,250050-age);answer=values[m];out=-1;
   assert(ActorMapCombatTarget(&c,latency,&result,&out)==(age>=0));
   assert(queries==ask&&out==(age<0?-1:ask?answer:.5f));
   assert(c.actor->nativeVisibilityQueriesF0==(ask?0:UINT32_MAX));
   assert(c.actor->observations.row[3].word[4]==3234);
   if(ask){
    assert(ActorMapCombatTarget(&c,latency,&result,&out)&&out==answer&&queries==1);
    assert(result.serial==target.serial&&ActorRefEqual(&result.entity,&target.entity));
   }
   ++total;
  }
  for(int i=1;i<=9;i++){
   c=reset(team,j,0);answer=0;out=-1;change=i;
   assert(ActorMapCombatTarget(&c,250,&result,&out)==(i==9));
   assert(queries==1&&out==(i==9?0:-1));
   if(i==9)assert(c.actor->nativeVisibilityQueriesF0==UINT32_MAX);
   else ++bad;
  }
#define DENY(expr) do{c=reset(team,j,0);out=-1;expr;assert(!ActorMapCombatTarget(&c,250,&result,&out)); \
 assert(!queries&&out==-1);++bad;}while(0)
  DENY(op.cover=1);DENY(op.interrupt=1);DENY(c.now++);DENY(cod1Sight=1);
  DENY(op.frame.clock.owner.lease.entity.generation++);
  DENY(validQuest=0);DENY(alive=0);DENY(op.sentient.enemy.generation++);
  DENY(c.actor->observationTargets[j].serial=99;op.actor=*c.actor);
  DENY(c.actor->observationTargets[j].owner=target.entity;op.actor=*c.actor);
  DENY(c.actor->observations.row[j].word[4]=1;op.actor=*c.actor);
  DENY(c.actor->observationTargets[j].owner=target.entity;c.actor->observationTargets[j].serial=target.serial;
       c.actor->observations.row[j].word[1]=0x7fc00000;op.actor=*c.actor);
  if(team==2){DENY(cod1Sentients[j].defaults.team=2);DENY(target.kind=1);}
#undef DENY
 }
 printf("PASS %d combat sight cases, %d refusals, empty and expired rows, reuse, trace wrap and no trace\n",total,bad);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    binding = (GAME / "gsc_host/g_cod1_actor_observation.inc").read_text(encoding="utf-8")
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    eyes = (GAME / "gsc_host/g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    spawn = (ROOT / "src/game/gsc_host/g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    code = []
    for source, name in [(binding, "ActorVisibilityBinding"), (combat, "ActorMapSightFraction"),
                         (sight, "ActorMapEnemySight"), (combat, "ActorMapCombatTarget"),
                         (spawn, "ActorSightPlayer"), (eyes, "ActorMapReacquireEye"),
                         (eyes, "ActorMapReacquirePoint")]:
        start = source.index("static int " + name + "(")
        code.append(source[start:source.index("\n}", start) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(CHECK.replace("/* production */", "\n".join(code)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

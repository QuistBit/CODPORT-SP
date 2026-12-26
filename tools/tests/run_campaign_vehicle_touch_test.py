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
 int inuse,spawnflags,nextthink,takedamage,damage,noise_index,timestamp;
 void *client;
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
static int linked,active,map,match,count,fail,changes,steps,randomReady,draws,actorMode,claim,linkThink;
static int G_Cod1TriggerLinkEnabled(const GscEntityRef*q){return q->slot==4&&linkThink;}
static int gscTestStopRequested,started=1;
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
static int damageOwner;
int G_Cod1PathTriggerRole(const GscEntityRef*q){
 if(q->slot==4&&gen[4]==q->generation&&linked&&g_entities[4].inuse&&
   g_entities[4].r.contents==0x405c0008u&&g_entities[4].classname&&
   !strcmp(g_entities[4].classname,"trigger_hurt"))return 16;
 return damageOwner&&q->slot==4&&gen[4]==q->generation&&g_entities[4].r.contents==0x40000000?5:0;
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
 if(changes==8&&steps==1)damageOwner=0;
 if(changes==9&&steps==1)started=0;
 if(changes==10&&steps==1)gen[0]++;
 if(changes==11&&steps==1)level.time++;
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
 assert(fromVm==actorMode);return issue(r,a,2);
}
static int world(void*ctx){return ctx==&active&&active&&gen[2]==1;}
int G_Cod1MapActorTriggerClaim(const GscEntityRef*a,uint64_t serial,int now,
 const GscEntityRef*b,int(*current)(void*),void*ctx){
 if(!actorMode||claim||a->slot!=2||b->slot!=4||serial!=71||now!=level.time||
    current!=world||!current(ctx))return 0;
 claim=1;return 1;
}
static int GscPlayerTriggerPhase(int*r){*r=started;return active;}
static int GscTestEventPlayerReady(const gentity_t*e,int use){return e==g_entities&&!use&&e->inuse;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 GscEntityRef now;
 return r->slot<MAX_GENTITIES&&G_Cod1EntityCapture(g_entities+r->slot,&now)&&GscVehicleRef(r,&now);
}
static int sounds,damage,protection,gscTestBusy;
enum {DAMAGE_NO_PROTECTION=0x40,MOD_TRIGGER_HURT=72};
static void G_Sound(gentity_t*e,int index){
 assert((e==g_entities||e==g_entities+2)&&index==37);
 assert(g_entities[4].timestamp>level.time&&g_entities[4].touch);sounds++;
 if(changes==12)gen[4]++;
}
static void G_Damage(gentity_t*e,gentity_t*source,gentity_t*attacker,void*dir,void*point,int amount,int flags,int mod){
 assert(e==g_entities&&source==g_entities+4&&source==attacker&&source->touch&&
        source->timestamp>level.time&&amount==10&&!dir&&!point&&mod==MOD_TRIGGER_HURT);
 assert((source->spawnflags&4)||sounds);
 damage+=amount;protection=flags;
 if(changes==13)gen[4]++;
}
@BRIDGE@
static GscVehicleMethodLease l={.q.owner={2,1,91}};
static Row row={.record.origin={1,2,3},.topology.firstModelBounds={{-62,-40,0},{62,44,150}}};
static gentity_t*reset(void){
 gentity_t*e=g_entities+4;
 memset(g_entities,0,sizeof(g_entities));memset(gen,0,sizeof(gen));gen[2]=gen[4]=1;
 level.time=10100;level.num_entities=5;
 l.row=&row;map=active=linked=count=match=randomReady=1;
 g_entities[2].inuse=1;claim=0;gen[0]=g_entities[0].inuse=started=1;
 randomValue=16384;dead=steps=contacts=changes=draws=fail=0;
 e->wait=.5f;e->random=.125f;e->inuse=1;e->spawnflags=24;e->r.contents=8;e->classname="trigger_multiple";
 return e;
}
static gentity_t*hurt(int flags){
 gentity_t*e=reset();
 actorMode=0;e->spawnflags=flags;e->r.contents=0x405c0008u;e->classname="trigger_hurt";
 e->damage=10;e->noise_index=37;e->touch=(flags&1)?NULL:player;
 sounds=damage=protection=gscTestBusy=0;
 g_entities[2].takedamage=g_entities[0].takedamage=1;g_entities[0].client=&started;
 return e;
}
static void hurtTests(void){
 gentity_t *e;
 for(int f=0;f<=63;f++){
  int due=10100+((f&16)?1000:100),once=!!(f&32),audible=!(f&4);
  e=hurt(f);
  assert(GscVehicleTouches(&l)&&contacts==1&&steps==2+!(f&1)&&damage==0);
  assert(receiver[0]==4&&source[0]==2&&receiver[1]==2&&source[1]==4);
  if(f&1){assert(!e->timestamp&&!sounds);continue;}
  assert(emitted[2]==2&&receiver[2]==4&&source[2]==2&&e->timestamp==due&&sounds==audible);
  assert(!!e->touch==!once&&G_Cod1GscTestHurtPlayer(e,g_entities)&&!damage&&steps==3);
  e=hurt(f);
  assert(G_Cod1GscTestHurtPlayer(e,g_entities)&&e->timestamp==due&&damage==10&&sounds==audible);
  assert(protection==((f&8)?DAMAGE_NO_PROTECTION:0)&&steps==1&&source[0]==0&&receiver[0]==4);
  assert(!!e->touch==!once);
  level.time=due-1;
  assert(GscVehicleTouches(&l)&&contacts==1&&steps==3&&sounds==audible&&!draws);
  level.time=due;
  assert(G_Cod1GscTestHurtPlayer(e,g_entities)&&damage==(once?10:20)&&steps==4-once);
 }
 e=hurt(0);started=0;
 assert(G_Cod1GscTestHurtPlayer(e,g_entities)&&damage==10&&!steps&&sounds==1);
 e=hurt(0);g_entities[0].takedamage=g_entities[2].takedamage=0;
 assert(G_Cod1GscTestHurtPlayer(e,g_entities)&&GscVehicleTouches(&l)&&steps==2&&!e->timestamp&&!damage&&!sounds);
 e=hurt(0);fail=1;
 assert(!G_Cod1GscTestHurtPlayer(e,g_entities)&&steps==1&&!damage&&!sounds&&!e->timestamp);
 e=hurt(0);gscTestBusy=1;
 assert(!G_Cod1GscTestHurtPlayer(e,g_entities)&&!steps&&!e->timestamp);
 e=hurt(32);changes=12;
 assert(!G_Cod1GscTestHurtPlayer(e,g_entities)&&e->touch&&steps==1&&sounds&&!damage);
 e=hurt(32);changes=13;
 assert(!G_Cod1GscTestHurtPlayer(e,g_entities)&&e->touch&&steps==1&&sounds&&damage==10);
 e=hurt(0);level.time=INT_MAX-1;
 assert(!G_Cod1GscTestHurtPlayer(e,g_entities)&&!e->timestamp&&!steps);
 e=hurt(0);fail=3;
 assert(!GscVehicleTouches(&l)&&steps==3&&!damage&&!e->timestamp&&!sounds);
 e=hurt(0);changes=6;
 assert(!GscVehicleTouches(&l)&&steps==3&&!damage&&!e->timestamp&&!sounds);
 puts("PASS 64 hurt channel flags, shared cooldown, real trigger source, filtered vehicle hit, stale publish");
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
 for(i=0;i<3;i++){
  e=reset();linkThink=1;randomReady=0;e->wait=(float)(i-1);
  assert(GscVehicleTouches(&l));verify(0);
  assert(GscVehicleTouches(&l));verify(3);
  assert(e->activator==g_entities+2&&!draws&&!e->think&&!e->nextthink);
  linkThink=0;
 }
 for(i=16;i<32;i++){
  e=reset();e->spawnflags=i;if(!(i&8))e->touch=player;
  if(i==16||i==24)e->classname="trigger_once";
  e->wait=(i%2||i==16||i==24)?-1.0f:0.0f;assert(GscVehicleTouches(&l));verify(0);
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
 for(i=0;i<512;i++){
  e=reset();e->classname="trigger_damage";e->spawnflags=i;e->r.contents=0x40000000;damageOwner=1;
  e->think=multi_wait;e->nextthink=12100;randomReady=0;
  assert(GscVehicleTouches(&l)&&steps==2&&contacts==1);
  assert(receiver[0]==4&&source[0]==2&&receiver[1]==2&&source[1]==4&&emitted[0]==1&&emitted[1]==1);
  assert(e->think==multi_wait&&e->nextthink==12100&&!e->activator&&!draws);
 }
 for(i=0;i<5;i++){
  e=reset();e->classname="trigger_damage";e->spawnflags=56;e->r.contents=0x40000000;
  damageOwner=i!=0;changes=i==1?2:i==2?4:i==3?5:i==4?8:0;
  assert(!GscVehicleTouches(&l)&&steps==(i<=1?0:i==3?2:1)&&!draws&&!e->activator);
 }
 damageOwner=0;
 puts("PASS 512 damage masks issue two touches only, 5 ownership changes refused");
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
 {
  GscEntityRef p={0,1,91},b={4,1,91};
  for(i=0;i<32;i++){
   e=reset();e->spawnflags=i;e->touch=player;e->wait=-1;e->classname="trigger_once";
   if(i&8){assert(!GscTestMultipleContact(&b,&p)&&!steps&&!e->nextthink);continue;}
   assert(GscTestMultipleContact(&b,&p)&&steps==1&&emitted[0]==2&&source[0]==0&&receiver[0]==4);
   assert(!draws&&!e->touch&&e->think==G_FreeEntity&&e->activator==g_entities);
   assert(!GscTestMultipleContact(&b,&p)&&steps==1);
   level.time+=99;run_due(e);assert(!dead);
   level.time++;run_due(e);assert(dead==1&&!e->inuse);
  }
  e=reset();e->spawnflags=0;e->touch=player;
  assert(GscTestMultipleContact(&b,&p)&&steps==1&&draws==1&&e->nextthink==10600);
  level.time+=50;assert(GscTestMultipleContact(&b,&p)&&steps==2&&draws==1&&e->nextthink==10600);
  level.time=10600;run_due(e);assert(!e->nextthink);
  e=reset();e->spawnflags=0;e->touch=player;started=0;e->wait=-1;e->classname="trigger_once";
  assert(GscTestMultipleContact(&b,&p)&&!steps&&!draws&&!e->touch&&e->nextthink==10200);
  for(i=0;i<10;i++){
   e=reset();e->spawnflags=0;e->touch=player;
   if(i==0)map=0;
   if(i==1)active=0;
   if(i==2)linked=0;
   if(i==3)gen[0]++;
   if(i==4)gen[4]++;
   if(i==5)randomReady=0;
   if(i==6)fail=1;
   if(i>6)changes=i+2;
   assert(!GscTestMultipleContact(&b,&p)&&!e->activator&&!e->nextthink&&!draws);
   assert(steps==(i>=6));
  }
  puts("PASS player activation before and after VM start, flag zero, idle timer and retired player");
 }
 actorMode=1;
 for(i=1;i<=4;i*=2)for(int mask=0;mask<=24;mask+=8){
  GscEntityRef sourceRef={2,1,91},brushRef={4,1,91};
  e=reset();e->spawnflags=mask|i;
  assert(G_Cod1MapActorTriggerOffer(&sourceRef,71,level.time,&brushRef,world,&active));
  assert(claim&&steps==1&&emitted[0]==2&&receiver[0]==4&&source[0]==2&&draws==1);
  assert(e->activator==g_entities+2&&e->think==multi_wait&&e->nextthink==10600);
  assert(!G_Cod1MapActorTriggerOffer(&sourceRef,71,level.time,&brushRef,world,&active));
  claim=0;level.time+=50;
  assert(G_Cod1MapActorTriggerOffer(&sourceRef,71,level.time,&brushRef,world,&active));
  assert(steps==2&&draws==1&&e->nextthink==10600);
  level.time=10600;run_due(e);assert(!e->nextthink);
  e=reset();e->spawnflags=mask|i;e->wait=-1;if(i==2)e->classname="trigger_once";
  if(!(mask&8))e->touch=player;
  assert(G_Cod1MapActorTriggerOffer(&sourceRef,71,level.time,&brushRef,world,&active));
  assert(steps==1&&draws==0&&!e->touch&&e->think==G_FreeEntity&&e->nextthink==10200);
  level.time+=100;run_due(e);assert(dead==1&&!e->inuse);
 }
 {
  GscEntityRef a={2,1,91},b={4,1,91};
  for(i=0;i<11;i++){
   e=reset();e->spawnflags=10;
   if(i==0)map=0;
   if(i==1)active=0;
   if(i==2)linked=0;
   if(i==3)gen[2]++;
   if(i==4)gen[4]++;
   if(i==5)randomReady=0;
   if(i==6)e->spawnflags=8;
   if(i==7)e->classname="trigger_damage";
   if(i==8)fail=1;
   if(i==9)changes=7;
   if(i==10)level.time=INT_MAX-40;
   assert(!G_Cod1MapActorTriggerOffer(&a,71,level.time,&b,world,&active));
   assert(steps==(i>=8)&&draws==(i>=9)&&!e->activator&&!e->nextthink);
  }
  e=reset();e->spawnflags=10;
  assert(!G_Cod1MapActorTriggerOffer(&a,71,level.time+1,&b,world,&active)&&!claim);
  assert(!G_Cod1MapActorTriggerOffer(&a,72,level.time,&b,world,&active)&&!claim);
  assert(!G_Cod1MapActorTriggerOffer(&a,71,level.time,&b,NULL,&active)&&!claim);
  assert(!steps&&!draws&&!e->activator);
 }
 hurtTests();
 puts("PASS actor queue, repeated activation with pending wait, consumed claim and one-shot timer");
 puts("PASS paired touches, activator, repeated queue, 16 vehicle channels, integer delay, one-shot, stale contact and timer rejection");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    frame = (GAME / "gsc_host/g_cod1_vehicle_frame.inc").read_text(encoding="utf-8")
    frame = frame.replace('#include "g_cod1_hurt_trigger.inc"',
                          (ROOT / "src/game/gsc_host/g_cod1_hurt_trigger.inc").read_text(encoding="utf-8"))
    main = (GAME / "g_main.c").read_text(encoding="utf-8")
    tick = main[main.index("    /* A player, actor or vehicle enters the multiple"):main.index("    if (ent->think==G_Cod1NativeDamageTriggerThink)")]
    host = (GAME / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    a = host.index("extern int G_Cod1MapActorTriggerClaim(")
    b = host.index("\n}", a) + 2
    code = CHECK.replace("@BRIDGE@", frame[frame.index("/* 11E10"):frame.index('#include "../../qcommon/cod1_native_start_origin.h"')] +
                         host[a:b] + "\n" +
                         host[host.rindex("typedef struct {", 0, host.index("} GscPlayerMultiple;")):
                              host.index("static int GscTestEntityEvent(")] +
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

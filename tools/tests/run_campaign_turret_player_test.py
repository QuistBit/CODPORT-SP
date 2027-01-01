"""Exercise player USE, ownership, arcs and shot timing on placed guns and scripted rifles."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_bipod.h"
#include "bg_cod1_turret_target.h"
#include "bg_cod1_turret_mount.h"
#include "bg_cod1_turret_constructor14.h"
#include "bg_cod1_turret_shot.h"
#include "bg_cod1_vehicle_ordnance.h"

typedef float vec3_t[3];
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
#define VectorSubtract(a,b,c) do{for(int j=0;j<3;j++)(c)[j]=(a)[j]-(b)[j];}while(0)
#define DotProduct(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
#define AngleVectors(a,f,r,u) do{float axes[3][3];C1TM_Axes(a,axes);VectorCopy(axes[0],f);}while(0)
#define Com_sprintf snprintf
#define G_Printf printf
enum {ENTITYNUM_WORLD=1022, ENTITYNUM_NONE=1023, PM_NORMAL=0, PMF_IGNORE_INPUT=2, PMF_LIMBO=4, TEAM_SPECTATOR=3,
 SURF_NOIMPACT=1, EV_COD1_TURRET_IMPACT=2, CI_NOMARKS=4, DAMAGE_NO_ARMOR=8, MOD_MACHINEGUN=16,
 STAT_HEALTH=0, STAT_COD1_MODE=1, COD1_VEHICLE_WEAPON=1<<14, COD1_TURRET_WEAPON=1<<7,
 PERS_HWEAPON_USE=0, BUTTON_ATTACK=1, WEAPON_READY=0};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int program;} cod1ActorBankOwner_t;
typedef struct {uint64_t completion;} cod1PlayerLifetime_t;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {
 int stats[2],pm_type,pm_flags,viewlocked,persistant[1],viewheight,weapon,weaponstate;
 int grenadeTimeLeft,weaponDelay,viewlocked_entNum,groundEntityNum;
 float origin[3],mins[3],maxs[3],viewangles[3];
} playerState_t;
typedef struct {
 playerState_t ps;
 int noclip;
 struct {int sessionTeam;} sess;
 struct {struct {int buttons;} cmd;} pers;
} gclient_t;
typedef struct {
 gclient_t*client;
 int active,melee,health,takedamage;
 struct {int ownerNum;vec3_t currentOrigin,currentAngles;} r;
 struct {int loopSound,otherEntityNum,otherEntityNum2,time2,cod1TurretTick,modelindex;} s;
} gentity_t;
typedef struct {float fraction;int entityNum,surfaceFlags;vec3_t endpos;} trace_t;
static struct {int time,previousTime,framenum,spawning,restarted;} level;
static struct {int integer;} g_debugMove;
static gentity_t g_entities[5];
static gclient_t client;
static int cod1EntityReady=1,linked,blocks,events,commands,packets,rays,impacts,damages;
static int rounds,links,drops,expireOnAllocate,cancelRound;
static uint64_t cod1EntityEpoch=13,cod1TurretFrameBusyEpoch;
static cod1ActorBankOwner_t cod1GenericMapOwner={29};
static cod1PlayerLifetime_t life;
static GscEntityRef player={13,0,9},gun={13,2,45},eventRef={13,3,47},victim={13,1,16};
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==cod1EntityEpoch&&(ActorRefEqual(r,&player)||ActorRefEqual(r,&gun)||
         ActorRefEqual(r,&eventRef)||ActorRefEqual(r,&victim));
}
static int TurretMapGunSelected(void){return cod1GenericMapOwner.program==29;}
static cod1PlayerLifetime_t G_Cod1PlayerLifetimeValue(const GscEntityRef*r){
 assert(ActorRefEqual(r,&player));return life;
}
#define G_Cod1PlayerLinkReady(r) (!linked)
#define G_Cod1EntityLinkPlayerBound(r) linked
#define G_Cod1TurretNavigationMask(r,m) (*(m)=0x200004u,!blocks)
#define ActorOverlap(a,n,b,m) ((uintptr_t)(a)<(uintptr_t)(b)+(m)&&(uintptr_t)(b)<(uintptr_t)(a)+(n))
#define ActorGoalBuffers(a,n,b,m,c,d) (!ActorOverlap(a,n,b,m))
@RECORD@
static C1TRecord cod1Turrets[C1T_CAPACITY];
static struct {C1TRecord rifle;} cod1ScriptedModels[C1T_CAPACITY];
static uint64_t factorySerial;
uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*ref){
 return !blocks&&ActorRefEqual(ref,&gun)?factorySerial:0;
}
static c1mrResource_t cod1TurretModel;
static uint64_t cod1TurretResourceEpoch;
@FIND@
@SHOT@
static gentity_t*TurretShotAllocate(const float point[3],GscEntityRef*out){
 assert(point[0]==91&&point[1]==8&&point[2]==32);
 g_entities[3].s.otherEntityNum2=ENTITYNUM_NONE;
 if(expireOnAllocate)++factorySerial;
 *out=eventRef;return g_entities+3;
}
static void TurretShotDrop(const GscEntityRef*r){
 assert((expireOnAllocate||cancelRound)&&ActorRefEqual(r,&eventRef));++drops;
}
static void TurretShotPacket(gentity_t*event,const C1TSRecord*s,int now,unsigned kind,
                             const float*p,const float*f,const float*u){
 assert(event==g_entities+3&&kind==C1TS_EVENT_SHOT&&now==level.time&&p[0]==91);
 assert(s->serial==(unsigned)packets+1&&s->loopRemaining==(factorySerial?0:300)&&s->lastFrame==now);
 assert(ActorRefEqual(&s->owner,&gun)&&(!factorySerial||rounds==packets+1));
 assert(fabsf(f[2])<.001f&&u[2]>.99f);
 ++packets;
}
static void trap_LinkEntity(gentity_t*e){
 assert(e==g_entities+3&&e->s.otherEntityNum2==0&&packets==links+1);++links;
}
static void trap_SendServerCommand(int slot,const char*command){
 assert(!slot&&!strcmp(command,"cod1turretview 2 0 170 -25 15 -18 36"));
 assert(events==commands*2+1);++commands;
}
#include "gsc_host/g_cod1_turret_player.inc"

/* Use the real C1VFire14_Launch and stop at the game's projectile allocator. */
#define G_COD1_WORLD_SHOT_H
static int G_Cod1TurretPlayerProjectile(const GscEntityRef*p,const GscEntityRef*weapon,int item,
                                       const C1VFire14Rocket*launch,int(*current)(void*),void*ctx){
 assert(ActorRefEqual(p,&player)&&ActorRefEqual(weapon,&gun)&&item==37&&factorySerial==74);
 assert(cod1TurretShotBusyEpoch==gun.epoch&&current(ctx)&&!G_Cod1TurretUseKey(p,NULL,1));
 assert(launch->baseTime==level.time-50&&launch->due==level.time+30000);
 assert(launch->origin[0]==91&&launch->origin[1]==8&&launch->origin[2]==32);
 assert(launch->velocity[0]==-10000&&launch->velocity[1]==0&&launch->velocity[2]==0);
 assert(launch->angles[0]==0&&launch->angles[1]==180&&launch->angles[2]==0);
 if(cancelRound){
  client.pers.cmd.buttons=0;
  assert(!current(ctx));
  return 0;
 }
 assert(packets==rounds&&links==rounds&&!rays&&!g_entities[2].s.loopSound);
 ++rounds;return 1;
}
#include "gsc_host/g_cod1_turret_player_projectile.inc"

int G_Cod1GscPlacedGunEvent(const cod1ActorBankOwner_t*bank,const GscEntityRef*ref,int now,int ownerChange){
 GscEntityRef answer={0};
 int enter=!(events&1);
 assert(bank==&cod1GenericMapOwner&&ActorRefEqual(ref,&gun)&&now==level.time&&ownerChange);
 if(factorySerial){
  assert(G_Cod1ScriptedTurretOccupant(ref,factorySerial,&answer));
  assert(!!answer.epoch==enter);
 }else assert(TurretPlayerOwnerCurrent(cod1Turrets,now,&answer)==enter);
 assert(!G_Cod1TurretUseKey(&player,enter?NULL:&gun,1));
 if(enter)assert(ActorRefEqual(&answer,&player)&&g_entities->r.ownerNum==2&&
                 g_entities[2].r.ownerNum==0&&client.ps.viewlocked_entNum==2);
 else assert(!cod1Turrets->actor.epoch);
 ++events;return 1;
}
static int Cod1PlayerLocationRay(gentity_t*p,const vec3_t start,const vec3_t end,const vec3_t aim,
                                 int weapon,int rifle,int*damage,vec3_t segment,trace_t*tr){
 assert(p==g_entities&&rifle==1&&*damage==37&&weapon==C1TS_WEAPON_CLASS);
 assert(packets==rays+1&&start[0]==91&&aim[0]<-.98f&&end[0]<start[0]-1000);
 assert(client.ps.weapon==23&&g_entities[2].s.loopSound);
 if(++rays==1)return 2;  /* Actor absorbed the entire shot. */
 *tr=(trace_t){.25f,rays==2?1:ENTITYNUM_WORLD,0,{17,8,32}};
 *damage=18;VectorCopy(start,segment);return 1;
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*out){
 assert(e==g_entities+1);*out=victim;return 1;
}
static gentity_t*G_TempEntity(float*at,int kind){
 assert(at[0]==17&&kind==EV_COD1_TURRET_IMPACT);
 memset(g_entities+4,0,sizeof(g_entities[4]));
 return g_entities+4;
}
static void G_Damage(gentity_t*other,gentity_t*source,gentity_t*attacker,float*dir,float*at,
                     int amount,int flags,int mod){
 assert(other==g_entities+1&&source==g_entities+2&&attacker==g_entities);
 assert(dir[0]<-.98f&&at[0]==17&&amount==18&&flags==DAMAGE_NO_ARMOR&&mod==MOD_MACHINEGUN);
 ++damages;
}
#define G_Cod1ActorShotActive() 1
#define CI_WriteEvent(s,tr,at,start,end,weapon,rifle) do { \
 assert((start)[0]==91&&(at)[0]==17&&(weapon)==C1TS_WEAPON_CLASS&&rifle==1);++impacts; \
 }while(0)
@RAY@
static void setup(void){
 C1TRecord*r=cod1Turrets;
 memset(&client,0,sizeof(client));memset(g_entities,0,sizeof(g_entities));
 memset(&cod1TurretPlayer,0,sizeof(cod1TurretPlayer));memset(r,0,sizeof(*r));
 memset(cod1TurretShots,0,sizeof(cod1TurretShots));
 memset(cod1ScriptedModels,0,sizeof(cod1ScriptedModels));factorySerial=0;
 rounds=links=drops=expireOnAllocate=cancelRound=0;
 level.previousTime=950;level.time=1000;level.framenum=20;
 events=commands=rays=packets=linked=blocks=impacts=damages=0;life.completion=42;
 g_entities[1].takedamage=1;
 cod1TurretShotEpoch=cod1EntityEpoch;
 r->used=1;r->owner=gun;r->placed.index=0;r->placed.weapon.fireMs=100;
 r->placed.weapon.script[0]='x';r->handler=12;r->tracking.flags=0x1003;
 r->config=(c1ttConfig_t){-25,15,-18,36,40,40};
 r->flash=(c1tpWorldFlash_t){{91,8,32},{-1,0,0}};r->pose.q[0][3]=1;
 cod1TurretShots->used=1;cod1TurretShots->rifle=1;cod1TurretShots->damage=37;
 cod1TurretShots->owner=gun;cod1TurretPlayer.distance[0]=46;
 g_entities->health=client.ps.stats[STAT_HEALTH]=100;g_entities->client=&client;
 g_entities->r.ownerNum=g_entities[2].r.ownerNum=client.ps.viewlocked_entNum=ENTITYNUM_NONE;
 g_entities[2].r.currentAngles[1]=170;
 g_entities[2].r.currentOrigin[2]=16;
 client.ps.origin[0]=45;client.ps.origin[1]=-8;client.ps.viewheight=36;
 client.ps.viewangles[1]=170;client.ps.maxs[0]=15;client.ps.mins[0]=-15;client.ps.weapon=23;
}
static void turn(void){
 level.previousTime=level.time;level.time+=50;level.framenum++;
 cod1TurretShots->lastFrame=cod1Turrets->poseTick=level.time;
 assert(TurretPlayerKey(cod1Turrets));
}
static void mount(void){
 GscEntityRef answer;
 assert(G_Cod1TurretUseKey(&player,&gun,0)&&!cod1TurretPlayer.pending.life);
 assert(G_Cod1TurretUseKey(&player,&gun,1)&&!G_Cod1TurretUseKey(&player,&gun,1));
 assert(TurretPlayerKey(cod1Turrets)&&!events&&!commands&&!cod1Turrets->actor.epoch);
 turn();
 assert(events==1&&commands==1&&TurretPlayerOwnerCurrent(cod1Turrets,level.time,&answer));
 assert(G_Cod1TurretUseKey(&player,NULL,0)&&!G_Cod1TurretUseKey(&player,&gun,0));
 assert(client.ps.stats[STAT_COD1_MODE]==COD1_TURRET_WEAPON&&client.ps.weapon==23);
}
static void detached(void){
 assert(!cod1Turrets->actor.epoch&&!cod1TurretPlayer.seat.life);
 assert(!(client.ps.stats[STAT_COD1_MODE]&COD1_TURRET_WEAPON));
 assert(g_entities->r.ownerNum==ENTITYNUM_NONE&&g_entities[2].r.ownerNum==ENTITYNUM_NONE);
 assert(client.ps.viewlocked_entNum==ENTITYNUM_NONE&&!G_Cod1TurretUseKey(&player,NULL,1));
}
static C1TRecord*rifleSetup(void){
 C1TRecord*r=&cod1ScriptedModels[3].rifle;
 setup();*r=*cod1Turrets;
 memset(cod1Turrets,0,sizeof(cod1Turrets));
 memset(cod1TurretShots,0,sizeof(cod1TurretShots));
 cod1TurretPlayer.distance[0]=0;
 factorySerial=r->playerSerial=74;
 r->modelIndex=g_entities[2].s.modelindex=5;
 r->poseTick=g_entities[2].s.cod1TurretTick=level.time;
 r->playerReach=46;r->playerSpeed=10000;r->playerItem=37;
 r->placed.weapon.fireMs=500;r->placed.weapon.script[0]=0;
 r->pose.bones=10;r->playerAim=1;r->pose.p[1][2]=14;
 return r;
}
static void rifleTurn(C1TRecord*r){
 level.previousTime=level.time;level.time+=50;level.framenum++;
 assert(TurretRifleKey(&gun));
 r->poseTick=g_entities[2].s.cod1TurretTick=level.time;
}
static void rifle(void){
 C1TRecord*r=rifleSetup();
 GscEntityRef answer;
 float c[3],lo[2],hi[2];
 uint32_t seed;
 assert(!TurretFind(&gun)&&TurretPlayerGun(&gun)==r&&G_Cod1TurretUsePoint(&gun,c)&&c[2]==30);
 ++factorySerial;
 assert(!G_Cod1TurretUsePoint(&gun,c)&&!G_Cod1TurretUseKey(&player,&gun,1));
 --factorySerial;
 ++r->modelIndex;assert(!G_Cod1TurretUseKey(&player,&gun,1));--r->modelIndex;
 r->playerAim=10;assert(!G_Cod1TurretUsePoint(&gun,c));r->playerAim=1;
 assert(G_Cod1TurretUseKey(&player,&gun,1));client.ps.origin[0]++;
 rifleTurn(r);assert(!cod1TurretPlayer.pending.life&&!r->actor.epoch&&!events&&!commands);detached();
 assert(G_Cod1TurretUseKey(&player,&gun,1));++life.completion;
 rifleTurn(r);assert(!cod1TurretPlayer.pending.life&&!r->actor.epoch&&!events&&!commands);detached();
 assert(G_Cod1TurretUseKey(&player,&gun,1)&&TurretRifleKey(&gun)&&!events&&!r->actor.epoch);
 rifleTurn(r);
 assert(events==1&&commands==1&&TurretPlayerAttached(r));
 assert(G_Cod1ScriptedTurretOccupant(&gun,factorySerial,&answer)&&ActorRefEqual(&answer,&player));
 assert(!G_Cod1ScriptedTurretOccupant(&gun,factorySerial+1,&answer));
 assert(G_Cod1TurretPlayerView(&player,c,lo,hi)&&c[1]==170&&lo[1]==-18&&hi[0]==15);
 assert(TurretRifleFire(&gun)&&!rounds);
 client.pers.cmd.buttons=BUTTON_ATTACK;
 seed=cod1TurretShotRandom.crt;
 ++factorySerial;
 assert(!G_Cod1TurretPlayerView(&player,c,lo,hi)&&!TurretRifleFire(&gun));
 --factorySerial;
 r->poseTick=level.previousTime;assert(TurretRifleFire(&gun)&&!rounds);r->poseTick=level.time;
 expireOnAllocate=1;
 assert(!TurretRifleFire(&gun)&&drops==1&&!cod1TurretShotBusyEpoch);
 --factorySerial;expireOnAllocate=0;cancelRound=1;
 assert(!TurretRifleFire(&gun)&&drops==2&&!cod1TurretShotBusyEpoch);
 assert(!rounds&&!r->playerShots&&!packets&&!links&&cod1TurretShotRandom.crt==seed&&
        cod1TurretPlayer.nextShot==level.time);
 cancelRound=0;client.pers.cmd.buttons=BUTTON_ATTACK;
 for(unsigned n=1;n<=2;n++){
  assert(TurretRifleFire(&gun)&&r->playerShots==n&&packets==n&&links==n&&rounds==n);
  C1TB_Draw(&seed);C1TB_Draw(&seed);
  assert(!g_entities[2].s.loopSound&&!cod1TurretShotBusyEpoch&&!rays&&
         cod1TurretPlayer.nextShot==level.time+500&&cod1TurretShotRandom.crt==seed);
  for(int elapsed=0;elapsed<500;elapsed+=50){
   assert(TurretRifleFire(&gun)&&rounds==n&&cod1TurretShotRandom.crt==seed);
   rifleTurn(r);
  }
 }
 assert(G_Cod1TurretUseKey(&player,NULL,1));rifleTurn(r);detached();
 assert(events==2&&commands==1&&!r->actor.epoch&&G_Cod1ScriptedTurretOccupant(&gun,factorySerial,&answer)&&!answer.epoch);
 assert(TurretRifleFire(&gun)&&rounds==2&&links==2&&client.ps.weapon==23);
 puts("PASS factory rifle, deferred USE, serial changes, cancelled launch, two 500 ms shots and exit");
}
int main(void){
 C1TRecord*r=cod1Turrets;
 c1ttState_t s={0};
 float c[3],lo[2],hi[2];
 GscEntityRef stale=gun;
 stale.generation++;
 setup();assert(!G_Cod1TurretUseKey(&player,&stale,1));
 cod1TurretResourceEpoch=gun.epoch;
 cod1TurretModel.skeleton.boneCount=r->pose.bones=4;
 strcpy(cod1TurretModel.skeleton.boneName[0],"tag_flash");
 strcpy(cod1TurretModel.skeleton.boneName[1],"tag_pivot");
 strcpy(cod1TurretModel.skeleton.boneName[2],"tag_aim");
 strcpy(cod1TurretModel.skeleton.boneName[3],"tag_aim_animated");
 r->pose.p[2][2]=12.875f;
 r->poseTick=g_entities[2].s.cod1TurretTick=level.previousTime;
 r->modelIndex=g_entities[2].s.modelindex=17;
 assert(G_Cod1TurretUsePoint(&gun,c)&&c[2]==28.875f);
 assert(!G_Cod1TurretUsePoint(&stale,c));
 r->poseTick=level.time;assert(!G_Cod1TurretUsePoint(&gun,c));
 g_entities[2].s.cod1TurretTick=level.time;assert(G_Cod1TurretUsePoint(&gun,c));
 r->poseTick=g_entities[2].s.cod1TurretTick=level.previousTime-1;
 assert(!G_Cod1TurretUsePoint(&gun,c));
 r->poseTick=g_entities[2].s.cod1TurretTick=level.time;
 r->modelIndex++;assert(!G_Cod1TurretUsePoint(&gun,c));
 r->modelIndex--;r->pose.bones=3;assert(!G_Cod1TurretUsePoint(&gun,c));
#define REFUSE(expr) do{setup();expr;assert(!G_Cod1TurretUseKey(&player,&gun,1)&&!events&&!cod1TurretPlayer.pending.life);}while(0)
 REFUSE(client.ps.weaponstate=2);REFUSE(client.ps.grenadeTimeLeft=100);
 REFUSE(client.ps.groundEntityNum=ENTITYNUM_NONE);REFUSE(client.ps.pm_flags=PMF_IGNORE_INPUT);
 REFUSE(client.ps.stats[STAT_COD1_MODE]=COD1_VEHICLE_WEAPON);REFUSE(linked=1);
 REFUSE(g_entities->r.ownerNum=1);REFUSE(r->actor=eventRef);REFUSE(blocks=1);
 REFUSE(client.ps.origin[0]=-40);REFUSE(client.ps.origin[1]=65);REFUSE(client.ps.origin[2]=111);
 REFUSE(r->tracking.flags=2);REFUSE(r->placed.weapon.script[0]=0);
#undef REFUSE
#define CANCEL(expr) do{setup();assert(G_Cod1TurretUseKey(&player,&gun,1));expr;turn();assert(!events&&!commands&&!cod1TurretPlayer.pending.life);}while(0)
 CANCEL(client.ps.origin[0]+=3);CANCEL(g_entities[2].r.currentAngles[0]+=5);
 CANCEL(r->actor=eventRef);CANCEL(++life.completion);CANCEL(++level.framenum);
 CANCEL(client.ps.groundEntityNum=ENTITYNUM_NONE);
#undef CANCEL
 setup();mount();
 assert(G_Cod1TurretPlayerView(&player,c,lo,hi)&&c[1]==170&&lo[0]==-25&&hi[1]==36);
 assert(!G_Cod1TurretPlayerView(&player,c,hi,hi));
 client.ps.viewangles[0]=-47;client.ps.viewangles[1]=-140;
 assert(TurretPlayerAim(r,&s)&&s.pitch==-25&&s.yaw==36);
 client.ps.viewangles[0]=18;client.ps.viewangles[1]=100;
 assert(TurretPlayerAim(r,&s)&&s.pitch==15&&s.yaw==-18);
 client.ps.viewangles[0]=0;client.ps.viewangles[1]=-179;
 assert(TurretPlayerAim(r,&s)&&s.pitch==0&&s.yaw==11);
 r->controls[1]=s.yaw;
 assert(TurretPlayerFire(r)&&!rays);
 client.pers.cmd.buttons=BUTTON_ATTACK;
 assert(TurretPlayerFire(r)&&rays==1);
 assert(TurretPlayerFire(r)&&rays==1);
 turn();assert(TurretPlayerFire(r)&&rays==1);
 turn();assert(TurretPlayerFire(r)&&rays==2&&impacts==1&&damages==1);
 assert(g_entities[4].s.time2==CI_NOMARKS&&g_entities[4].s.otherEntityNum2==1);
 turn();turn();assert(TurretPlayerFire(r)&&rays==3&&impacts==2&&damages==1);
 assert(!g_entities[4].s.time2&&g_entities[4].s.otherEntityNum==2);
 assert(G_Cod1TurretUseKey(&player,NULL,1));
 turn();assert(events==2&&commands==1);detached();
 assert(TurretPlayerFire(r)&&rays==3);
#define EXIT(expr) do{setup();mount();expr;turn();assert(events==2&&commands==1);detached();}while(0)
 EXIT(client.ps.weapon=0);EXIT(client.ps.stats[STAT_HEALTH]=0);
 EXIT(client.ps.pm_flags=PMF_IGNORE_INPUT);EXIT(client.ps.pm_type=1);
 EXIT(linked=1);EXIT(g_entities[2].r.currentOrigin[1]++);
#undef EXIT
 setup();mount();TurretPlayerRetire(&stale);assert(TurretPlayerAttached(r));
 TurretPlayerRetire(&gun);detached();assert(events==1);
 setup();assert(G_Cod1TurretUseKey(&player,&gun,1));TurretPlayerRetire(&player);turn();assert(!events);
 setup();mount();life.completion++;
 g_entities->r.ownerNum=1;client.ps.viewlocked_entNum=1;client.ps.stats[STAT_COD1_MODE]=COD1_VEHICLE_WEAPON;
 turn();assert(!r->actor.epoch&&events==2&&client.ps.stats[STAT_COD1_MODE]==COD1_VEHICLE_WEAPON&&
               g_entities->r.ownerNum==1&&client.ps.viewlocked_entNum==1);
 puts("PASS player emplacement, deferred USE, real shot plans, wrapped arcs, exit and allocation retirement");
 rifle();
 return 0;
}
"""


def source():
    def section(name, start, stop):
        text = (OVERLAY / "gsc_host" / f"g_cod1_turret_{name}.inc").read_text(encoding="utf-8")
        a = text.index(start)
        return text[a:text.index(stop, a)]

    weapon = (GAME / "g_weapon.c").read_text(encoding="utf-8")
    entry = weapon.index("int G_Cod1TurretPlayerRay(")
    return (CHECK.replace("@RAY@", weapon[entry:weapon.index("\n}", entry)+2])
            .replace("@RECORD@", section("host", "#define C1T_CAPACITY", "static int TurretAnimationGunSamples"))
            .replace("@FIND@", section("host", "static C1TRecord *TurretFind(", "int G_Cod1TurretInitialMaskCurrent("))
            .replace("@SHOT@", section("shot_host", "typedef struct {int used,damage", "static int TurretShotPrivate(")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "player.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", OVERLAY, "/I", GAME, "/I", GAME / "gsc_host", *flags,
                        "player.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "player.exe"], check=True, cwd=path)

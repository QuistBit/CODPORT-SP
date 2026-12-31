"""Exercise ally sight, HUD, weapon gate, position request and trigger delivery."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_actor.h"
#include "bg_cod1_friendly14.h"
#include "bg_cod1_actor_cover14.h"
#include "cod1_actor_may_move14.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_friendlyfireDist,g_friendlyfireUseDist,g_friendlyfireUseTime,g_debugMove;
static gclient_t client;
static pmove_t movement,*pm=&movement;
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
#include "g_cod1_actor_state_consumer_core.h"

typedef struct {
 GscEntityRef owner,enemy;
 uint64_t serial,claimGraph,chainGraph;
 unsigned followPending;
 struct {int team;} defaults;
 struct {unsigned node0040,node004c;GscEntityRef entityGoal;} rawGoal;
} cod1SentientRecord_t;
typedef struct {int timer28,timer2c,timer34;} cod1ActorScriptedController_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner,grenade1164;
 unsigned sentientIndex;
 cod1ActorScriptedController_t scriptedController;
 struct {int coverRoot;} combat;
 struct {struct {uint32_t word[8];} row[3];} observations;
 struct {int claimedNode40Known,claimedNode40,currentStack[6],currentTop,blocker1164Known,blocker1164;} turretMount;
 cod1ActorCriticalState_t critical;
 struct {unsigned lifeWords[64];unsigned char pathWords[C1PF_BYTES];int cell0774;} defaults;
 int nativeDataInitialized,modelBusy,modelMethodBusy,alive;
 struct {struct {int health;} entity;struct {int dontavoidplayer;} actor;} nativeData;
 struct {int busy,linked;} spatial;
 struct {int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary;} dobj;
} cod1ActorRecord_t;
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[1];
static int cod1SentientByEntity[MAX_GENTITIES],cod1ActorByEntity[MAX_GENTITIES];
static int actorValid,active,events,waiters,lastTick,traceMode,traces;
static cod1ActorLease_t player,ally;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static cod1SentientRecord_t* ActorFollowTarget(const cod1SentientRecord_t*s){
 return ActorRefEqual(&s->rawGoal.entityGoal,&player.entity)&&
        s->followPending==(unsigned)!s->rawGoal.node004c?cod1Sentients:NULL;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,&player,sizeof(player))||(actorValid&&!memcmp(l,&ally,sizeof(ally)));
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 if(ActorRefEqual(r,&player.entity))*l=player;
 else if(ActorRefEqual(r,&ally.entity))*l=ally;
 else return 0;
 return ActorLeaseValid(l);
}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*r){
 assert(t==g_entities||t==g_entities+7);
 *r=t==g_entities?player.entity:ally.entity;return 1;
}
int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return ActorRefEqual(r,&player.entity)&&serial==player.serial;
}
int G_Cod1GscNativeCampaignActive(void){return active;}
static int initial;
int G_Cod1GscMapInitialTick(void){return initial;}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){
 cod1SpatialActorKey_t k={0};k.slot=l->entity.slot;return k;
}
int G_Cod1FriendlyRay(gentity_t*e,cod1LocationTraceRequest_t*q){
 assert(e==g_entities);memset(q,0,sizeof(*q));q->start[2]=60;return 1;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*r){
 assert(q->start[2]==60);traces++;
 r->version=COD1_LOCATION_TRACE_VERSION;r->bytes=sizeof(*r);
 r->trace.fraction=.125f;r->trace.entityNum=traceMode==1?ENTITYNUM_WORLD:7;
 r->trace.contents=traceMode==2?1:0x2004000;
 r->trace.surfaceFlags=traceMode==3?SURF_NOIMPACT:0;
 if(traceMode!=1){
  r->part.kind=1;r->part.actor=ActorSpatialKey(&ally);
  r->part.topology=traceMode==4?9:8;
 }
 return traceMode==5?-2:COD1_SPATIAL_OK;
}
int G_Cod1GscTestEntityEventWithPayload(gentity_t*target,const char*event,const GscEventValue*v,
 size_t n,int*awakened){
 assert(target==g_entities+7&&!strcmp(event,"trigger")&&n==1&&v->kind==GSC_EVENT_ENTITY);
 assert(ActorRefEqual(&v->entity,&player.entity));events++;lastTick=level.time;
 *awakened=waiters;return 1;
}
static struct {int friendlyFire;} codHud;
static struct {int renderingThirdPerson;struct {int x,y,width,height;} refdef;} cg;
static struct {struct {int vidWidth,vidHeight;} glconfig;} cgs;
static int pictures;
static void trap_R_SetColor(const float*c){assert(!c);}
static void trap_R_DrawStretchPic(float x,float y,float w,float h,float a,float b,float c,float d,int shader){
 assert(!a&&!b&&c==1&&d==1&&shader==91&&x==608&&y==355&&w==80&&h==60);pictures++;
}
@FUNCTIONS@
static int flags(void){return C1FF14Flags(pm->ps->stats[STAT_COD1_EDGES]);}
static void press(void){
 int n=events;
 for(int i=0;i<4;i++){pm->ps->weaponDelay=56;assert(PM_Cod1FriendlyGate()&&!pm->ps->weaponDelay);}
 assert(events==n&&G_Cod1FriendlyConsume(g_entities));
 assert(!(pm->ps->stats[STAT_COD1_EDGES]&C1FF14_REQUEST));
 assert(events<=n+1&&G_Cod1FriendlyConsume(g_entities)&&events<=n+1);
}
static void controls(void){
 int i,j,seen=0;
 int*edges=pm->ps->stats+STAT_COD1_EDGES;
 cg.refdef.x=8;cg.refdef.y=25;cg.refdef.width=1280;cg.refdef.height=720;
 cgs.glconfig.vidWidth=1280;cgs.glconfig.vidHeight=720;codHud.friendlyFire=91;
 for(i=0;i<2048;i++)for(j=0;j<4;j++){
  const int bits=j*C1FF14_BLOCK,blocked=j&1;
  *edges=C1FF14Pack(i|C1FF14_PACKED,bits);
  assert(flags()==bits&&(*edges&2047)==i&&!(*edges&C1FF14_REQUEST));
  seen+=j==1;CodHud_FriendlyFire(pm->ps);assert(pictures==seen);
  pm->ps->weaponDelay=27;
  assert(PredictGate()==blocked&&pm->ps->weaponDelay==(blocked?0:27));
  assert(!C1FF14Consume(edges));
  assert(PM_Cod1FriendlyGate()==blocked&&C1FF14Consume(edges)==blocked);
  assert(!C1FF14Consume(edges)&&flags()==bits&&(*edges&2047)==i);
 }
 *edges=C1FF14Pack(3,C1FF14_BLOCK);
 cg.renderingThirdPerson=1;CodHud_FriendlyFire(pm->ps);cg.renderingThirdPerson=0;
 pm->ps->stats[STAT_HEALTH]=0;CodHud_FriendlyFire(pm->ps);
 pm->ps->stats[STAT_HEALTH]=600;assert(pictures==2048);
 *edges=7;
}
static void commands(void){
 cod1ActorRecord_t*a=cod1Actors;
 gentity_t*t=g_entities+7;
 int i;
 level.time=500;assert(G_Cod1FriendlyFrame(g_entities)&&!traces);
 level.time=9000;initial=1;cod1Friendly.actor=ally;cod1Friendly.deadline=9123;
 g_entities->client->ps.stats[STAT_COD1_EDGES]=C1FF14_KEEP|7;
 assert(G_Cod1FriendlyFrame(g_entities)&&!traces&&!cod1Friendly.actor.serial&&!cod1Friendly.deadline);
 assert(g_entities->client->ps.stats[STAT_COD1_EDGES]==7);initial=0;
 level.time=550;t->r.currentOrigin[0]=256;t->r.currentOrigin[2]=60;
 assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&cod1Friendly.actor.serial==ally.serial);
 t->r.currentOrigin[0]=255;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 press();assert(!events); /* eye is in range but player origin is outside */
 t->r.currentOrigin[0]=160;g_friendlyfireUseDist.value=160;
 t->r.currentOrigin[2]=0;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 press();assert(events==1&&lastTick==550&&cod1Friendly.deadline==1050);
 level.time=1049;assert(G_Cod1FriendlyFrame(g_entities));press();assert(events==1);
 level.time=1050;a->nativeData.actor.dontavoidplayer=1;waiters=2;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BITS);
 press();assert(events==2&&lastTick==1050&&cod1Friendly.deadline==1550);
 level.time=1550;a->nativeData.actor.dontavoidplayer=0;
 a->defaults.lifeWords[25]=0;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BITS);
 a->nativeData.entity.health=0;press();assert(events==2);a->nativeData.entity.health=100;
 actorValid=0;press();assert(events==2);actorValid=1;
 a->defaults.lifeWords[25]=0x02000000;
 cod1Sentients[1].defaults.team=1;
 assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&!cod1Friendly.actor.serial);
 cod1Sentients[1].defaults.team=2;
 for(i=1;i<=3;i++){
  traceMode=i;assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&!cod1Friendly.actor.serial);
 }
 traceMode=4;assert(!G_Cod1FriendlyFrame(g_entities));
 traceMode=5;assert(!G_Cod1FriendlyFrame(g_entities));
 traceMode=0;assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 player.serial++;assert(G_Cod1FriendlyFrame(g_entities)&&!cod1Friendly.deadline);
 assert((pm->ps->stats[STAT_COD1_EDGES]&2047)==7);
}
static void row(unsigned char*p,unsigned kind,float x,float z){
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
static void position(void){
 unsigned char data[2*116]={0};
 C1DPGraphCandidate g={2,data,NULL};
 C1AC14Node n;
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients+1,*p=cod1Sentients;
 unsigned char*path=a->defaults.pathWords;
 cod1GraphStaged=&g;
 s->serial=a->serial=ally.serial;s->owner=a->owner=ally.entity;a->sentientIndex=1;
 a->goalGraphReceipt=42;a->turretMount.claimedNode40Known=1;
 for(int i=0;i<2;i++)row(data+116*i,6,30,0);
 for(int k=0;k<6;k++){
  int state=k==0?1:k<=2?2:k<=4?4:5;
  level.time+=500;
  a->turretMount.currentStack[0]=state;
  a->critical.stack[0]=state;a->critical.command_count=0;
  a->scriptedController.timer28=211;s->enemy=player.entity;
  a->observations.row[0].word[7]=level.time+(k==2);
  Cod1CoverRow(data+116*(k&1),k&1,&n);
  assert(ActorClaimChange(&ally,level.time,&n));
  a->combat.coverRoot=5;a->defaults.cell0774=100;
  a->pathGraphReceipt=42;memset(path,0,C1PF_BYTES);
  C1PFSetShort(path,0x380,1);C1PFSetShort(path,0x382,1);
  C1PFSetFloat(path,0x38c,k==3?29:30);
  assert(G_Cod1FriendlyFrame(g_entities));
  if(!k){
   calls=0;stale=1;
   assert(PM_Cod1FriendlyGate()&&!G_Cod1FriendlyConsume(g_entities));
   assert(!p->claimGraph&&s->rawGoal.node0040==1&&a->combat.coverRoot==5);
   assert(!a->critical.command_count&&events==2&&!cod1Friendly.deadline);stale=0;
  }
  if(k==3){
   s->rawGoal.entityGoal=player.entity;s->rawGoal.node004c=2;s->chainGraph=41;
   assert(!ActorFriendlyPosition(&cod1Friendly,level.time)&&s->rawGoal.node004c==2&&!s->followPending);
   s->chainGraph=42;++s->rawGoal.entityGoal.generation;
   assert(!ActorFriendlyPosition(&cod1Friendly,level.time)&&s->rawGoal.node0040&&!s->followPending);
   --s->rawGoal.entityGoal.generation;
  }
  press();assert(events==3+k&&!s->claimGraph&&!s->rawGoal.node0040&&!s->rawGoal.node004c);
  assert(s->followPending==(unsigned)(k>=3));
  if(k>=3)assert(ActorRefEqual(&s->rawGoal.entityGoal,&player.entity)&&s->chainGraph==42);
  assert(!a->combat.coverRoot&&!a->turretMount.claimedNode40&&p->claimGraph==42);
  assert(p->rawGoal.node0040==n.index+1&&p->rawGoal.node004c==n.index+1);
  assert(G_Cod1CoverOwned(42,2,level.time,player.serial,n.index+1).kind==6);
  assert(a->critical.command_count==(k==0||k==2));
  if(k==0||k==2)assert(a->critical.stack[0]==1&&a->critical.commands[0].state==1);
  if(state==2){
   assert(a->scriptedController.timer28==202&&a->scriptedController.timer2c==level.time+50);
   assert(!a->defaults.cell0774&&a->scriptedController.timer34==level.time+550);
  }
  assert(!!a->pathGraphReceipt==(state!=2&&k!=4));
  assert(C1PFShort(path,0x380)==!!a->pathGraphReceipt&&C1PFShort(path,0x382)==!!a->pathGraphReceipt);
 }
 traceMode=1;assert(G_Cod1FriendlyFrame(g_entities)&&p->rawGoal.node004c);
 assert(G_Cod1FriendlyFrame(g_entities)&&!p->rawGoal.node004c&&p->rawGoal.node0040);
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors;
 level.clients=&client;level.num_entities=8;pm->ps=&client.ps;
 g_entities[0].client=&client;g_entities[0].inuse=1;g_entities[0].health=600;
 client.ps.commandTime=1;client.ps.stats[STAT_HEALTH]=600;
 player.entity.epoch=ally.entity.epoch=51;
 player.kind=COD1_ACTOR_LEASE_PLAYER;player.serial=43;player.entity.generation=1;
 ally.kind=COD1_ACTOR_LEASE_ACTOR;ally.serial=58;ally.entity.slot=7;ally.sentientIndex=1;
 ally.entity.generation=2;cod1SentientByEntity[7]=2;cod1ActorByEntity[7]=1;
 g_friendlyfireDist.value=g_friendlyfireUseDist.value=256;g_friendlyfireUseTime.integer=500;
 cod1Sentients[0].defaults.team=cod1Sentients[1].defaults.team=2;
 a->alive=actorValid=active=a->nativeDataInitialized=a->dobj.present=a->spatial.linked=1;
 a->dobj.summary.topologySerial=8;a->dobj.summary.modelCount=1;a->dobj.summary.boneCount=23;
 a->nativeData.entity.health=100;a->defaults.lifeWords[25]=0x02000000;
 controls();commands();position();
 puts("PASS 8192 flag combinations, HUD, prediction, trigger, range, cooldown, leases, 6 claim transfers");
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    combat = (host / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    hud = (ROOT / "src/cgame/cg_cod1_hud.h").read_text(encoding="utf-8")
    move = (GAME / "bg_pmove.c").read_text(encoding="utf-8")

    def extract(src, name):
        a = src.index(name)
        return src[a:src.index("\n}", a) + 2]

    gate = extract(move, "static int PM_Cod1FriendlyGate(")
    code = CHECK.replace("@FUNCTIONS@", "\n".join((
        extract(registry, "static cod1ActorCriticalState_t ActorStateQueueKernel("),
        extract(registry, "static void ActorStateQueueCommit("),
        extract(registry, "static int ActorCoverBinding("),
        extract(registry, "static int ActorClaimRead("),
        extract(registry, "static int ActorClaimChange("),
        extract(combat, "static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,"),
        extract(hud, "static void CodHud_FriendlyFire("),
        "#undef GAMEDLL", gate.replace("PM_Cod1FriendlyGate", "PredictGate"),
        "#define GAMEDLL 1", gate,
        '#include "gsc_host/g_cod1_actor_friendly.inc"',
    )))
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

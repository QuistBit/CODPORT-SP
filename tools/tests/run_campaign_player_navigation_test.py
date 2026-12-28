"""Verify live, retired and replaced player identities in GAME navigation on MSVC x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_health_model_test as health
import run_campaign_weapon_pickup_test as pickup


HOST = r"""
#include "g_cod1_navigation_world.h"
#include "g_cod1_contact_world.h"
#include "g_cod1_player_lifetime.h"
vmCvar_t g_gametype;
gclient_t g_clients[MAX_CLIENTS];
static unsigned guards,denied;
static int cod1PathWorldPhase;
static cod1PlayerLifetime_t protectedOutput;
static int guard(const void *p,size_t n){
 if(n==sizeof(cod1PlayerLifetime_t))++guards;
 return p==&protectedOutput;
}
#define G_Cod1MapEntities() g_cod1MapEntities
#define G_Cod1EntityStorageProtected(p,n) guard(p,n)
#define G_Cod1EntityLinkPlayerBorn(...) abort()
#define G_Cod1PathEntityRead(...) (abort(),0)
#define Cod1PathWorldOverlap Cod1PlayerLifeOverlap
#define G_Printf(...) (++denied)
"""

TEST = r"""
static void spawn(void){
 gentity_t*e=g_entities;
 GscEntityRef before={0};uint64_t token;
 G_Cod1PlayerLifetimeMapReset();
 level.time=1050;level.maxclients=1;level.num_entities=2;level.clients=g_clients;
 level.spawning=0;level.restarted=0;
 g_gametype.integer=GT_SINGLE_PLAYER;g_cod1MapEntities=1;
 cod1EntityEpoch=19;cod1EntityActive=1;cod1EntityGeneration[0]=0;cod1EntityRetired[0]=0;
 memset(e,0,sizeof(*e));memset(g_clients,0,sizeof(*g_clients));
 e->client=g_clients;e->r.contents=CONTENTS_BODY;e->s.eType=ET_PLAYER;
 e->r.linked=qtrue;e->health=100;e->client->pers.connected=CON_CONNECTED;
 e->client->ps.pm_type=PM_NORMAL;
 token=Cod1PlayerLifeBegin(e);assert(token);
 Cod1PlayerLifeExpectBirth(e,token);before.epoch=cod1EntityEpoch;
 G_Cod1PlayerLifetimeBeforeBirth(e,&before);
 e->inuse=qtrue;cod1EntityGeneration[0]=1;
 G_Cod1PlayerLifetimeAfterBirth(e);Cod1PlayerLifeBind(e,token);
 assert(Cod1PlayerLifeSpawnEntered(e)==token);
 ++e->client->ps.persistant[PERS_SPAWN_COUNT];
 Cod1PlayerLifeSpawnReturned(e,token);Cod1PlayerLifeComplete(e,token);
 assert(cod1PlayerLife[0].receipt.completion&&G_Cod1EntityCapture(e,&ref));
}
static void zero(const GscEntityRef*q){
 static const cod1PlayerLifetime_t empty={0};
 cod1PlayerLifetime_t v=G_Cod1PlayerLifetimeValue(q);
 assert(!memcmp(&empty,&v,sizeof(v)));
}
static void checkOutput(void){
 cod1PlayerLifetime_t a,b,old;
 GscEntityRef bad;
 spawn();
 assert(G_Cod1PlayerLifetimeRead(&ref,&a));
 b=G_Cod1PlayerLifetimeValue(&ref);assert(!memcmp(&a,&b,sizeof(a)));
 assert(G_Cod1PlayerLifetimeSameCompleted(&a));
 assert(!G_Cod1PlayerLifetimeRead(&ref,NULL));
 memset(&protectedOutput,0x55,sizeof(protectedOutput));old=protectedOutput;
 assert(!G_Cod1PlayerLifetimeRead(&ref,&protectedOutput));
 assert(!memcmp(&protectedOutput,&old,sizeof(old)));
 assert(!G_Cod1PlayerLifetimeRead(&ref,&cod1PlayerLife[0].receipt));
 assert(!G_Cod1PlayerLifetimeRead(&ref,(cod1PlayerLifetime_t*)g_entities));
 assert(!G_Cod1PlayerLifetimeRead(&ref,(cod1PlayerLifetime_t*)g_clients));
 assert(!G_Cod1PlayerLifetimeRead(&ref,(cod1PlayerLifetime_t*)&level));
 zero(NULL);bad=ref;bad.slot=MAX_CLIENTS;zero(&bad);
 bad=ref;bad.epoch++;zero(&bad);bad=ref;bad.generation++;zero(&bad);
 assert(G_Cod1PlayerLifetimeSameCompleted(&a));
 old=a;old.completion++;assert(!G_Cod1PlayerLifetimeSameCompleted(&old));
 old=a;old.activity++;assert(!G_Cod1PlayerLifetimeSameCompleted(&old));
 old=a;old.spawn_count++;assert(!G_Cod1PlayerLifetimeSameCompleted(&old));
 old=a;old.completed_time++;assert(!G_Cod1PlayerLifetimeSameCompleted(&old));
 G_Cod1PlayerLifetimeActivity(g_entities);
 b=G_Cod1PlayerLifetimeValue(&ref);assert(!memcmp(&a,&b,sizeof(a)));
 g_clients->ps.persistant[PERS_SPAWN_COUNT]++;
 old=a;assert(!G_Cod1PlayerLifetimeRead(&ref,&a)&&!memcmp(&a,&old,sizeof(a)));
 --g_clients->ps.persistant[PERS_SPAWN_COUNT];zero(&ref);
 spawn();g_cod1MapEntities=0;zero(&ref);g_cod1MapEntities=1;zero(&ref);
 spawn();cod1EntityRetired[0]=1;zero(&ref);cod1EntityRetired[0]=0;zero(&ref);
 spawn();g_clients->pers.connected=CON_CONNECTING;zero(&ref);
 g_clients->pers.connected=CON_CONNECTED;zero(&ref);
}
static void checkWorld(unsigned mask){
 cod1PlayerLifetime_t *r=&cod1PlayerLife[0].receipt;
 uint64_t id;
 C1NWRow row;
 int i;
 for(i=0;i<24;i++){
  spawn();
  if(i==23){
   g_entities->health=0;g_entities->r.contents=CONTENTS_CORPSE;
   g_clients->ps.pm_type=PM_DEAD;
  }
  guards=0;
  assert(G_Cod1NavigationWorldBegin(mask,&id)&&id);
  assert(G_Cod1NavigationWorldCurrent(id));
  assert(Cod1NavigationWorldRow(0,mask,&row));
  assert(!guards&&row.kind==5&&!memcmp(&row.player,r,sizeof(*r)));
  assert(row.nativeContents==(i==23?CONTENTS_CORPSE:CONTENTS_BODY));
  switch(i){
   case 0:r->completion++;break;
   case 1:r->activity++;break;
   case 2:r->completed_time++;break;
   case 3:++r->spawn_count;++g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
   case 4:++r->entity.generation;break;
   case 5:++r->entity.epoch;break;
   case 6:++cod1EntityGeneration[0];break;
   case 7:cod1EntityRetired[0]=1;break;
   case 8:g_entities->client=g_clients+1;break;
   case 9:g_clients->pers.connected=CON_CONNECTING;break;
   case 10:g_entities->r.linked=qfalse;break;
   case 11:g_entities->r.contents=CONTENTS_CORPSE;break;
   case 12:g_entities->s.number++;break;
   case 13:g_clients->ps.clientNum++;break;
   case 14:g_entities->r.svFlags|=SVF_BOT;break;
   case 15:cod1PlayerLife[0].pending=1;break;
   case 16:++g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
   case 17:level.restarted=1;break;
   case 18:level.spawning=1;break;
   case 19:cod1PlayerLife[0].client++;break;
   case 20:G_Cod1PlayerLifetimeRetire(g_entities);break;
   case 21:spawn();break; /* Replacement completion in the same slot and generation. */
   case 22:g_entities->s.time++;break;
   case 23:g_clients->ps.pm_type=PM_NORMAL;break;
  }
  assert(!G_Cod1NavigationWorldCurrent(id)&&!guards);
  assert(!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
  if(i>=14&&i<=20){
   assert(!r->completion);
   cod1PlayerLife[0].pending=0;cod1PlayerLife[0].client=g_clients;
   level.restarted=level.spawning=0;g_clients->ps.persistant[PERS_SPAWN_COUNT]=1;
   g_entities->r.svFlags=0;zero(&ref);
  }
  if((i>=4&&i<=10)||i==12||i==13)assert(r->completion);
  assert(!G_Cod1NavigationWorldCurrent(id));
 }
}
int main(void){
 checkOutput();checkWorld(0x820011u);checkWorld(0x2820011u);
 assert(!denied);
 puts("PASS completed player, protected outputs, exact capture, death fade, retirement and 48 stale worlds");
 return 0;
}
"""


def source():
    f=health.function
    owner=health.source("g_cod1_player_lifetime.inc")
    host=health.source("gsc_host/g_cod1_entity_host.c")
    path=health.source("g_cod1_path_entity_registry.inc")
    nav=health.source("g_cod1_navigation_world.inc")
    # Other classes cannot provide these rows. Exercise real entity allocation,
    # spawn completion, navigation, current and retirement with no client DLL.
    unused=pickup.PREAMBLE
    return "\n".join([
        health.FIXTURE.split("#define Cod1WeaponMaskCurrent")[0], HOST,
        f(host,"uint64_t G_Cod1EntityMapEpoch( void )"),
        f(host,"int G_Cod1EntitySameAllocation( const"),
        f(host,"int G_Cod1EntityCapture( const"),
        path[path.index("typedef struct {"):path.index("static int Cod1PathProjectionActive(")],
        owner[owner.index("typedef struct {"):owner.index("/* 14800 owns")],
        owner[owner.index("static uint64_t Cod1PlayerLifeSpawnEntered("):owner.index("/* A second reservation")],
        f(owner,"int G_Cod1PlayerLifetimeRead("),
        f(owner,"cod1PlayerLifetime_t G_Cod1PlayerLifetimeValue("),
        f(owner,"int G_Cod1PlayerLifetimeSameCompleted("),
        f(health.source("g_client.c"),"qboolean G_Cod1DeadPlayer("),
        unused[unused.index("#define G_Cod1ActorPathRead"):unused.index("#define G_Cod1PlayerLifetime")],
        unused[unused.index("#define G_Cod1TurretNavigationMask"):unused.index("#define Cod1NavigationWorldRow")],
        nav[nav.index("typedef struct {"):nav.index("/* Keep the original constructor receipt.")],
        next(x for x in nav.splitlines() if x.startswith("enum { C1NW_TRIGGER")),
        nav[nav.index("/* Capture and comparison run"):nav.index('#include "g_cod1_contact_world.inc"')],
        TEST])


def run(asan=False):
    mode=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
    includes=["/I"+str(base/folder) for base in (health.GAME,health.SRC)
              for folder in ("","gsc_host","cod1_gsc")]
    with tempfile.TemporaryDirectory(prefix="c1_nav_player_") as name:
        work=Path(name)
        (work/"test.c").write_text(source(),encoding="utf-8")
        subprocess.run(["cl","/nologo","/W3","/MT","/std:c11","/DGAMEDLL",*mode,*includes,
                        "test.c","/link","/incremental:no"],cwd=work,check=True)
        subprocess.run([work/"test.exe"],cwd=work,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    run(parser.parse_args().asan)

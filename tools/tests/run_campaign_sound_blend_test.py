"""Exercise sound_blend spawn, lifetime and real deletion across slot reuse."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import ROOT, GAME, extract, routine

SUPPORT = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_script_entity.h"
#include "cod1_dobj.h"
@TREE@

enum { SLOT=MAX_CLIENTS+3,C1_OWNER_CONNECT=2 };
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems;
static uint64_t cod1EntityEpoch=51,cod1ActorSerial,cod1CarbineSpawnEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES],cod1ScriptReservation[MAX_GENTITIES];
static int cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static int cod1EntityRetired[MAX_GENTITIES],cod1EntityActive=1,cod1EntityReady=1;
static int (*cod1CarbineSpawn)(const char*,const float*,int32_t,GscEntityRef*,char*,size_t);
static int active=1,items,linked,freed,fault;
typedef struct {GscEntityRef owner;int born,broken,kind;unsigned nativeContents;
    int loading,releasing,editing;float angleLerpRate;GscTreeModel tree;struct {unsigned count;} parts;} ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static int G_Cod1VehicleBodyPublished(const GscEntityRef*r){return 0;}
static int G_Cod1GscNativeCampaignActive(void){return active;}
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
static int ActorMapAvailable(void){return cod1EntityReady&&!level.spawning;}
static int AmmoCandidateOwned(const GscEntityRef*r){return 0;}
static int EntityDiagnosticsEnabled(void){return 0;}
#define G_Cod1PlayerSetOrigin(...) (abort(),0)
#define EntityBrushOrigin(...) (abort(),0)
#define G_Cod1PlayerLinkReady(...) (abort(),0)
static int ScriptItemService(void){return 1;}
static int G_Cod1ItemLifecycleSpawn(const char*c,const float*o,int f,GscEntityRef*r,char*err,size_t n){items++;return 0;}
static int G_Cod1ItemLifecycleOwns(const GscEntityRef*r){return 0;}
static int G_Cod1ItemLifecycleSetOrigin(const GscEntityRef*r,const float*o,char*err,size_t n){assert(0);return 0;}
static int EntityDeleteTriggerEligible(const GscEntityRef*r,const gentity_t*e){return 0;}
static int EntityControlInlineModel(const gentity_t*e){return 0;}
/* This fixture has no script-created health owner. */
#define G_Cod1BspHealthStatus(...) (abort(),0)
#define G_Cod1BspHealthPose(...) (abort(),0)
#define G_Cod1ScriptHealthOwner(r) 0
#define G_Cod1PathWeaponPickupCurrent(r) 0
#define G_Cod1ScriptHealthBody(r) (assert(0),0)
#define G_Cod1ScriptHealthPose(...) (assert(0),0)
static int ScriptItemBody(const GscEntityRef*r){return 0;}
static void EntityError(char*e,size_t n,const char*m){if(n)snprintf(e,n,"%s",m);}
static int lease(void*current){return current==&active&&active;}
qboolean G_Cod1MapEntities(void){return qtrue;}
qboolean G_EntitiesFree(void){return qtrue;}
/* The VM passes a borrowed string. Keep a stable copy for this single
 * test slot just as the map allocator does for each live entity. */
static char classStore[128];
char* G_NewString(const char*s){assert(strlen(s)<sizeof(classStore));return strcpy(classStore,s);}
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
void G_SetOrigin(gentity_t*e,vec3_t pos){
    VectorCopy(pos,e->r.currentOrigin);VectorCopy(pos,e->s.pos.trBase);
    e->s.pos.trType=TR_STATIONARY;
    if(fault==1)e->r.contents=1;
    if(fault==2)cod1EntityGeneration[SLOT]++;
}
void trap_LinkEntity(gentity_t*e){linked++;e->r.linkcount++;e->r.linked=qtrue;if(fault==3)cod1EntityGeneration[SLOT]++;}
qboolean G_CallSpawn(gentity_t*e){
    assert(strcmp(e->classname,"sound_blend"));
    if(!strcmp(e->classname,"script_model"))e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    return qtrue;
}
gentity_t*G_Spawn(void){
    gentity_t*e=g_entities+SLOT;
    assert(!e->inuse);memset(e,0,sizeof(*e));
    e->inuse=qtrue;e->s.number=SLOT;cod1EntityGeneration[SLOT]++;return e;
}
void G_FreeEntity(gentity_t*e){assert(e->inuse);e->inuse=qfalse;freed++;}

@GAME@
"""

CHECK = r"""
int main(void){
    const float here[]={1,-7,4.25f},there[]={10,-100,1},bad[]={0,NAN,0};
    gentity_t*e=g_entities+SLOT;
    GscEntityRef r={0},other={0};
    char err[160]={0};
    g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=SLOT+1;
    active=0;
    assert(!EntitySpawnWithFlags(NULL,"sound_blend",here,0,&r,err,sizeof(err))&&!e->inuse);
    active=1;items=0;
    assert(!EntitySpawnWithFlags(NULL,"sound_blend",bad,0,&r,err,sizeof(err))&&!e->inuse);
    assert(EntitySpawnWithFlags(NULL,"sound_blend",here,0,&r,err,sizeof(err)));
    assert(!items&&!linked&&e->spawnflags==0&&!e->r.contents&&e->r.svFlags==SVF_NOCLIENT);
    assert(!memcmp(e->s.origin,here,sizeof(here))&&!memcmp(e->r.currentOrigin,here,sizeof(here)));
    assert(ScriptModelThreadCurrent(&r,r.generation)&&!ScriptModelThreadCurrent(&r,r.generation+1));
    assert(!G_Cod1PlacedModelThreadRole(&r)&&G_Cod1SoundBlendCurrent(&r)&&G_Cod1RuntimeScriptContents(&r)==0);
    assert(!EntitySetOrigin(NULL,&r,bad,err,sizeof(err))&&!linked);
    assert(EntitySetOrigin(NULL,&r,there,err,sizeof(err))&&linked==1);
    assert(!memcmp(e->r.currentOrigin,there,sizeof(there))&&!memcmp(e->s.origin,there,sizeof(there)));
    assert(EntityDeleteEligible(&r));
    e->teamchain=e;assert(!EntityDeleteEligible(&r));e->teamchain=NULL;
    assert(EntityDeleteInvoke(NULL,&r,0,err,sizeof(err),lease,&active)&&freed==1&&!e->inuse);
    assert(!G_Cod1SoundBlendCurrent(&r));
    /* Vehicle children do not have a script constructor receipt. */
    G_Spawn();e->classname="sound_blend";e->r.svFlags=SVF_NOCLIENT;
    other=r;other.generation++;
    assert(ScriptBlendBody(&other)&&!ScriptModelThreadCurrent(&other,other.generation));
    assert(!EntityDeleteEligible(&other)&&!EntitySetOrigin(NULL,&other,here,err,sizeof(err)));
    assert(!EntityDeleteInvoke(NULL,&r,0,err,sizeof(err),lease,&active)&&freed==1&&e->inuse);
    G_FreeEntity(e);
    assert(EntitySpawnWithFlags(NULL,"sound_blend",here,31,&other,err,sizeof(err))&&e->spawnflags==31);
    assert(G_Cod1SoundBlendCurrent(&other)&&!G_Cod1SoundBlendCurrent(&r));
    e->r.contents=16;assert(!G_Cod1SoundBlendCurrent(&other));e->r.contents=0;
    ScriptModelThreadBorn(&other);assert(!G_Cod1SoundBlendCurrent(&other));G_FreeEntity(e);
    fault=1;assert(!EntitySpawnWithFlags(NULL,"sound_blend",here,0,&r,err,sizeof(err))&&!e->inuse);
    fault=2;assert(!EntitySpawnWithFlags(NULL,"sound_blend",here,0,&r,err,sizeof(err))&&e->inuse);
    G_FreeEntity(e);
    fault=3;assert(EntitySpawnWithFlags(NULL,"sound_blend",here,0,&r,err,sizeof(err)));
    assert(!EntitySetOrigin(NULL,&r,there,err,sizeof(err))&&!EntityDeleteEligible(&r));
    other=r;other.generation++;assert(!G_Cod1SoundBlendCurrent(&other)&&e->inuse);
    G_FreeEntity(e);fault=0;
    assert(EntitySpawnWithFlags(NULL,"script_origin",here,0,&r,err,sizeof(err)));
    assert(!G_Cod1SoundBlendCurrent(&r)&&G_Cod1RuntimeScriptContents(&r)==0);G_FreeEntity(e);
    assert(EntitySpawnWithFlags(NULL,"script_model",here,0,&r,err,sizeof(err)));
    assert(scriptModelThreads[r.slot].angleLerpRate==540.f);
    assert(!G_Cod1SoundBlendCurrent(&r)&&G_Cod1RuntimeScriptContents(&r)==0x2080);G_FreeEntity(e);
    assert(!items);puts("sound_blend lifetime PASS origin thread delete role-loss remote-child generation-reuse");
    return 0;
}
"""


def support():
    host = GAME / "gsc_host/g_cod1_entity_host.c"
    model = GAME / "gsc_host/g_cod1_script_model_thread.inc"
    deletion = GAME / "gsc_host/g_cod1_entity_delete.inc"
    parts = [
        routine(host, "int G_Cod1EntitySameAllocation("),
        routine(host, "static int EntityValidate( void *user,"),
        routine(GAME / "gsc_host/g_cod1_actor_registry.inc", "static int ActorOwnerAllowed( const GscEntityRef"),
        extract(model, "static int ScriptModelThreadKind(", "/* Only the native map binding"),
        routine(model, "int G_Cod1RuntimeScriptContents("),
        routine(host, "static int EntitySpawnWithFlags("),
        routine(host, "static int EntitySetOrigin("),
        routine(host, "static int EntityVisibilityEligible("),
        extract(deletion, "static int cod1EntityDeleteBusy", "extern int G_Cod1MultipleTriggerDeleteBody"),
        extract(deletion, "static int EntityDeleteEligible(", "const GscEntityDeleteHost *G_Cod1EntityDeleteHost"),
    ]
    tree = extract(GAME / "g_cod1_entity_host.h", "typedef struct {\n    cod1SpatialActorKey_t key;", "/* This state belongs")
    return SUPPORT.replace("@TREE@", tree).replace("@GAME@", "\n".join(parts))


def source():
    return support() + CHECK


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "blend.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "blend.c"], cwd=path, check=True)
        subprocess.run([path / "blend.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

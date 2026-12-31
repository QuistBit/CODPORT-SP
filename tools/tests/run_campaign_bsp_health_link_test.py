"""Named BSP kits: delayed finish, origin, parent link, retirement and slot reuse."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_script_health_test as script
from run_campaign_health_model_test import GAME, SRC, function, source as read
from run_campaign_player_link_test import PRE as PLAYER, span

HOST = r"""
#include "bg_cod1_entity_link_math.h"
#include "cod1_dobj.h"
#define CAR (SLOT-1)
#define G_Cod1VehicleScriptTag(...) (abort(),0)
#define G_Cod1VehicleBodyTag(...) (abort(),0)
#define G_Cod1VehicleScriptTree(...) (abort(),0)
#define G_Cod1LinkReadStamp(...) 0
#define G_Cod1ScriptFrameEntered() 1
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
#define ActorMapAvailable() 1
#define G_Cod1PlayerSetOrigin(...) (abort(),0)
#define EntityBrushOrigin(...) (abort(),0)
#define G_Cod1PlayerLinkReady(...) 0
#define G_Cod1PlayerLinkScale(...) 0
#define G_Cod1PathTriggerRelink(...) (abort(),0)
#define ActorTeleportPublish(...) 1
#define G_Cod1ItemLifecycleSetOrigin(...) (abort(),0)
#define EntityDiagnosticsEnabled() 0
"""

TOUCH = r"""
#define COD1_GSC_R216_GAMEPLAY_WIP 1
#define G_Cod1DroppedItemPickupOwner(...) 0
#define G_Cod1DroppedItemPickupCurrent(...) 0
#define G_Cod1DroppedItemPickupCommit(...) 0
#define G_Cod1GscTestCarbineActive() 0
#define G_Cod1PathWeaponPickupCurrent(...) (abort(),0)
#define G_Cod1GscFeature47(f) 0
#define G_Cod1GscTestCarbineSpawnAllowed(...) 0
#define CW_WeaponDef(...) 0
#define COM_BitCheck(...) 0
#define BG_CanItemBeGrabbed(...) 1
#define Pickup_Weapon(...) (abort(),0)
#define Pickup_Ammo(...) (abort(),0)
#define Pickup_Armor(...) (abort(),0)
#define Pickup_Powerup(...) (abort(),0)
#define Pickup_Team(...) (abort(),0)
#define Pickup_Holdable(...) (abort(),0)
#define Pickup_Key(...) (abort(),0)
#define Pickup_Treasure(...) (abort(),0)
#define Pickup_Clipboard(...) (abort(),0)
#define G_TempEntity(...) (abort(),g_entities)
#define G_LogPrintf(...) callback(1)
#define trap_SendServerCommand(...) callback(2)
#define G_AddEvent(...) (++events)
#define G_AddPredictableEvent(...) (++events)
#define G_UseTargets(e,p) do{++uses;callback(3);}while(0)
#define G_FreeEntity(e) retire(e)
vmCvar_t g_gameskill;
static int events,uses,freed;
static gclient_t client;
static void pickup(void){
    g_entities[SLOT].active=qtrue;
    Touch_Item(g_entities+SLOT,g_entities,NULL);
}
static void callback(int stage){
    gentity_t *e=g_entities+SLOT;
    if(fault==40+stage){++cod1EntityGeneration[SLOT];e->r.contents=0x4567;e->item=NULL;}
    if(fault==50+stage){fault=0;pickup();}
    if(fault==60+stage)++cod1EntityGeneration[0];
}
static void retire(gentity_t *e){
    assert(e==g_entities+SLOT&&!freed&&G_Cod1EntitySameAllocation(&ref));
    assert(G_Cod1EntityLinksBeforeFree(&ref));
    assert(!cod1EntityLinkHeads[CAR]&&!EntityLinkOwner(&ref));
    e->r.linked=e->inuse=0;++freed;
}
"""

RUN = r"""
static GscEntityRef car;
static vec3_t position={20,2,70};
static int current(void *opaque){return 1;}
static int operation(int op){
    GscEntityLinkRequest q={0};
    char error[128]={0};
    q.operation=op;q.now_ms=level.time;q.child=ref;q.parent=car;q.argc=1;
    return EntityLinkInvoke(NULL,&q,error,sizeof(error),current,NULL);
}
static gentity_t *begin(int size,int suspended,int complete){
    gentity_t *e=g_entities+SLOT,*p=g_entities+CAR;
    EntityLinksReset();links=traces=uses=events=freed=0;
    setup(size,1,suspended);
    assert(cod1HealthMasks[SLOT].phase==2&&!EntityLinkCapable(&ref));
    assert(!EntitySetOrigin(NULL,&ref,position,NULL,0));
    if(!complete)return e;
    level.time=e->nextthink;e->nextthink=0;e->scriptStatusCurrent=e->scriptStatus;
    FinishSpawningItem(e);
    assert(cod1HealthMasks[SLOT].phase==4&&e->r.linked&&links==1);
    memset(p,0,sizeof(*p));p->s.number=CAR;p->inuse=1;p->s.density=COD1_VEHICLE_NET_MARKER;
    ++cod1EntityGeneration[CAR];assert(G_Cod1EntityCapture(p,&car));
    memset(g_entities,0,sizeof(*g_entities));memset(&client,0,sizeof(client));
    g_entities[0].inuse=1;++cod1EntityGeneration[0];g_entities[0].client=&client;
    g_entities[0].health=client.ps.stats[STAT_HEALTH]=50;
    client.ps.stats[STAT_MAX_HEALTH]=200;
    return e;
}
static gentity_t *bound(int size){
    gentity_t *e=begin(size,1,1);
    assert(!traces&&!G_Cod1ScriptHealthOwner(&ref)&&G_Cod1BspHealthStatus(&ref)==1);
    assert(EntitySetOrigin(NULL,&ref,position,NULL,0)&&links==2&&Cod1HealthCurrent(&ref));
    assert(!memcmp(e->s.origin,position,sizeof(position))&&e->s.pos.trType==TR_STATIONARY);
    assert(operation(GSC_ENTITY_LINK_ATTACH)&&ScriptItemAttached(&ref));
    assert(cod1EntityLinkHeads[CAR]==SLOT+1&&cod1EntityLinks[SLOT].suspendedHealth);
    g_entities[CAR].r.currentOrigin[0]=100;g_entities[CAR].r.currentAngles[1]=90;
    assert(G_Cod1ScriptItemLinkFrame(e)==1&&links==3&&Cod1HealthCurrent(&ref));
    assert(fabsf(e->r.currentOrigin[0]-98)<0.001f&&fabsf(e->r.currentOrigin[1]-20)<0.001f);
    assert(e->r.currentOrigin[2]==70&&fabsf(e->r.currentAngles[1]-90)<0.001f);
    assert(e->s.pos.trType==TR_INTERPOLATE&&e->s.apos.trType==TR_INTERPOLATE);
    assert(e->r.absmin[0]==e->r.currentOrigin[0]+e->r.mins[0]-1);
    return e;
}
int main(void){
    gentity_t *e;
    GscEntityRef stale;
    vec3_t before;
    int amount[]={20,50,100};
    g_gametype.integer=GT_SINGLE_PLAYER;
    for(int i=0;i<3;i++){
        e=bound(i);VectorCopy(e->r.currentOrigin,before);
        assert(operation(GSC_ENTITY_UNLINK)&&!ScriptItemAttached(&ref));
        assert(!memcmp(before,e->r.currentOrigin,sizeof(before))&&links==3&&Cod1HealthCurrent(&ref));
        assert(e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
        assert(operation(GSC_ENTITY_LINK_ATTACH)&&G_Cod1EntityLinksBeforeFree(&car));
        assert(!ScriptItemAttached(&ref)&&Cod1HealthCurrent(&ref)&&links==3);
        e=bound(i);pickup();
        assert(freed==1&&events==1&&uses==1&&links==3&&g_entities[0].health==50+amount[i]);
        stale=ref;begin(i,1,1);
        assert(!G_Cod1EntitySameAllocation(&stale)&&!EntityLinkCapable(&stale));
        assert(!G_Cod1BspHealthPose(&stale,position,NULL,0)&&!G_Cod1BspHealthPickup(&stale,1));
        assert(G_Cod1BspHealthStatus(&ref)==1);
    }
    e=begin(1,1,0);assert(!operation(GSC_ENTITY_LINK_ATTACH)&&!links);
    e=begin(1,0,1);assert(!EntityLinkCapable(&ref)&&!EntitySetOrigin(NULL,&ref,position,NULL,0));
    e=bound(1);++cod1EntityGeneration[CAR];
    assert(G_Cod1ScriptItemLinkFrame(e)==-1&&links==3);
    e=bound(1);++cod1EntityGeneration[SLOT];
    assert(G_Cod1ScriptItemLinkFrame(e)==-1&&links==3);
    e=bound(1);cod1SentientByEntity[SLOT]=1;
    assert(!EntityLinkCapable(&ref)&&G_Cod1ScriptItemLinkFrame(e)==-1&&links==3);
    e=bound(1);e->targetname="different";pickup();
    assert(!uses&&!events&&!freed&&g_entities[0].health==50&&!EntityLinkCapable(&ref));
    e=bound(1);g_entities[0].health=client.ps.stats[STAT_HEALTH]=200;pickup();
    assert(!uses&&!events&&!freed&&Cod1HealthCurrent(&ref)&&G_Cod1ScriptItemLinkFrame(e)==1);
    for(int f=32;f<=35;f++){
        e=bound(1);fault=f;
        assert(G_Cod1ScriptItemLinkFrame(e)==-1&&links==4&&G_Cod1BspHealthStatus(&ref)<0);
    }
    for(int stage=1;stage<=3;stage++){
        e=bound(1);fault=40+stage;pickup();
        assert(!freed&&links==3&&e->r.contents==0x4567&&g_entities[0].health==(stage==1?50:100));
        e=bound(1);fault=50+stage;pickup();
        assert(freed&&uses==1&&events==1&&g_entities[0].health==100);
    }
    e=bound(1);fault=61;pickup();
    assert(!events&&!uses&&!freed&&g_entities[0].health==50&&G_Cod1BspHealthStatus(&ref)==1);
    fault=0;pickup();assert(freed&&g_entities[0].health==100);
    puts("PASS suspended BSP health: finish, pose, link, unlink, pickup, reentry and generations");
    return 0;
}
"""


def source():
    links = read("gsc_host/g_cod1_entity_links.inc")
    items = read("g_items.c")
    host = read("gsc_host/g_cod1_entity_host.c")
    # Keep the existing descriptor, real map dispatch and delayed receipt.
    # Run the actual FinishSpawningItem instead of the model getter fixture's
    # hand-completed final phase. The simulated server owns only the box.
    base = script.build().split("static Cod1LiveItem row;")[0]
    start = base.index(" if(linked){", base.index("static void setup("))
    end = base.index("\n}", start)
    base = base[:start]+base[end:]
    base = base.replace('e->targetname="auto1636";',
                        'e->targetname="test_kit";e->spawnflags=linked;e->s.origin[2]=10;')
    base = base.replace("void Touch_Item(gentity_t *e,gentity_t *o,trace_t *t){assert(0);}", "")
    base = base.replace("++links;e->r.linked=qtrue;++e->r.linkcount;", """
    ++links;e->r.linked=qtrue;++e->r.linkcount;
    for(int i=0;i<3;i++){
        e->r.absmin[i]=(e->r.currentOrigin[i]+e->r.mins[i])-1;
        e->r.absmax[i]=(e->r.currentOrigin[i]+e->r.maxs[i])+1;
    }""")
    unrelated = span(PLAYER, "static struct {GscTreeModel tree;", "static void EntityError(")
    unrelated = "\n".join(line for line in unrelated.splitlines() if not line.startswith((
        "static int cod1ActorByEntity", "#define G_Cod1BspHealth", "#define ScriptItemBody")))
    return "\n".join([
        base, HOST, unrelated,
        function(host, "static int EntitySetOrigin("),
        span(links, "typedef struct {GscEntityRef owner,parent;", "static void EntityVisitBorn("),
        span(links, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        span(links, "static int EntityLinkCapable(", "/* Scripted action state"),
        span(links, "static void EntityLinkPose(", "/* A normal record"),
        span(links, "static int EntityLinkDetachChecked(", "/* GAME 450C0"),
        span(links, "int G_Cod1TriggerLinkEnabled(", '#include "g_cod1_contact_item.inc"'),
        TOUCH,
        span(items, "#define RESPAWN_SP", "qboolean G_Cod1NativeHealthItem("),
        function(items, "qboolean G_Cod1NativeHealthItem("),
        function(items, "int Pickup_Health("), function(items, "void Touch_Item("), RUN,
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    includes = ["/I"+str(base / folder) for base in (GAME, SRC)
                for folder in ("", "gsc_host", "cod1_gsc")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "health.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, *includes,
                        "health.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "health.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()

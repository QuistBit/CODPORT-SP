"""Exercise the active spawnTurret owner, linkto and .angles through both map VMs."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_player_link_test as player
from run_campaign_player_link_test import ROOT, GAME, span, stage

OWNER = r"""
#include "bg_cod1_weapondef.h"
#include "bg_cod1_turret_constructor14.h"
#include "bg_cod1_turret_target.h"
#include "cod1_precache.h"
static struct {
 unsigned epoch,incarnation,id,failed,registered[2],complete[2];
 GscSession*session;
}gscTestItem;
static int gscTestStopRequested,gscTestCompleted;
static GscSession*gscTestSession;
static uint64_t gscTestId;
static unsigned revision;
static cwDef_t def;
unsigned CW_RegistryRevision(void){return revision;}
const cwDef_t*CW_Get(int i){return i?NULL:&def;}
static int GscTurretPrecachePrivate(const void*p,size_t n){return 0;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){
 if(e!=g_entities+DUMMY)return 0;*r=dummy;return e->inuse;
}
#define G_Cod1ItemLifecycleOwns(q) 0
#define G_Cod1ItemLifecycleSetAngles(...) 0
#define G_Cod1PathTriggerRelink(...) (abort(),0)
#define G_Cod1GscTestCarbineSpawnAllowed(...) 0
#define cod1CarbineSpawn 0
#define cod1CarbineSpawnEpoch 0
#define cod1EntityEpoch 51
#define EntityValidate(u,r) G_Cod1EntitySameAllocation(r)
#define EntityDiagnosticsEnabled() 0
#define ActorTeleportPublish(r) 1
#define G_Cod1PlayerLinkScale(...) 0
int G_Cod1PlayerLinkReady(const GscEntityRef*r){return 0;}
void trap_LinkEntity(gentity_t*e){
 assert(e==g_entities+DUMMY);
 updates++;e->r.linked=qtrue;
 if(scenario==5)dummy.generation++;
}
"""
CHECK = r"""
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");maps\\vehicle::mount(d,m);}";
 if(!strcmp(path,"maps/vehicle.gsc"))
  text=scenario==1?"mount(d,m){d linkto(m,\"absent\",(0,0,0),(0,0,0));}":
   "mount(d,m){d linkto(m,\"tag_test\",(2,0,0),(0,0,0));d.angles=(1,2,3);"
   "d.angles=m.angles;wait 0.05;d unlink();}";
 if(!text)return 0;src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void setup(GscSession*s,uint64_t id){
 GscTurretFactoryRow*r=gscFactoryTurrets;
 C1TS14Weapon weapon={0};C1TS14EntityInput q={0};gentity_t*e=g_entities+DUMMY;
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));
 EntityLinksReset();reads=updates=0;tagX=4;
 level.time=700;level.framenum=20;
 dummy.generation=15;car.generation=12;revision=1;
 gscTestItem.session=gscTestSession=s;gscTestItem.id=gscTestId=id;
 gscTestItem.epoch=42;gscTestItem.incarnation=1;gscTestItem.complete[1]=gscTestItem.registered[1]=1;
 g_entities[CAR].s.density=COD1_VEHICLE_NET_MARKER;
 g_entities[CAR].r.currentOrigin[1]=2;g_entities[CAR].r.currentAngles[1]=90;
 r->owner=dummy;r->session=s;r->sessionId=id;r->program=11;r->serial=gscFactoryTurretSerial=9;
 r->itemIncarnation=1;r->itemEpoch=42;r->present=r->committed=1;r->registry=1;r->resource=&def;
 weapon.weaponId=1;q.time=level.time;
 assert(C1TS14_Construct(&weapon,&q,&r->record,&r->spawn));
 r->handler=r->spawn.handler;r->due=r->spawn.nextThink;
 e->classname="misc_turret";e->inuse=e->takedamage=qtrue;
 e->s.eType=ET_GENERAL;e->r.contents=r->spawn.contents;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
 e->health=r->spawn.health;e->damage=r->spawn.damage;e->r.linked=qtrue;
 VectorCopy(r->spawn.mins,e->r.mins);VectorCopy(r->spawn.maxs,e->r.maxs);
 G_SetOrigin(e,r->spawn.origin);G_SetAngle(e,r->spawn.angles);e->s.apos.trType=TR_INTERPOLATE;
 r->pos=e->s.pos;r->apos=e->s.apos;
 r->modelIndex=e->s.modelindex=6;e->model="xmodel/gun";r->modelPath=e->model;
 strcpy(r->model,e->model);strcpy(r->modelResource.name,e->model);
 r->modelResource.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;r->modelResource.bytes=sizeof(r->modelResource);
 r->modelResource.operation=COD1_MODEL_RESOURCE_QUERY;r->modelResource.scene=3;r->modelResource.slot=4;
 assert(GscTurretFactoryBody(r)&&EntityLinkCapable(&dummy));
}
static void trial(int stack,int bad){
 char error[1024]={0};uint64_t id,generation;int ok;
 GscEntityExecutionCertificate proof;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={NULL,NULL,EntityGetOrigin,EntityGetAngles,EntitySetAngles};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscTurretFactoryRow*r=gscFactoryTurrets;gentity_t*e=g_entities+DUMMY;
 GscSession*s;scenario=bad;controls.setorigin=entity_write;g_gametype.integer=GT_SINGLE_PLAYER;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d %s\n",#call,stack,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 setup(s,id);
 MUST(G_Cod1TurretFactoryThreadRead(&dummy,&proof));
 if(bad==2)r->committed=0;
 if(bad==3)revision++;
 if(bad==4)e->s.apos.trBase[1]++;
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(bad>=1&&bad<=5){
  MUST(!ok&&updates==(bad==5));
  if(bad!=1)MUST(!proof.current(&proof.owner,proof.serial));
 }else{
  MUST(ok&&reads==1&&updates==2&&cod1EntityLinks[DUMMY].named);
  MUST(e->r.currentAngles[1]==90&&e->s.apos.trType==TR_STATIONARY&&proof.current(&proof.owner,proof.serial));
  MUST(!G_Cod1TurretFactoryMove(&dummy,NULL,(float[]){1,NAN,3},0)&&e->r.currentAngles[1]==90);
  if(bad==6)car.generation++;
  if(bad==7)r->modelResource.scene=0;
  if(bad==6||bad==7){
   MUST(!G_Cod1EntityLinkRunEntity(e)&&updates==2);
  }else{
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==3&&reads==2);
   MUST(fabsf(e->r.currentOrigin[1]-8)<0.001f&&e->s.pos.trType==TR_INTERPOLATE);
   tagX=13;g_entities[CAR].r.currentOrigin[1]=9;
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==4&&reads==3);
   MUST(fabsf(e->r.currentOrigin[1]-24)<0.001f&&r->spawn.origin[1]==0);
   for(int i=0;i<2;i++){
    level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   }
   MUST(!cod1EntityLinks[DUMMY].parent.epoch&&!cod1EntityLinks[DUMMY].named&&
        e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
   MUST(proof.current(&proof.owner,proof.serial)&&G_Cod1EntityLinkRunEntity(e)&&updates==4);
   MUST(G_Cod1TurretFactoryBeforeFree(&dummy)&&!proof.current(&proof.owner,proof.serial));
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int i=0;i<2;i++)for(int j=0;j<8;j++)trial(i,j);
 puts("PASS turret owner, linkto, angles, moving vehicle tag, detach and stale state in two VMs");
}
"""

def source():
    def section(name, start, end):
        return span((GAME / name).read_text(encoding="utf-8"), start, end)

    host = "gsc_host/g_cod1_entity_host.c"
    links = (GAME / "gsc_host/g_cod1_entity_links.inc").read_text(encoding="utf-8")
    pre = player.PRE.split("void G_SetOrigin(")[0]
    pre = pre.replace("@MODEL@", section("g_cod1_entity_host.h", "typedef struct {\n    cod1SpatialActorKey_t", "/* This state belongs"))
    pre = "\n".join(line for line in pre.splitlines() if not line.startswith("#define G_Cod1TurretFactory"))
    utils = (GAME / "g_utils.c").read_text(encoding="utf-8")

    def routine(function):
        first = utils.index("void " + function + "(")
        return utils[first:utils.index("\n}", first) + 2]

    return "\n".join([
        pre, routine("G_SetOrigin"), routine("G_SetAngle"), OWNER,
        section("gsc_host/g_cod1_turret_factory.inc", "typedef struct {\n int present,", "/* Only a committed native spawn"),
        section(host, "static int EntityGetPose(", "/* Native GetOrigin is a method"),
        section(host, "static int EntityGetAngles(", "static int ScriptSetModelReady("),
        span(links, "typedef struct {GscEntityRef owner,parent;", "static void EntityVisitBorn("),
        span(links, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        span(links, "static int EntityLinkCapable(", "/* Scripted action state"),
        span(links, "static void EntityLinkPose(", "/* A normal record"),
        span(links, "static int EntityLinkDetachChecked(", "/* GAME 450C0"),
        span(links, "int G_Cod1TriggerLinkEnabled(", "/* Only a bound immediate item"),
        span(player.TEST, "static int lookup(", "static int script("),
        CHECK,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

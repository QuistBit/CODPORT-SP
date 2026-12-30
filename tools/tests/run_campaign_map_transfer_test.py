"""Cross the actual mission producer, two GSC Sessions and a real inventory.

The server, VFS, connected player completion and registration callbacks are
recording boundaries. The companion tests exercise those boundaries separately.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_mission_transition_test as transition
import run_campaign_player_transfer_test as inventory
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
@BASE@
static int gscTestBusy,gscTestPreparingEarly,cod1PlayerNativeBusy,cod1PlayerNativeCancelled;
static int registrations,activity,seen,weaponCommands,stageFault,second;
static int G_Cod1GscNativeCampaignActive(void){return valid_map;}
static int PlayerNativePlayer(const GscEntityRef*r){return G_Cod1EntitySameAllocation(r);}
static int PlayerNativeRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
#include "g_cod1_player_lifetime.h"
#undef G_Cod1PlayerLifetimeActivity
@LIFE@
static cod1PlayerLifetime_t life;
static int G_Cod1PlayerLifetimeRead(const GscEntityRef *q,cod1PlayerLifetime_t *out){
 if(!G_Cod1EntitySameAllocation(q))return 0;*out=life;return 1;
}
static int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t *l){
 return PlayerNativePlayer(&l->entity)&&l->completion==life.completion;
}
static void G_Cod1PlayerLifetimeActivity(gentity_t *p){assert(p==g_entities);activity++;}
static struct {
 int phase,ready,cancelled;
 char path[64];
 uint64_t epoch,id;
 cod1PlayerLifetime_t completed_spawn;
 GscSession *session;
} gscTestClientStartup;
static int GscTestClientStartupCurrent(void *p,int prepared){
 assert(p==&gscTestClientStartup&&prepared);
 return G_Cod1PlayerLifetimeSameCompleted(&gscTestClientStartup.completed_spawn)&&valid_map;
}
int trap_Milliseconds(void){return 900;}
@HEALTH@
@INVENTORY@
#include "gsc_host/g_cod1_campaign_player_host.inc"
static int GscTestItemCarry(int def,char *error,size_t n){
 const cwDef_t *w=CW_Get(def);assert(w);
 assert(!Q_stricmp(w->name,"thompson")||!Q_stricmp(w->name,"thompson_semi")||!Q_stricmp(w->name,"kar98k"));
 registrations++;
 if(stageFault==1&&registrations==2)return 0;
 if(stageFault==2&&registrations==2)life.completion++;
 if(stageFault==3&&registrations==2)client.ps.origin[0]++;
 return 1;
}
#include "gsc_host/g_cod1_campaign_transfer_host.inc"
static cod1CampaignTransfer_t packet;
static int setvar(void*u,uint64_t id,int t,const GscCvarEvent*q,char*e,size_t n){
 assert(second&&!strcmp(q->name,"seen")&&!strcmp(q->value,"yes"));
 if(q->phase==GSC_CVAR_SET)seen++;
 return 1;
}
@HOSTS@
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/a.gsc"))text="main(){wait .05;maps\\carry::send();}";
 if(!strcmp(path,"maps/b.gsc"))text="main(){maps\\carry::receive();}";
 if(!strcmp(path,"maps/carry.gsc")){
  if(!second)text=
   "send(){game[\"gaveweapons\"]=1;game[\"friends\"][0][\"gear\"]=\"helmet\";"
   "missionSuccess(\"burnville\",true);wait .05;game[\"final\"]=17;}";
  else text=
   "receive(){if(game[\"gaveweapons\"]==1&&game[\"friends\"][0][\"gear\"]==\"helmet\"&&"
   "game[\"final\"]==17)setcvar(\"seen\",\"yes\");}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
#define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d fault=%d %s\n",#call,stack,stageFault,error);abort();}}while(0)
static void trial(int stack,int fault){
 char error[512]={0};
 @DECLARATIONS@
 stageFault=fault;seen=activity=registrations=weaponCommands=0;
 for(second=0;second<=1;second++){
  numCommands=serverCommands=paused=0;cheats=stack;valid_map=1;
  memset(&client,0,sizeof(client));memset(&gscTestClientStartup,0,sizeof(gscTestClientStartup));
  memset(&life,0,sizeof(life));life.entity=(GscEntityRef){41,0,3};life.completion=8+second;
  life.spawn_count=client.ps.persistant[PERS_SPAWN_COUNT]=5+second;
  level.clients=&client;level.time=700;level.framenum=20;
  client.pers.connected=CON_CONNECTED;g_entities[0].inuse=1;g_entities[0].client=&client;g_entities[0].r.linked=1;
  g_entities[0].health=client.ps.stats[STAT_HEALTH]=client.ps.stats[STAT_MAX_HEALTH]=100;
  g_gametype.integer=GT_SINGLE_PLAYER;g_reloading.integer=0;controls.setorigin=entity_write;
  @SESSION@
  MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
  MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
  MUST(gsc_session_select_map_game_array(s,error,sizeof(error)));
  MUST(gsc_session_select_sparse_numeric_arrays(s,error,sizeof(error)));
  MUST(gsc_session_select_r238_array_value_cow(s,error,sizeof(error)));
  MUST(gsc_session_load(s,second?"maps/b.gsc":"maps/a.gsc",1,&gscTestId,error,sizeof(error)));
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  GscTestMissionReset();MUST(GscTestMissionBegin());
  gscTestClientStartup.epoch=41;gscTestClientStartup.id=gscTestId;gscTestClientStartup.session=s;
  gscTestClientStartup.phase=1;
  strcpy(gscTestClientStartup.path,"maps/burnville.gsc");
  MUST(G_Cod1CampaignSupport()&&!G_Cod1CampaignSupport());
  if(!second){
   int ac=WP_THOMPSON,cc=BG_FindClipForWeapon(WP_THOMPSON);
   playerState_t *ps=&client.ps;
   g_entities[0].health=ps->stats[STAT_HEALTH]=59;
   ps->weapons[WP_THOMPSON/32]|=(int)(1u<<(WP_THOMPSON%32));
   ps->weapons[WP_KAR98K/32]|=(int)(1u<<(WP_KAR98K%32));
   ps->weapon=WP_THOMPSON;ps->cod1Slots[1]=WP_KAR98K;ps->cod1Slots[2]=WP_THOMPSON;
   CW_SetMode(ps,WP_THOMPSON,CW_Find("thompson_semi"));
   ps->ammo[ac]=92;ps->ammoclip[cc]=13;ps->cod1Rechamber=CW_BoltBit(WP_KAR98K);
   cod1PlayerHealthFields[0]=(Cod1PlayerHealthFields){life.entity,life.spawn_count,1,71};
   MUST(gsc_session_start(s,gscTestId,level.time,error,sizeof(error)));
   level.time+=50;MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error)));
   MUST(gscChangeLevel.persistent&&gscChangeLevel.phase==1&&GscChangeFrame());
   /* Player is snapshotted at request, game[] survives until departure. */
   ps->ammo[ac]=2;g_entities[0].health=42;
   level.time+=50;MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error)));
   level.time=1800;MUST(GscChangeFrame());level.time+=100;MUST(GscChangeFrame());
   MUST(numCommands==1&&!strcmp(queued,stack?"spdevmap burnville\n":"spmap burnville\n"));
   packet.version=COD1_CAMPAIGN_TRANSFER_API;packet.bytes=sizeof(packet);strcpy(packet.target,"burnville");
   life.completion++;
   MUST(G_Cod1CampaignTransfer(COD1_CAMPAIGN_TAKE,&packet)==-1);
   life.completion--;
   MUST(G_Cod1CampaignTransfer(COD1_CAMPAIGN_TAKE,&packet)==1);
   MUST(G_Cod1CampaignTransfer(COD1_CAMPAIGN_TAKE,&packet)==-1);
   MUST(Cod1CampaignPayloadValid(&packet,"burnville"));
  }else{
   if(fault==4)packet.id++;
   if(fault==5)packet.graphBytes--;
   MUST(G_Cod1CampaignTransfer(COD1_CAMPAIGN_ARRIVE,&packet)==1);
   MUST(G_Cod1CampaignTransfer(COD1_CAMPAIGN_ARRIVE,&packet)==-1);
   memset(&packet,0,sizeof(packet));memset(cod1PlayerHealthFields,0,sizeof(cod1PlayerHealthFields));
   gscTestClientStartup.completed_spawn=life;
   gscTestClientStartup.phase=2;gscTestClientStartup.ready=1;
   gscTestBusy=1;
   if(fault){
    MUST(!GscCarryApply(error,sizeof(error))&&!activity&&!weaponCommands);
    MUST(g_entities[0].health==100&&client.ps.weapon==WP_NONE&&!client.ps.ammo[WP_THOMPSON]);
    MUST(!cod1PlayerHealthFields[0].present&&!seen);
   }else{
    MUST(GscCarryApply(error,sizeof(error))&&GscCarryApply(error,sizeof(error)));
    MUST(registrations==3&&activity==1&&weaponCommands==1);
    MUST(g_entities[0].health==59&&client.ps.stats[STAT_HEALTH]==59&&client.ps.weapon==WP_THOMPSON);
    MUST(client.ps.ammo[WP_THOMPSON]==92&&client.ps.ammoclip[BG_FindClipForWeapon(WP_THOMPSON)]==13);
    MUST(!Q_stricmp(CW_PSDef(&client.ps)->name,"thompson_semi"));
    MUST(client.ps.cod1Slots[1]==WP_KAR98K&&client.ps.cod1Slots[2]==WP_THOMPSON);
    MUST(client.ps.cod1Rechamber==CW_BoltBit(WP_KAR98K)&&client.ps.persistant[PERS_SPAWN_COUNT]==6);
    MUST(PlayerHealthFieldCurrent(&life.entity,cod1PlayerHealthFields)&&cod1PlayerHealthFields[0].maximum==71);
    MUST(gsc_session_start(s,gscTestId,level.time,error,sizeof(error))&&seen==1);
   }
   gscTestBusy=0;
  }
  GscCarryRetire();GscTestMissionReset();
  MUST(gsc_session_destroy(s,error,sizeof(error)));gscTestSession=NULL;
 }
}
int main(void){
 cwTableHost_t bank={NULL,WRCurrent,WRList,WRRead};
 assert(CW_LoadOriginalTable(&bank)==48);
 for(int m=0;m<2;m++){
  for(int fault=0;fault<=5;fault++)trial(m,fault);
  printf("PASS mode=%d request, victory, paired handoff, new session, inventory before GSC, 5 atomic refusals\n",m);
 }
 return 0;
}
"""


def source():
    def cut(t, a, b):
        start = t.index(a)
        return t[start:t.index(b, start)]

    game = ROOT / "src/game"
    health = (game / "gsc_host/g_cod1_player_health_fields.inc").read_text(encoding="utf-8")
    fields = cut(health, "typedef struct {", "static int PlayerHealthFieldStoragePrivate(")
    fields += cut(health, "static int PlayerHealthFieldCurrent(", "int G_Cod1PlayerHealthFieldKnown(")
    life = inventory.fragment(CAMPAIGN / "src/game" / "g_cod1_player_lifetime.h", "typedef struct {", "/* Internal owner contract")
    level = transition.source()
    base = "#define COD1_WEAPONDEF_IMPLEMENTATION\nstatic int weaponCommands;\n"
    base += cut(level, "#include <assert.h>", "/* This diagnostic profile")
    base = base.replace('static struct {int native;} gscCampaignOwner47={1};',
                        '#include "gsc_host/g_cod1_campaign_entry47.h"\n'
                        'static struct {int native;c1cp47Profile profile;} gscCampaignOwner47={1,C1CP47_PROFILE_BURNVILLE};')
    base = base.replace("assert(slot==-1);strcpy(last,s);",
                        'if(slot==0){assert(!strcmp(s,va("cod1scriptweapon %d",WP_THOMPSON)));++weaponCommands;return;}'
                        'assert(slot==-1);strcpy(last,s);')
    handlers = cut(level, "static int fail(", "static int setvar(")
    handlers += cut(level, "static int lookup(", "static int script(")
    player = cut(inventory.source(), '#include "bg_cod1_inventory.h"', "static cod1AmmoRegistryReceipt_t registry;")
    player = player.replace("int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}", "")
    declarations = cut(level, "GscSessionHost source=", " int ok;")
    create = cut(level, "s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(", " #define MUST(call)")
    return (CHECK.replace("seen,weaponCommands,stageFault", "seen,stageFault")
            .replace("@BASE@", base).replace("@HEALTH@", fields).replace("@INVENTORY@", player)
            .replace("@LIFE@", life).replace("@HOSTS@", handlers)
            .replace("@DECLARATIONS@", declarations).replace("@SESSION@", create))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("pak0", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        inventory.bank(path, args.pak0)
        inventory.table_source(path)
        (path / "maps.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "maps.c", "table.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "maps.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

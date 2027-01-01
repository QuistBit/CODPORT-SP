"""Exercise player slot calls through both VMs, Session, GAME and the original SP weapon table."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import extract, routine
from run_campaign_player_transfer_test import bank, table_source
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage


CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_inventory.h"
#include "bg_cod1_stance.h"
#include "g_cod1_ammo_inventory.h"

void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_Error(int code,const char*fmt,...){abort();}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
void __cdecl G_DPrintf(const char*fmt,...){(void)fmt;}
static unsigned switches;
static char sent[64];
void trap_SendServerCommand(int slot,const char *command){
 assert(slot==0&&!switches&&command&&strlen(command)<sizeof(sent));
 ++switches;strcpy(sent,command);
}
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
static int scenario,completion,models,publications,gscTestStopRequested;
static int cod1EntityReady=1;
static gclient_t client;
static uint64_t cod1EntityEpoch=51;
static GscEntityRef owner={51,0,6};
static int G_Cod1MapEntities(void){return 1;}
static int EntityValidate(void*u,const GscEntityRef*e){return !memcmp(e,&owner,sizeof(owner));}
static void EntityError(char*p,size_t n,const char*m){if(p&&n)snprintf(p,n,"%s",m);}
#define GscTestError EntityError
typedef struct {int stamp;} cod1PlayerLifetime_t;
static int G_Cod1PlayerLifetimeRead(const GscEntityRef*r,cod1PlayerLifetime_t*out){
 out->stamp=completion;return EntityValidate(NULL,r);
}
static int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t*r){return r->stamp==completion;}
static int PlayerNormalHealthBorrowed(const void*p,size_t n){return 0;}
static int AmmoInventoryPoolSafe(void){return 1;}
static int AmmoInventoryPrivate(const void *p,size_t n){return 0;}
static struct { int active, cancelled; uint64_t serial; } cod1AmmoInventoryGuard;
static uint64_t cod1AmmoInventorySerial;
@STATE@
static int PlayerMaxAmmoInvoke(const GscPlayerNativeRequest*a,GscPlayerNativeResult*b,
 char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
extern int GscMapPlayerSessionTake(const GscPlayerNativeRequest*,GscPlayerNativeResult*,int(*)(void*),void*,uint64_t,int);
static int player(void*u,const GscPlayerNativeRequest*input,GscPlayerNativeResult*output,
 char*error,size_t size,int(*current)(void*),void*lease){
 if(input->kind==GSC_PLAYER_TAKE_WEAPON&&scenario==27)client.pers.connected=CON_DISCONNECTED;
 if(input->kind==GSC_PLAYER_SET_SLOT_WEAPON){
  assert(input->player.epoch==51&&input->weapon_slot>=1&&input->weapon_slot<=5);
  GscPlayerNativeRequest copy=*input;
  assert(GscMapPlayerSessionTake(&copy,output,current,lease,51,level.time)==-1);
  if(scenario==10)level.time++;
  if(scenario==11)client.pers.connected=CON_DISCONNECTED;
 }
 @ROUTE@
 return PlayerLegacyInvoke(input,output,error,size,current,lease);
}
@ITEMS@
static int GscTestItemIdentity(const GscTestItemScene *lease){
 return lease->id==gscTestItem.id&&lease->session==gscTestItem.session&&
        lease->epoch==gscTestItem.epoch&&lease->map_epoch==51;
}
static int GscTestItemTime(const GscTestItemScene*lease,int t){
 return GscTestItemIdentity(lease)&&gscTestItemInitialization&&level.time==500+t;
}
static int GscTestItemPrepared(const GscTestItemScene*v){abort();return 0;}
static int GscTestItemMarker(const GscTestItemScene*lease,int t,int running){
 return GscTestItemIdentity(lease)&&lease->marker_ready&&!gscTestItem.failed&&
        (!running||GscTestItemTime(lease,t));
}
static char modelNames[MAX_MODELS][MAX_QPATH];
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t *r){
 assert(r&&r->bytes==sizeof(*r)&&r->version==COD1_PRECACHE_VERSION&&*r->name&&gscTestItemBusy);
 ++models;return scenario==21?0:1;
}
void trap_GetConfigstring(int index,char *buffer,int capacity){
 assert(index>CS_MODELS&&index<CS_MODELS+MAX_MODELS&&capacity>=MAX_QPATH);
 strcpy(buffer,modelNames[index-CS_MODELS]);
}
void trap_SetConfigstring(int index,const char *value){
 cod1ItemState_t state;
 if(index>CS_MODELS&&index<CS_MODELS+MAX_MODELS){
  assert(*value&&strlen(value)<MAX_QPATH);strcpy(modelNames[index-CS_MODELS],value);return;
 }
 assert(index==CS_COD1_ITEM_PRECACHE&&CI_DecodeState(value,&state)&&
        !memcmp(state.registered,gscTestItem.registered,sizeof(state.registered))&&
        state.operation_id==gscTestItem.operation_id&&state.fingerprint==CI_Fingerprint());
 ++publications;
 if(scenario==12)completion++;
 if(scenario==13)client.ps.cod1Slots[1]=0;
 if(scenario==14)client.ps.origin[0]=27;
 if(scenario==15)gscTestItem.epoch++;
 if(scenario==16)cod1AmmoInventoryGuard.cancelled=1;
 if(scenario==17)cod1PlayerNativeCancelled=1;
}
@PUBLISH@
static int G_Cod1EntityCapture(const gentity_t *ent,GscEntityRef *out){
 assert(ent==g_entities);*out=owner;return 1;
}
#define gscTestSession gscTestItem.session
#define gscTestId gscTestItem.id
#define G_Printf(...) ((void)0)
@INVENTORY@
#undef G_Printf
#undef gscTestId
#undef gscTestSession
static int cert(uint64_t n){return n==51;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *e=owner;*f=1;return 1;
}
static int unused(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int shell(void*u,uint64_t id,int now,const GscShellshockEvent*e,char*m,size_t n){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/start.gsc"))text="main(){e=getent(\"hero\",\"targetname\");e shared\\kit::load();}";
 if(!strcmp(path,"shared/kit.gsc")){
  const char*bad[]={"","",
    "load(){self setWeaponSlotWeapon(\"primary\");}",
    "load(){self setWeaponSlotWeapon(\"none\",\"thompson\");}",
    "load(){self setWeaponSlotWeapon(2,\"thompson\");}",
    "load(){self setWeaponSlotWeapon(\"primary\",1);}",
    "load(){self setWeaponSlotWeapon(\"primary\",\"\");}",
    "load(){self setWeaponSlotWeapon(\"primary\",\"colt\");}",
    "load(){self setWeaponSlotWeapon(\"primary\",\"unknown\");}"};
   if(scenario==22||scenario==27)text=
    "load(){w=self getWeaponSlotWeapon(\"primaryb\");self takeWeapon(w);}";
   else if(scenario==23)text="load(){self takeWeapon(\"missing_name\");}";
   else if(scenario==24)text="load(){self giveWeapon(\"none\");}";
   else if(scenario==25)text="load(){self switchToWeapon(\"none\");}";
   else if(scenario==26)text="load(){self takeWeapon(\"none \");}";
   else if(scenario==28)text=
    "load(){w=self getWeaponSlotWeapon(\"primaryb\");self takeWeapon(w);"
    "self giveWeapon(\"panzerfaust\");self switchToWeapon(\"panzerfaust\");}";
   else if(scenario==29)text=
    "load(){self giveWeapon(\"panzerfaust\");wait 0.05;self takeWeapon(\"panzerfaust\");}";
   else if(scenario==30||scenario==32)text=
    "load(){self giveWeapon(\"kar98k_sniper\");self takeAllWeapons();}";
   else if(scenario==31)text=
    "load(){wait 0.05;self giveWeapon(\"kar98k_sniper\");}";
   else if(scenario>=2&&scenario<=8)text=bad[scenario];
  else if(scenario<2)text=
    "load(){precacheItem(\"colt\");"
    "if(self hasWeapon(\"thompson\"))return;"
    "a=self getCurrentWeapon();b=self getWeaponSlotWeapon(\"primary\");"
    "if(a==b)self setWeaponSlotWeapon(\"PRIMARYB\",\"thompson\");"
    "else self SETWEAPONSLOTWEAPON(\"primary\",\"THOMPSON\",1);"
    "if(self hasWeapon(\"thompson\"))precacheItem(\"mp40\");"
    "wait 0.05;v=self getWeaponSlotWeapon(\"primaryb\");"
    "if(v==\"thompson\")self setWeaponSlotWeapon(\"primaryb\",\"none\");"
    "else self setWeaponSlotWeapon(\"primary\",\"none\");"
    "wait 0.05;if(a==b)self setWeaponSlotWeapon(\"primaryb\",\"thompson\");"
    "else self setWeaponSlotWeapon(\"primary\",\"thompson\");}";
  else text="load(){self setWeaponSlotWeapon(\"primaryb\",\"thompson\");}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int kind){
 char error[512]={0};
 uint64_t id;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,unused,EntityValidate};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscSessionShellshockHost shellshock={NULL,shell};
 GscSessionPrecacheItemHost items={NULL,GscTestItemPublish};
 GscMapExecutionCertificate map={51,cert};
 GscSession*s;
 playerState_t before;
 int ok,active=kind==1?2:1,slot=3-active,weapon=CW_Find("thompson")+1;
 scenario=kind;models=publications=0;completion=1;controls.setorigin=unused;
 switches=0;sent[0]=0;
 memset(modelNames,0,sizeof(modelNames));
 memset(&client,0,sizeof(client));client.pers.connected=CON_CONNECTED;
 level.clients=&client;level.maxclients=1;g_entities[0].client=&client;
 g_gametype.integer=GT_SINGLE_PLAYER;level.time=500;
 client.ps.weapon=WP_KAR98K;client.ps.cod1Slots[active]=WP_KAR98K;
 client.ps.cod1Slots[slot]=WP_GARAND;
 COM_BitSet(client.ps.weapons,WP_GARAND);COM_BitSet(client.ps.weapons,WP_KAR98K);
 client.ps.stats[STAT_COD1_MODE]=1025;client.ps.cod1Rechamber=CW_BoltBit(WP_KAR98K);
 client.ps.ammoclip[BG_FindClipForWeapon(WP_GARAND)]=3;
 client.ps.ammo[BG_PlayerAmmoIndex(&client.ps,WP_THOMPSON)]=9;
 if(kind==22||kind==27||kind==28||kind==29){
  client.ps.cod1Slots[slot]=WP_NONE;
  COM_BitClear(client.ps.weapons,WP_GARAND);
 }
 before=client.ps;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,&shellshock,NULL,NULL,NULL,&items,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d %s\n",#call,stack,kind,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 if(kind!=9)MUST(gsc_session_select_map_player_methods(s,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/start.gsc",1,&id,error,sizeof(error));
 if(ok){
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  memset(&gscTestItem,0,sizeof(gscTestItem));
  gscTestItem.session=s;gscTestItem.map_epoch=51;gscTestItem.id=id;
  gscTestItem.epoch=UINT64_C(0x100000001);gscTestItem.marker_ready=1;
  gscTestItem.registry_revision=CW_RegistryRevision();gscTestItem.fingerprint=CI_Fingerprint();
  gscTestItemInitialization=kind!=18;
  if(kind>=30)gscTestItem.mode=43;
  if(kind==32){gscTestItem.startupPlayer=owner;++gscTestItem.startupPlayer.generation;}
  if(kind==19)gscTestItem.registered[weapon]=1;
  if(kind==20)gscTestItem.registry_revision++;
  ok=gsc_session_start(s,id,500,error,sizeof(error));
 }
 if(kind==30){
  int def=-1,rifle=0;
  MUST(ok&&!publications&&PlayerNativeWeapon("kar98k_sniper",&def,&rifle));
  MUST(!COM_BitCheck(client.ps.weapons,rifle)&&!client.ps.weapon&&gscTestItem.startupWeapons[rifle]);
  ++owner.generation;
  MUST(!GscMapInventoryModels(error,sizeof(error))&&!publications);
  --owner.generation;
  MUST(GscMapInventoryModels(error,sizeof(error))&&publications==1&&models>0);
  MUST(gscTestItem.complete[def+1]&&!COM_BitCheck(client.ps.weapons,rifle));
  MUST(GscMapInventoryModels(error,sizeof(error))&&publications==1);
 }else if(kind==31){
  int def=-1,rifle=0;
  MUST(ok&&PlayerNativeWeapon("kar98k_sniper",&def,&rifle));
  level.time=550;gscTestItemInitialization=0;
  MUST(gsc_session_advance(s,id,550,error,sizeof(error))&&!publications);
  MUST(COM_BitCheck(client.ps.weapons,rifle)&&!gscTestItem.startupWeapons[rifle]);
 }else if(kind==22){
  MUST(ok&&!publications&&!memcmp(&before,&client.ps,sizeof(before)));
 }else if(kind==29){
  int def=-1,launcher=0,clip;
  MUST(ok&&!publications&&PlayerNativeWeapon("panzerfaust",&def,&launcher));
  clip=BG_FindClipForWeapon(launcher);
  MUST(COM_BitCheck(client.ps.weapons,launcher)&&client.ps.ammoclip[clip]==1);
  MUST(client.ps.cod1Slots[2]==launcher&&client.ps.weapon==WP_KAR98K);
  level.time=550;gscTestItemInitialization=0;
  MUST(gsc_session_advance(s,id,550,error,sizeof(error))&&!publications);
  MUST(!COM_BitCheck(client.ps.weapons,launcher)&&!client.ps.ammoclip[clip]&&!client.ps.cod1Slots[2]);
  MUST(client.ps.weapon==WP_KAR98K&&client.ps.cod1Slots[1]==WP_KAR98K);
  MUST(!memcmp(before.ammoclip,client.ps.ammoclip,sizeof(before.ammoclip)));
  MUST(!memcmp(before.ammo,client.ps.ammo,sizeof(before.ammo)));
 }else if(kind==28){
  int def=-1,launcher=0;
  char expected[64];
  MUST(ok&&!publications&&PlayerNativeWeapon("panzerfaust",&def,&launcher));
  snprintf(expected,sizeof(expected),"cod1scriptweapon %d",launcher);
  MUST(switches==1&&!strcmp(expected,sent));
  MUST(client.ps.weapon==launcher&&client.ps.cod1Slots[1]==WP_KAR98K&&client.ps.cod1Slots[2]==launcher);
  MUST(COM_BitCheck(client.ps.weapons,launcher)&&COM_BitCheck(client.ps.weapons,WP_KAR98K));
 }else if(kind<2||kind==14){
  MUST(ok&&models>0&&publications==(kind<2?3:1)&&gscTestItem.operation_id==(uint64_t)publications);
  MUST(gscTestItem.complete[weapon]&&gscTestItem.complete[CW_Get(weapon-1)->altIndex+1]);
  if(kind==14)before.origin[0]=27;
  COM_BitClear(before.weapons,WP_GARAND);COM_BitSet(before.weapons,WP_THOMPSON);
  before.cod1Slots[slot]=WP_THOMPSON;before.stats[STAT_COD1_MODE]=1024;
  MUST(!memcmp(&before,&client.ps,sizeof(before)));
  if(kind<2){
   level.time=550;gscTestItemInitialization=0;
   MUST(gsc_session_advance(s,id,550,error,sizeof(error)));
   COM_BitClear(before.weapons,WP_THOMPSON);before.cod1Slots[slot]=WP_NONE;
   MUST(!memcmp(&before,&client.ps,sizeof(before)));
   level.time=600;
   MUST(gsc_session_advance(s,id,600,error,sizeof(error))&&publications==3&&gscTestItem.operation_id==3);
   COM_BitSet(before.weapons,WP_THOMPSON);before.cod1Slots[slot]=WP_THOMPSON;
   MUST(!memcmp(&before,&client.ps,sizeof(before)));
  }
 }else{
  if(kind==13)before.cod1Slots[1]=0;
  MUST(!ok&&*error&&!memcmp(&before,&client.ps,sizeof(before)));
  MUST(publications==(kind>=12&&kind<=17?1:0));
 }
 MUST(switches==(kind==28||kind==30));
 MUST(!cod1PlayerNativeBusy&&!cod1AmmoInventoryGuard.active&&!gscTestItemBusy);
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 cwTableHost_t bank={NULL,WRCurrent,WRList,WRRead};
 assert(CW_LoadOriginalTable(&bank)==48);
 for(int mode=0;mode<2;mode++){
   for(int n=0;n<=32;n++)trial(mode,n);
   printf("PASS mode=%d slot switch, empty removal, launcher replacement and removal, cached grant and 24 refusals\n",mode);
 }
 return 0;
}
"""


def source():
    host = CAMPAIGN / "src/game/gsc_host"
    inv = host / "g_cod1_ammo_inventory.inc"
    impl = host / "g_cod1_player_natives.inc"
    items = host / "g_cod1_item_precache_host.inc"
    player = impl.read_text(encoding="utf-8")
    state = [
        extract(ROOT / "tools/tests/weapon_registry_cost_test.c", "static int WRCurrent(", "static int WRMask("),
        extract(impl, "typedef struct {", "/* Cleanup must survive"),
        extract(impl, "static void PlayerNativeActionReset(", "/* Stop/unload restores"),
        routine(impl, "static int PlayerNativeLease("),
        routine(impl, "static const char *PlayerStanceName("),
        '#include "gsc_host/g_cod1_player_slot_weapon.inc"',
        extract(inv, "static int AmmoInventoryMap(", "static int AmmoInventoryProject("),
        extract(inv, "/* Map receiver of GAME 15570", "/* Compare relevant fields"),
        player[player.rindex("static int PlayerLegacyInvoke("):player.index("const GscPlayerNativeHost *G_Cod1PlayerNativeHost(")],
    ]
    return (CHECK.replace("@STATE@", "\n".join(state))
            .replace("@ROUTE@", extract(impl, "    if(input->kind==GSC_PLAYER_GIVE_MAX_AMMO||",
                                        "    if(input->kind==GSC_PLAYER_SET_VIEWMODEL)"))
            .replace("@ITEMS@", extract(items, "typedef struct {", "/* A caller with an immediately proved") +
                     extract(items, "typedef struct {\n    GscTestItemScene lease;", "static int GscTestItemPrepared("))
            .replace("@INVENTORY@", routine(items, "static int GscMapInventoryModels("))
            .replace("@PUBLISH@", routine(items, "static int GscTestItemTransactionCurrent(") +
                     extract(items, "static int GscTestItemModel(", "static int GscTestItemCarry(")))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("pak0", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        bank(path, args.pak0)
        table_source(path)
        (path / "slots.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "slots.c", "table.c", ROOT / "src/game/q_shared.c",
                        "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "slots.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

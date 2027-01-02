"""Link player motion commands to GAME state and shared input processing."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import extract, routine
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_lean.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
static int cod1EntityReady=1;
static gclient_t client;
static GscEntityRef owner={51,0,6};
static int updates,scenario,fault,serial;
static struct {int msec;} pml;
static int G_Cod1MapEntities(void){return 1;}
static int EntityValidate(void*u,const GscEntityRef*e){return !memcmp(e,&owner,sizeof(owner));}
static int PlayerNormalHealthBorrowed(const void*p,size_t n){return 0;}
typedef struct {int stamp;} cod1PlayerLifetime_t;
static int G_Cod1PlayerLifetimeRead(const GscEntityRef*r,cod1PlayerLifetime_t*out){
 out->stamp=serial;return EntityValidate(NULL,r);
}
static int G_Cod1PlayerLifetimePrivate(const void*p,size_t n){return 0;}
static int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t*r){return r->stamp==serial;}
static void G_Cod1PlayerLifetimeActivity(gentity_t*e){assert(e==g_entities);updates++;}
static void EntityError(char*p,size_t n,const char*m){snprintf(p,n,"%s",m);}
static int campaign=1;
static int G_Cod1GscNativeCampaignActive(void){return campaign;}
#define COD1_GSC_TEST_WIP 1
#define CW_WeaponDef(w) ((w)==WP_MP40)
typedef struct {int wp;struct {int type;} descriptor;} Cod1LiveItem;
static struct {playerState_t predictedPlayerState;} cg;
static struct {int gametype,cod1MapEntities;} cgs;
static struct {int integer;} cg_predictItems,cg_autoactivate;
typedef struct {int visited;entityState_t currentState;} centity_t;
gitem_t bg_itemlist[3];
int bg_numItems=3;
typedef int cod1WeaponRegistrationReceipt_t;
typedef int cod1AmmoRegistryReceipt_t;
typedef struct {void *user;int (*current)(void*);} cod1ItemLifecycleServices_t;
static uint64_t cod1EntityEpoch=51;
static int LiveItemMap(void){return 1;}
static int CAR_Current(const void *p){return 1;}
static int LiveItemBodyWithCurrentRegistry(const GscEntityRef*e){return 1;}
static int painCount,painValue;
void G_AddEvent(gentity_t *e,int event,int param){
 assert(e==g_entities&&event==EV_PAIN);
 painCount++;painValue=param;
}
@GAME@
static int during_acquire(void*u){
 gclient_t *who=u;
 if(fault==1)who->ps.stats[STAT_COD1_MODE]|=COD1_BLOCK_AUTO_PICKUP;
 if(fault==2)who->ps.weapons[WP_MP40/32]&=~(1u<<(WP_MP40%32));
 if(fault==3)who->pers.autoActivate=PICKUP_ACTIVATE;
 if(fault==4)assert(!LiveItemCurrent(&cod1LiveItemGuard));
 return 1;
}
static void acquisition(void){
 gclient_t saved=client;
 for(fault=0;fault<=4;fault++){
  client=saved;
  client.ps.weapons[WP_MP40/32]|=1u<<(WP_MP40%32);
  client.pers.autoActivate=PICKUP_TOUCH;
  memset(&cod1LiveItemGuard,0,sizeof(cod1LiveItemGuard));
  cod1LiveItems.selected=1;cod1LiveItems.epoch=cod1EntityEpoch;
  cod1LiveItems.services.user=&client;
  cod1LiveItems.services.current=during_acquire;
  cod1LiveItemGuard.active=cod1LiveItemGuard.hasPlayer=cod1LiveItemGuard.automatic=1;
  cod1LiveItemGuard.epoch=cod1EntityEpoch;
  cod1LiveItemGuard.time=level.time;
  cod1LiveItemGuard.services=cod1LiveItems.services;
  cod1LiveItemGuard.clients=level.clients;
  cod1LiveItemGuard.maxclients=level.maxclients;
  cod1LiveItemGuard.player=owner;
  cod1LiveItemGuard.playerClient=&client;
  cod1LiveItemGuard.health=g_entities->health;
  cod1LiveItemGuard.playerHealth=client.ps.stats[STAT_HEALTH];
  cod1LiveItemGuard.autoActivate=PICKUP_TOUCH;
  cod1LiveItemGuard.row.descriptor.type=1;
  cod1LiveItemGuard.row.wp=WP_MP40;
  assert(LiveItemScope());
  assert(LiveItemCurrent(&cod1LiveItemGuard)==(fault==0));
 }
 client=saved;
 puts("PASS pending touch rechecks pickup permission, weapon, preference and reentry");
}
static void touch(int blocked){
 gentity_t item={0},who={0};
 gitem_t data={0};
 Cod1LiveItem row={0};
 gclient_t local=client;
 centity_t predicted={0};
 cgs.gametype=GT_SINGLE_PLAYER;cg_predictItems.integer=cg_autoactivate.integer=1;
 cg.predictedPlayerState=local.ps;
 bg_itemlist[1].giType=IT_HEALTH;bg_itemlist[2].giType=IT_WEAPON;
 cgs.cod1MapEntities=1;predicted.currentState.modelindex=1;
 CG_TouchItem(&predicted);
 assert(predicted.visited==!blocked);
 predicted.visited=0;predicted.currentState.modelindex=2;
 CG_TouchItem(&predicted);assert(!predicted.visited);
 cgs.cod1MapEntities=0;CG_TouchItem(&predicted);assert(predicted.visited==!blocked);
 cgs.cod1MapEntities=1;
 who.client=&local;item.item=&data;
 local.pers.autoActivate=PICKUP_TOUCH;
 data.giType=IT_HEALTH;row.descriptor.type=3;
 assert(G_ItemAutoTouchAllowed(&item,&who)==!blocked);
 assert(LiveItemAutoAllowed(&row,&local)==!blocked);
 data.giType=IT_WEAPON;row.descriptor.type=1;row.wp=data.giTag=WP_MP40;
 assert(!G_ItemAutoTouchAllowed(&item,&who)&&!LiveItemAutoAllowed(&row,&local));
 local.ps.weapons[WP_MP40/32]|=1u<<(WP_MP40%32);
 assert(G_ItemAutoTouchAllowed(&item,&who)==!blocked);
 assert(LiveItemAutoAllowed(&row,&local)==!blocked);
 campaign=0;
 assert(!G_ItemAutoTouchAllowed(&item,&who)&&!LiveItemAutoAllowed(&row,&local));
 campaign=1;
 local.pers.autoActivate=PICKUP_ACTIVATE;
 assert(!G_ItemAutoTouchAllowed(&item,&who)&&!LiveItemAutoAllowed(&row,&local));
 local.pers.autoActivate=PICKUP_FORCE;
 assert(G_ItemAutoTouchAllowed(&item,&who)&&!LiveItemAutoAllowed(&row,&local));
}
static int commands;
void trap_SendServerCommand(int slot,const char *command){
 static const char *expected[]={"reverb \"stoneroom\" 0.7 3","reverb \"Room\" 0.5 0",
   "reverb \"4\" 0.312346 0","reverb \"forest\" -2 -1.5"};
 assert(scenario==16&&commands<4&&slot==0&&!strcmp(command,expected[commands]));
 ++commands;
}
static int cert(uint64_t n){return n==51;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *e=owner;*f=1;return 1;
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){
 if(q->kind==GSC_PLAYER_SET_REVERB){
  if(scenario==24)level.time++;
  if(scenario==25)client.pers.connected=CON_DISCONNECTED;
  if(scenario==26)cod1EntityEpoch++;
  if(scenario==27){
   GscPlayerNativeRequest copy=*q;
   return PlayerReverbInvoke(&copy,r,err,n,f,c);
  }
  return PlayerReverbInvoke(q,r,err,n,f,c);
 }
 return PlayerControlInvoke(q,r,err,n,f,c);
}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int shell(void*u,uint64_t id,int now,const GscShellshockEvent*e,char*m,size_t n){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/leaving.gsc"))text="main(){e=getent(\"hero\",\"targetname\");e maps\\ride::seat();}";
 if(!strcmp(path,"maps/ride.gsc")){
  const char*cases[]={
   "seat(){self allowLeanLeft(0);self allowLeanRight(0);self setAutoPickup(0);wait 0.05;"
   "self setAutoPickup(-2,1);self allowLeanLeft(-1);wait 0.05;self allowLeanLeft(0);self allowLeanRight(1);wait 0.05;"
   "self setVelocity((6.5,-18,42.25),\"unused\");self allowLeanLeft(1,\"unused\");}",
   "seat(){self allowLeanLeft((0,0,0));}",
   "seat(){self allowLeanRight(\"bad\");}",
   "seat(){self setVelocity(0);}",
   "seat(){self setVelocity();}",
   "seat(){self allowLeanRight();}",
   "seat(){self allowLeanLeft(0);}",
   "seat(){self setVelocity((1,2,3));}",
   "seat(){self setAutoPickup((1,2,3));}",
   "seat(){self setAutoPickup();}",
   "seat(){self viewKick(127,(9,10,11));wait 0.05;self viewKick(11,(9,20,11));}",
   "seat(){self viewKick(-1,(9,10,11));}",
   "seat(){self viewKick(12,1);}",
   "seat(){self viewKick(12);}",
   "seat(){self viewKick(12,(1,1,1),2);}",
   "seat(){self viewKick(127,(9,10,11));}",
   "seat(){self setReverb(\"stoneroom\",0.7,3);wait 0.05;self SETREVERB(\"Room\");"
   "self setReverb(\"4\",0.3123457);self setReverb(\"forest\",-2,-1.5);}",
   "seat(){self setReverb();}",
   "seat(){self setReverb(\"room\",1,2,3);}",
   "seat(){self setReverb((0,0,0));}",
   "seat(){self setReverb(\"room\",\"wrong\");}",
   "seat(){self setReverb(\"room\",1,(1,1,1));}",
   "seat(){self setReverb(\"room;extra\");}",
   "seat(){self setReverb(\"room\");}"};
  if(scenario>=24)text=cases[23];
  else
  text=cases[scenario];
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void input(int flags,int blocked,int direction){
 pmove_t move={0};playerState_t ps=client.ps;
 move.cmd.wbuttons=flags|WBUTTON_COD1_STANCE;
 move.ps=&ps;
 ps.pm_type=PM_NOCLIP;
 ps.stats[STAT_COD1_EDGES]|=COD1_LEAN_ACTIVE;
 assert((ps.stats[STAT_COD1_MODE]&(COD1_BLOCK_LEAN_LEFT|COD1_BLOCK_LEAN_RIGHT))==blocked);
 pml.msec=35;
 PM_UpdateLean(&ps,&move.cmd,&move);
 assert(fabsf(ps.leanf-direction*0.1f)<0.00001f);
 ps.leanf=0;
 ps.pm_type=PM_NORMAL;ps.cod1LinkMode=C1LINK_BOUND;
 assert(BG_Cod1LinkLean(&move,C1LINK_BOUND,35,!(blocked&COD1_BLOCK_LEAN_LEFT),
         !(blocked&COD1_BLOCK_LEAN_RIGHT)));
 assert(fabsf(ps.leanf-direction*0.1f)<0.00001f);
 ps.leanf=0.25f;ps.pm_type=PM_NOCLIP;
 if(!direction){
  PM_UpdateLean(&ps,&move.cmd,&move);
  assert(fabsf(ps.leanf-0.125f)<0.00001f);
 }
}
static void directions(int blocked){
 for(int i=0;i<4;i++){
  int flags=(i&1?WBUTTON_LEANLEFT:0)|(i&2?WBUTTON_LEANRIGHT:0);
  int d=!!((i&2)&&!(blocked&COD1_BLOCK_LEAN_RIGHT))-!!((i&1)&&!(blocked&COD1_BLOCK_LEAN_LEFT));
  input(flags,blocked,d);
 }
}
static int unused(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static void trial(int stack,int bad){
 char error[512]={0};
 uint64_t id;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,unused,EntityValidate};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscSessionShellshockHost shellshock={NULL,shell};
 GscMapExecutionCertificate map={51,cert};
 GscSession*s;
 playerState_t before;
 int ok,initial=COD1_STANCE_PERMISSION_BIT(2)|9;
 commands=0;cod1EntityEpoch=51;updates=0;scenario=bad;controls.setorigin=unused;
 memset(&client,0,sizeof(client));client.pers.connected=CON_CONNECTED;
 level.clients=&client;level.maxclients=1;g_entities[0].client=&client;
 g_gametype.integer=GT_SINGLE_PLAYER;
 client.ps.stats[STAT_COD1_MODE]=initial;
 client.ps.stats[STAT_MAX_HEALTH]=client.pers.maxHealth=500;
 client.ps.stats[STAT_HEALTH]=g_entities->health=350;
 painCount=painValue=0;
 g_entities->pain_debounce_time=g_entities->flags=0;level.time=500;
 VectorSet(client.ps.velocity,1,2,3);
 VectorSet(client.ps.origin,9,10,11);
 VectorSet(client.ps.viewangles,15,30,45);
 before=client.ps;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,&shellshock,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 if(bad!=6)MUST(gsc_session_select_player_stance_permissions(s,error,sizeof(error)));
 if(bad!=7&&bad!=15&&bad!=23)MUST(gsc_session_select_map_player_methods(s,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/leaving.gsc",1,&id,error,sizeof(error));
 if(ok){
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,500,error,sizeof(error));
 }
 if(bad==16){
  MUST(ok&&commands==1&&!updates);
  level.time=550;
  MUST(gsc_session_advance(s,id,550,error,sizeof(error))&&commands==4&&!updates);
 }else if(bad==10){
  MUST(ok&&updates==1&&client.damage_blood==635);
  MUST(!client.damage_from[0]&&!client.damage_from[1]&&!client.damage_from[2]);
  MUST(!memcmp(&before,&client.ps,sizeof(before))&&g_entities->health==350);
  P_DamageFeedback(g_entities);
  MUST(client.ps.damageCount==127&&client.ps.damageEvent==1&&!client.damage_blood);
  MUST(client.ps.damagePitch==64&&client.ps.damageYaw==0&&client.ps.stats[STAT_COD1_SPREAD]==12700);
  MUST(painCount==1&&painValue==70&&g_entities->pain_debounce_time==1200);
  P_DamageFeedback(g_entities);
  MUST(client.ps.damageEvent==1&&painCount==1);
  client.damage_blood=9;
  level.time=550;
  MUST(gsc_session_advance(s,id,550,error,sizeof(error))&&updates==2);
  MUST(client.damage_blood==55&&client.damage_from[1]==-10);
  client.damage_blood+=15;
  P_DamageFeedback(g_entities);
  MUST(client.ps.damageCount==14&&client.ps.damageEvent==2&&painCount==1);
  MUST(client.ps.damagePitch==0&&client.ps.damageYaw==192&&client.ps.stats[STAT_COD1_SPREAD]==14100);
  level.time=1300;g_entities->flags=FL_GODMODE;
  client.damage_blood=700;client.damage_fromWorld=qtrue;
  P_DamageFeedback(g_entities);
  MUST(client.ps.damageEvent==3&&client.ps.damageCount==127&&painCount==1);
  MUST(client.ps.damagePitch==255&&client.ps.damageYaw==255&&!client.damage_fromWorld);
  MUST(client.ps.stats[STAT_COD1_SPREAD]==25500&&client.ps.aimSpreadScale==255);
  MUST(g_entities->health==350&&client.ps.stats[STAT_HEALTH]==350);
  MUST(!memcmp(client.ps.velocity,before.velocity,sizeof(before.velocity)));
  MUST(!memcmp(client.ps.viewangles,before.viewangles,sizeof(before.viewangles)));
 }else if(bad)MUST(!ok&&!updates&&error[0]&&!client.damage_blood);
 else{
  MUST(ok&&updates==3);touch(1);
  directions(COD1_BLOCK_LEAN_LEFT|COD1_BLOCK_LEAN_RIGHT);
  MUST(gsc_session_advance(s,id,550,error,sizeof(error))&&updates==5);touch(0);
  directions(COD1_BLOCK_LEAN_RIGHT);
  MUST(gsc_session_advance(s,id,600,error,sizeof(error))&&updates==7);
  directions(COD1_BLOCK_LEAN_LEFT);
  MUST(gsc_session_advance(s,id,650,error,sizeof(error))&&updates==9);
  directions(0);
  VectorSet(before.velocity,6.5f,-18,42.25f);
 }
 if(bad!=10)MUST(!memcmp(&before,&client.ps,sizeof(before)));
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
static int current(void*u){
 if(fault==1)serial++;
 if(fault==2)level.time++;
 if(fault==3)cod1PlayerNativeCancelled=1;
 if(fault==4)((GscPlayerNativeRequest*)u)->value++;
 if(fault==5)return -1;
 return 1;
}
static void refusals(void){
 GscPlayerNativeRequest request={0};
 GscPlayerNativeResult result={0},expected={0};
 char error[164];
 playerState_t before=client.ps;
 updates=0;expected.value=7;
 for(fault=1;fault<=10;fault++){
  memset(&request,0,sizeof(request));
  request.player=owner;request.kind=GSC_PLAYER_SET_VELOCITY;
  if(fault==6)request.velocity_bits[0]=0x7f800000u;
  if(fault==7)request.value=7;
  if(fault==8)request.player.generation++;
  if(fault==9){request.kind=GSC_PLAYER_ALLOW_LEAN_LEFT;request.velocity_bits[1]=1;}
  if(fault==10)request.weapon[1]=1;
  result=expected;
  assert(!PlayerControlInvoke(&request,&result,error,sizeof(error),current,&request));
  assert(!memcmp(&before,&client.ps,sizeof(before))&&!memcmp(&expected,&result,sizeof(result)));
  assert(!updates&&!cod1PlayerNativeBusy);
 }
}
int main(void){
 for(int mode=0;mode<2;mode++){
  for(int bad=0;bad<=27;bad++)trial(mode,bad);
  printf("PASS mode=%d linked setReverb, four commands and eleven refusals\n",mode);
  printf("PASS mode=%d seat to exit, 16 input pairs, touch and use, prediction, viewkick and end frame, 14 refusals\n",mode);
 }
 acquisition();refusals();
 puts("PASS 10 atomic player motion refusals");
 return 0;
}
"""


def source():
    game = ROOT / "src/game"
    host = CAMPAIGN / "src/game/gsc_host/g_cod1_player_natives.inc"
    motion = CAMPAIGN / "src/game/bg_pmove.c"
    link = game / "bg_cod1_link_move.h"
    inventory = game / "bg_cod1_inventory.h"
    items = CAMPAIGN / "src/game/gsc_host/g_cod1_item_lifecycle.inc"
    active = CAMPAIGN / "src/game/g_active.c"
    parts = [
        extract(host, "static int cod1PlayerNativeBusy", "static int PlayerNativeWeapon("),
        extract(host, "extern int GscMapPlayerSessionTake(", "typedef struct {int(*current)(void*);void*context;} PlayerEffectCall;"),
        routine(game / "q_math.c", "void vectoangles("),
        routine(game / "bg_cod1_combat.h", "static void CW_StoreSpread("),
        routine(active, "static void G_Cod1FeedbackAngles("),
        routine(active, "static void G_Cod1PlayerFeedback("),
        routine(active, "void P_DamageFeedback("),
        extract(inventory, "#define COD1_BLOCK_AUTO_PICKUP", "/* Stable inventory"),
        routine(game / "q_shared.c", "qboolean COM_BitCheck("),
        routine(CAMPAIGN / "src/game/g_items.c", "qboolean G_ItemAutoTouchAllowed("),
        extract(items, "static struct {\n    uint64_t epoch,serial;", "} cod1LiveItemGuard;") + "} cod1LiveItemGuard;\n",
        routine(items, "static int LiveItemAutoAllowed("),
        routine(items, "static int LiveItemScope("),
        routine(items, "static int LiveItemCurrent("),
        extract(ROOT / "src/cgame/cg_predict.c", "static void CG_TouchItem(", "if ( !BG_PlayerTouchesItem(") +
        "cent->visited++;\n}\n",
        (game / "gsc_host/g_cod1_player_stance_permissions.inc").read_text(encoding="utf-8"),
        extract(motion, "void PM_UpdateLean(", "\tif ( ps->aiChar )") + "\n}\n",
        extract(link, "enum { C1LINK_FREE", "/* Player prone"),
        extract(link, "#define COD1_PLAYER_MASK", "static int BG_Cod1HullMask("),
        routine(link, "static int BG_Cod1LinkBound("),
        routine(link, "static int BG_Cod1LinkLean("),
    ]
    assert "after.stats[STAT_COD1_MODE]&=(COD1_MOTION_PERMISSION_MASK|COD1_BLOCK_AUTO_PICKUP|COD1_VEHICLE_WEAPON|COD1_TURRET_WEAPON);" in host.read_text(encoding="utf-8")
    return CHECK.replace("@GAME@", "\n".join(parts))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "motion.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "motion.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "motion.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

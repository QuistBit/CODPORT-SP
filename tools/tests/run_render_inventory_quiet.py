"""MSVC x86 event round trip from GAME Touch_Item through CGAME weapon selection."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start)+2]


def main(args, override=None, directory=None):
    base = ROOT / "tools/source-revisions/campaign/src"
    def source(name):
        return override[name] if override and name in override else (base / name).read_text("utf-8")
    ev = source("cgame/cg_event.c")
    bg = source("game/bg_misc.c")
    pu = source("game/bg_public.h")
    item = source("game/g_items.c")
    gu = source("game/g_utils.c")
    msg = source("qcommon/msg.c")
    for record in ("NETF","PSF"):
        for member in ("events","eventParms"):
            for index in range(4):
                pattern = rf"\b{record}\(\s*{member}\[{index}\]\s*\),\s*8\s*\}}"
                assert re.search(pattern,msg), (record,member,index)
    start = pu.index("EV_NONE,",pu.index("#define EV_EVENT_BIT1"))
    event_ids = re.sub(r"//.*","",pu[start:pu.index("} entity_event_t;",start)])
    event_ids = re.sub(r"/\*.*?\*/","",event_ids,flags=re.S)
    values = re.findall(r"\bEV_\w+\b",event_ids)
    debug = bg.index("char *eventnames[]")
    touch = item.index("void Touch_Item( gentity_t *ent, gentity_t *other, trace_t *trace ) {")
    case = ev.index("case EV_COD1_WEAPON_AMMO_PICKUP:")
    cases = ev[case:ev.index("case EV_GLOBAL_ITEM_PICKUP:",case)]
    data = "\n".join([
        bg[debug:bg.index("};",debug)+2],
        function(bg,"void BG_AddPredictableEventToPlayerstate("),
        function(gu,"void G_AddPredictableEvent("),
        function(gu,"void G_AddEvent("),
        item[touch:item.index("// powerup pickups are global broadcasts",touch)]+"}",
        function(ev,"static void CG_ItemPickup("),
    ])
    names = "\n".join(f'CHECK_NAME({name});' for name in values)
    with tempfile.TemporaryDirectory(prefix="teamhud_quiet_",dir=directory) as tmp:
        work = stage(Path(tmp))
        (work / "cg_local.h").write_text(source("cgame/cg_local.h"),encoding="utf-8")
        (work / "../game/bg_public.h").write_text(pu,encoding="utf-8")
        test = (PROBE.replace("/*definitions*/",data).replace("/*cases*/",cases)
                     .replace("/*names*/",names))
        (work / "test.c").write_text(test,encoding="utf-8")
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
               "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer"]
        cmd += ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(cmd + ["test.c","../game/q_math.c","../game/q_shared.c",
                              "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        subprocess.run([work / "test.exe"],cwd=work,check=True)


PROBE = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include <stdio.h>
cg_t cg;
cgs_t cgs;
vmCvar_t cg_autoswitch,g_gametype;
gitem_t bg_itemlist[215];
int bg_numItems=215;
void QDECL CG_Printf(const char*msg,...){abort();}
static snapshot_t snap;
/* No Actor Benchmark capture is active in this inventory test. */
int cg_actorDropTrace;
weapon_t BG_PlayerAmmoIndex(const playerState_t *ps,weapon_t w){abort();}
weapon_t BG_FindClipForWeapon(weapon_t w){abort();}
static int sounds,ammoSounds,failures,names,wrongSelections,accepted=1;
static struct {int time;} level;
typedef struct {playerState_t ps;struct {int predictItemPickup;} pers;} testClient_t;
typedef struct {
    entityState_t s;
    testClient_t *client;
    struct {int eventTime;} r;
    int eventTime,active,health,key,noise_index;
    gitem_t *item;
} gentity_t;
static testClient_t client;
static gentity_t actor,pickup;
void QDECL Com_Error(int n,const char *msg,...){abort();}
void QDECL Com_Printf(const char *msg,...){abort();}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){abort();}
sfxHandle_t trap_S_RegisterSound(const char *sample){abort();return 0;}
int CG_Cod1AliasPickupItem(int index){return 1;}
void CG_Cod1PlayWeaponAmmoPickup(int index,int entity){ammoSounds++;}
void CG_PlayItemPickup(int index,int entity){sounds++;}
int CG_WeaponIndex(int n,int *bank,int *cycle){abort();return 0;}
#define G_Cod1MapEntities() (cgs.cod1MapEntities)
#define G_Printf(...) abort()
#define G_LogPrintf(...) ((void)0)
#define trap_SendServerCommand(...) abort()
#define Pickup_Ammo(a,b) 0
#define Pickup_Armor(a,b) 0
#define Pickup_Health(a,b) 0
#define Pickup_Powerup(a,b) 0
#define Pickup_Team(a,b) 0
#define Pickup_Holdable(a,b) 0
#define Pickup_Key(a,b) 0
#define Pickup_Treasure(a,b) 0
#define Pickup_Clipboard(a,b) 0
qboolean BG_CanItemBeGrabbed(const entityState_t *item,const playerState_t *ps){return qtrue;}
static int Pickup_Weapon(gentity_t *item,gentity_t *receiver){
    if(accepted)COM_BitSet(receiver->client->ps.weapons,item->item->giTag);
    return accepted;
}
/*definitions*/
#define DEBUGNAME(x) ((void)0)
static void dispatch(int event, int index) {
    entityState_t state={0},*es=&state;
    es->eventParm=index;
    es->number=snap.ps.clientNum;
    switch(event){
    /*cases*/
    default:abort();
    }
}
#define REQUIRE(x) do{if(!(x)){failures++;printf("failed line %d\n",__LINE__);}}while(0)
#define CHECK_NAME(x) do{if((int)(x)>=sizeof(eventnames)/sizeof(eventnames[0])||strcmp(eventnames[x],#x))names++;}while(0)
int main(void){
    int i,wp,noise,owned,predict,rotation,cases=0;
    int tags[]={WP_BAR,WP_STEN_ENGINEER,WP_GRENADE_PINEAPPLE};
    char *roots[]={"bar","sten_engineer","fraggrenade"};
    char *def="WEAPONFILE\\displayName\\TEST";
    /*names*/
    REQUIRE(EV_ITEM_PICKUP==30 && EV_ITEM_PICKUP_QUIET==31);
    REQUIRE(EV_COD1_WEAPON_AMMO_PICKUP==150 && EV_COD1_STANCE_PRONE==158);
    REQUIRE(EV_MAX_EVENTS<=EV_EVENT_BIT1 && ET_EVENTS+EV_MAX_EVENTS<=256);
    REQUIRE(sizeof(eventnames)/sizeof(eventnames[0])==EV_MAX_EVENTS+1);
    cg.snap=&snap;cg_autoswitch.integer=1;cg.time=300;level.time=300;
    cgs.gametype=g_gametype.integer=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qtrue;
    actor.client=&client;actor.health=100;
    for(i=0;i<3;i++){
        if(CW_Parse(&cwDefs[cwCount],roots[i],def,(int)strlen(def))<0)abort();
        cwCount++;
    }
    for(wp=0;wp<3;wp++)for(owned=0;owned<2;owned++)for(noise=0;noise<2;noise++)
    for(predict=0;predict<2;predict++)for(rotation=0;rotation<MAX_EVENTS;rotation++){
        int n=212+wp,first=252+rotation,last=(first+noise)&(MAX_EVENTS-1),id,param;
        playerState_t *ps=&client.ps;
        memset(&client,0,sizeof(client));client.pers.predictItemPickup=predict;
        pickup.s.modelindex=n;pickup.active=1;pickup.noise_index=noise?207:0;
        pickup.item=&bg_itemlist[n];pickup.item->giType=IT_WEAPON;pickup.item->giTag=tags[wp];
        ps->eventSequence=first;
        if(owned)COM_BitSet(ps->weapons,tags[wp]);
        Touch_Item(&pickup,&actor,NULL);
        REQUIRE(ps->eventSequence==first+1+noise);
        if(noise){
            REQUIRE(ps->events[rotation]==EV_GENERAL_SOUND);
            REQUIRE(ps->eventParms[rotation]==207);
        }
        id=(unsigned char)ps->events[last];param=(unsigned char)ps->eventParms[last];
        REQUIRE(param==n && id==ps->events[last]);
        snap.ps=*ps;cg.weaponSelect=WP_LUGER;cg.weaponSelectTime=7;
        sounds=0;ammoSounds=0;
        dispatch(id,param);
        REQUIRE(cg.itemPickup==n && cg.itemPickupTime==cg.time);
        REQUIRE(sounds==(!owned&&!noise) && ammoSounds==(owned&&!noise));
        if(cg.weaponSelect!=(owned?WP_LUGER:tags[wp]) ||
           cg.weaponSelectTime!=(owned?7:cg.time) || cg.cod1WeaponAmmoPickup!=owned)wrongSelections++;
        cases++;
    }
    accepted=0;pickup.active=1;client.ps.eventSequence=0;
    Touch_Item(&pickup,&actor,NULL);
    REQUIRE(!client.ps.eventSequence);
    printf("cases=%d max=%d ET_EVENTS=%d names mismatched=%d wrong selections=%d other failures=%d\n",
           cases,EV_MAX_EVENTS,ET_EVENTS,names,wrongSelections,failures);
    return wrongSelections || failures || names;
}
'''


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    main(parser.parse_args())

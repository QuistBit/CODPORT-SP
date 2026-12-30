"""MSVC x86 check of the local weapon vs. ammunition event and its HUD fallback."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start)+2]


def main(args, override=None, directory=None):
    base = ROOT / "tools/source-revisions/campaign/src/cgame"
    def source(name):
        return override[name] if override and name in override else (base / name).read_text("utf-8")
    ev = source("cg_event.c")
    ui = source("cg_cod1_prompts.h")
    wp = source("cg_weapons.c")
    hud = (ROOT / "src/cgame/cg_cod1_hud.h").read_text("utf-8")
    bank = wp.index("static int maxWeapBanks")
    bank_end = wp.index("};",wp.index("int weapBanksMultiPlayer[",bank))+2
    case = ev.index("case EV_COD1_WEAPON_AMMO_PICKUP:")
    cases = ev[case:ev.index("case EV_VENOM:",case)]
    data = "\n".join([
        function(source("cg_main.c"),"static void CG_LoadTranslateStrings("),
        wp[bank:bank_end], function(wp,"int CG_WeaponIndex( int weapnum, int *bank, int *cycle ) {"),
        function(ev,"static void CG_ItemPickup("),
        ui[ui.index("#define COD1_PROMPT_STATUS_X"):ui.index("/* Font glyphs")],
        function(hud,"static const char *CodHud_WeaponPart("),
        function(ui,"static float CG_Cod1PromptFade("),
        function(ui,"static const char *CG_Cod1PromptItemName("),
        function(ui,"static const char *CG_Cod1PromptWeaponName("),
        function(ui,"static const char *CG_Cod1NormalNoticeLocalize("),
        function(ui,"static void CG_Cod1DrawPickupNotice("),
    ])
    with tempfile.TemporaryDirectory(prefix="teamhud_pickup_",dir=directory) as tmp:
        work = stage(Path(tmp))
        (work / "cg_local.h").write_text(source("cg_local.h"),encoding="utf-8")
        test = PROBE.replace("/*definitions*/",data).replace("/*cases*/",cases)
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
vmCvar_t cg_gameType,cg_autoswitch;
gitem_t bg_itemlist[8];
int bg_numItems=8;
static int sounds,ammoSounds,failures,translate,wrongSwitch,wrongText;
static snapshot_t snap;
static char drawn[4096];
static int pickupTables,translationTables,longName;
static void CG_LoadPickupNames(void){pickupTables++;}
static void CG_LoadTranslationStrings(void){translationTables++;}
void QDECL Com_Error(int n,const char *msg,...){abort();}
void QDECL Com_Printf(const char *msg,...){abort();}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){abort();}
sfxHandle_t trap_S_RegisterSound(const char *sample){abort();return 0;}
int CG_Cod1AliasPickupItem(int index){return 1;}
void CG_Cod1PlayWeaponAmmoPickup(int index,int entity){ammoSounds++;}
void CG_PlayItemPickup(int index,int entity){sounds++;}
const char *CG_Cod1LocaleLookup(const char *key){
    if(!strcmp(key,"TEST_BAR"))return "Native rifle";
    if(!strcmp(key,"TEST_FRAG"))return "Native grenade";
    if(!strcmp(key,"TEST_ENGINEER"))return longName?
        "A localized name with well over thirty-two characters": "Native engineer";
    if(translate && !strcmp(key,"GAME_PICKUP_AMMO"))return "Reserve: %s %%";
    if(translate && !strcmp(key,"GAME_PICKUP_CLIPONLY_AMMO"))return "Clip: %s";
    return NULL;
}
const char *CG_translateString(const char *key){return key;}
const char *CG_Cod1MessageLocalize(const char *text){return text;}
static void CG_Cod1PromptText(float x,float y,const char *text,float scale,float alpha,const float *rgb){
    Q_strncpyz(drawn,text,sizeof(drawn));
}
/*definitions*/
#define DEBUGNAME(x) ((void)0)
static void dispatch(int event, int index, int client) {
    entityState_t state={0},*es=&state;
    es->eventParm=index;
    es->number=client;
    switch(event){
    /*cases*/
    default:abort();
    }
}
static void item(int index,int type,int tag,char *name){
    bg_itemlist[index].giType=type;bg_itemlist[index].giTag=tag;
    bg_itemlist[index].pickup_name=name;
}
static void load(const char *key,const char *data){
    if(CW_Parse(&cwDefs[cwCount],key,data,(int)strlen(data))<0)abort();
    cwCount++;
}
static void text(const char *expected){
    drawn[0]=0;CG_Cod1DrawPickupNotice();
    if(strcmp(drawn,expected)){
        if(wrongText<3)printf("got [%s], expected [%s]\n",drawn,expected);
        wrongText++;
    }
}
#define REQUIRE(x) do { if(!(x)) { failures++;printf("failed line %d\n",__LINE__); } } while(0)
int main(void){
    int i,mode,start,calls=0;
    int tags[]={WP_BAR,WP_GRENADE_PINEAPPLE,WP_STEN_ENGINEER};
    const char *names[]={"Reserve: Native rifle %","Clip: Native grenade","Reserve: Native engineer %"};
    cg.snap=&snap;snap.ps.clientNum=1;cg.time=100;
    cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qtrue;
    load("bar","WEAPONFILE\\displayName\\TEST_BAR\\clipOnly\\0");
    load("fraggrenade","WEAPONFILE\\displayName\\TEST_FRAG\\clipOnly\\1");
    load("sten_engineer","WEAPONFILE\\displayName\\TEST_ENGINEER\\clipOnly\\0");
    for(i=0;i<3;i++){item(i+1,IT_WEAPON,tags[i],"Donor");COM_BitSet(snap.ps.weapons,tags[i]);}
    item(4,IT_HEALTH,0,"Kit");item(5,IT_AMMO,WP_BAR,"Box");
    item(6,IT_WEAPON,WP_MAUSER,"Legacy");item(7,IT_HOLDABLE,1,"Tool");
    strcpy(cgs.itemPrintNames[1],"From legacy table");
    strcpy(cgs.itemPrintNames[6],"Stale label");
    CG_LoadTranslateStrings();
    REQUIRE(!pickupTables && !translationTables);
    REQUIRE(!strcmp(cgs.itemPrintNames[1],"Native rifle"));
    REQUIRE(!strcmp(cgs.itemPrintNames[2],"Native grenade"));
    REQUIRE(!strcmp(cgs.itemPrintNames[3],"Native engineer"));
    REQUIRE(!cgs.itemPrintNames[6][0]);
    longName=1;
    CG_LoadTranslateStrings();
    REQUIRE(strlen(cgs.itemPrintNames[3])==sizeof(cgs.itemPrintNames[3])-1);
    REQUIRE(!cgs.itemPrintNames[4][0]);
    longName=0;
    cgs.gametype=GT_TEAM;
    CG_LoadTranslateStrings();
    cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qfalse;
    CG_LoadTranslateStrings();
    REQUIRE(pickupTables==2 && translationTables==2);
    cgs.cod1MapEntities=qtrue;
    CG_LoadTranslateStrings();
    translate=1;
    for(i=0;i<3;i++)for(mode=0;mode<=5;mode++)for(start=0;start<2;start++){
        int previous=start?WP_LUGER:WP_NONE;
        cg.weaponSelect=previous;cg.weaponSelectTime=7;cg_autoswitch.integer=mode;
        cg.time+=10;dispatch(EV_COD1_WEAPON_AMMO_PICKUP,i+1,1);calls++;
        if(cg.weaponSelect!=previous || cg.weaponSelectTime!=7)wrongSwitch++;
        REQUIRE(cg.itemPickup==i+1 && cg.itemPickupTime==cg.time && cg.itemPickupBlendTime==cg.time);
        REQUIRE(ammoSounds==calls && !sounds);
        text(names[i]);
    }
    translate=0;
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,1,1);text("Picked up ammo for the Native rifle");
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,2,1);text("Picked up Native grenade ammo");
    /* A normal pickup still switches and must clear any preceding ammo-only notice. */
    cg.weaponSelect=WP_LUGER;cg_autoswitch.integer=1;
    dispatch(EV_ITEM_PICKUP,1,1);text("Picked up: Native rifle");
    REQUIRE(cg.weaponSelect==WP_BAR && cg.weaponSelectTime==cg.time && sounds==1);
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,3,2);text("Picked up: Native rifle");
    REQUIRE(cg.itemPickup==1 && ammoSounds==calls+3);
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,0,1);
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,bg_numItems,1);
    REQUIRE(cg.itemPickup==1 && ammoSounds==calls+3);
    dispatch(EV_ITEM_PICKUP_QUIET,6,1);text("Picked up: Legacy");
    REQUIRE(cg.weaponSelect==WP_MAUSER && sounds==1);
    dispatch(EV_ITEM_PICKUP,7,1);REQUIRE(cg.holdableSelect==1);
    dispatch(EV_ITEM_PICKUP,4,1);text("Health: Kit");
    dispatch(EV_GLOBAL_ITEM_PICKUP,5,1);text("Ammunition: Box");
    dispatch(EV_COD1_WEAPON_AMMO_PICKUP,1,1);
    strcpy(cg.cod1GameMessage,"Authoritative");cg.cod1GameMessageTime=cg.time;
    text("Authoritative");cg.time+=COD1_PROMPT_PICKUP_MSEC;text("");
    printf("cases=%d wrong switches=%d wrong notices=%d other failures=%d\n",
           calls,wrongSwitch,wrongText,failures);
    return wrongSwitch || wrongText || failures;
}
'''


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    main(parser.parse_args())

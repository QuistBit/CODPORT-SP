"""MSVC x86 CoD pickup, snapshot selection and slot replacement regression.

Pass --main or --manifest to test the installed SP WeaponDefs in memory.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage
from run_render_inventory_quiet import function


def definitions(args):
    data = {}
    if args.main or args.manifest:
        for path in archive_paths(args):
            with zipfile.ZipFile(path) as archive:
                for info in archive.infolist():
                    key = info.filename.lower().replace("\\","/")
                    if key.startswith("weapons/sp/") and not info.is_dir():
                        if not 0 < info.file_size < 16384:
                            raise ValueError(key)
                        raw = archive.read(info)
                        if b"\\gunModel\\" in raw and b"\\handModel\\" in raw:
                            data[key[11:]] = raw
        if len(data) < 33:
            raise ValueError("Missing SP inventory definitions")
    else:
        for key in ("bar","m1carbine","springfield","sten_engineer","kar98k_pavlovsniper",
                    "m1carbine_medic","30cal","thompson"):
            data[key] = br"WEAPONFILE\weaponSlot\primary\startAmmo\15"
        data["luger"] = br"WEAPONFILE\weaponSlot\pistol\startAmmo\8"
        data["fraggrenade"] = br"WEAPONFILE\weaponSlot\grenade\slotStackable\1\clipOnly\1\startAmmo\1"

    def pack(b):
        return len(b).to_bytes(4,"little") + b
    return len(data).to_bytes(4,"little") + b"".join(
        pack(n.encode()) + pack(v) for n,v in sorted(data.items()))


def sources(override):
    def read(name):
        p = ROOT/"tools/source-revisions/campaign/src"/name
        if not p.is_file():
            p = ROOT/"src"/name
        return p.read_text(encoding="utf-8")
    ev = override or read("cgame/cg_event.c")
    gu = read("game/g_utils.c")
    bg = read("game/bg_misc.c")
    item = read("game/g_items.c")
    wp = read("cgame/cg_weapons.c")
    state = read("cgame/cg_playerstate.c")
    predict = read("cgame/cg_predict.c")
    start = item.index("void Touch_Item( gentity_t *ent, gentity_t *other, trace_t *trace ) {")
    bank = wp.index("static int maxWeapBanks")
    end = wp.index("};",wp.index("int weapBanksMultiPlayer[",bank))+2
    case = ev.index("case EV_COD1_WEAPON_AMMO_PICKUP:")
    transition = state.index("    if(!ps->aiChar && !(ps->pm_flags&PMF_FOLLOW)")
    until = state.index("CG_CheckPlayerstateEvents( ps, ops );",transition)
    copy = predict.index("predictionFrame = cg.nextSnap && !cg.nextFrameTeleport && !cg.thisFrameTeleport",
                         predict.index("void CG_PredictPlayerState( void ) {"))
    data = "\n".join((
        function(bg,"void BG_AddPredictableEventToPlayerstate("),
        function(gu,"void G_AddPredictableEvent("),
        function(gu,"void G_AddEvent("),
        function(item,"static int G_Cod1PickupWeapon("),
        "#define Pickup_Weapon G_Cod1PickupWeapon",
        item[start:item.index("// powerup pickups are global broadcasts",start)]+"}",
        wp[bank:end], "#define CG_WeaponIndex bankIndex",
        function(wp,"int CG_WeaponIndex( int weapnum, int *bank, int *cycle ) {"),
        "#undef CG_WeaponIndex",
        "int CG_WeaponIndex(int w,int *b,int *c){bankCalls++;return bankIndex(w,b,c);}",
        function(wp,"void CG_FinishWeaponChange( int lastweap, int newweap ) {"),
        function(ev,"static void CG_ItemPickup("),
        "void CG_EntityEvent(centity_t *cent,vec3_t pos){",
        "entityState_t *es=&cent->currentState; int event=es->event;",
        "switch(event){case EV_GENERAL_SOUND: break;",
        ev[case:ev.index("case EV_GLOBAL_ITEM_PICKUP:",case)],
        "default:abort();}}",
        function(state,"void CG_CheckPlayerstateEvents( playerState_t *ps, playerState_t *ops ) {"),
        "static void transition(playerState_t *ps,playerState_t *ops){int respawned=0;",
        state[transition:until], "CG_CheckPlayerstateEvents( ps, ops );}",
        "static void predict(void){snapshot_t *predictionFrame;",
        predict[copy:predict.index("#ifdef CG_COD1_LINK_PREDICTION",copy)], "}",
    ))
    return TEST.replace("/*definitions*/",data)


def main(args, override=None, directory=None):
    data = definitions(args)
    with tempfile.TemporaryDirectory(prefix="teamhud_selection_",dir=directory) as tmp:
        work = stage(Path(tmp))
        (work/"test.c").write_text(sources(override),encoding="utf-8")
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
               "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer"]
        cmd += ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(cmd + ["test.c","../game/q_math.c","../game/q_shared.c",
                              "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        subprocess.run([work/"test.exe"],cwd=work,input=data,check=True)


TEST = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#define CHECK(x) do {if(!(x)){printf("failed line %d: %s\n",__LINE__,#x);exit(2);}}while(0)
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
vmCvar_t cg_gameType,cg_autoswitch,g_gametype,g_weaponTeamRespawn,g_weaponRespawn;
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems=MAX_ITEMS;
void QDECL CG_Printf(const char*msg,...){abort();}
static snapshot_t snap,next;
/* No Actor Benchmark capture is active in this inventory test. */
int cg_actorDropTrace;
static int sounds,ammoSounds,bankCalls,changes,drops;
static int cases,wrong2,wrong4,bankOnNew,roots,swaps;
static struct {int time;} level;
typedef struct {playerState_t ps;struct {int predictItemPickup,autoActivate;} pers;} testClient_t;
typedef struct {
    entityState_t s;
    testClient_t *client;
    struct {int eventTime;} r;
    int eventTime,active,health,key,noise_index,count,spawnflags;
    int cod1DroppedAmmo,cod1DropOwner,cod1DropOwnerUntil,cod1DropClip,cod1DropReserve;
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
void CG_Cod1BrassEvent(centity_t *cent,int event,int sequence){}
void CG_Cod1BrassCorrectionEvent(centity_t *c,int old,int event,int seq){abort();}
#define CG_PlaySwitchSound(a,b) changes++
#define CG_SetSniperZoom(a,b) ((void)0)
#define CG_CheckAmmo() ((void)0)
#define CG_Cod1HudModeChanged(a,b,c) abort()
#define DEBUGNAME(x) ((void)0)
#define G_Printf(...) abort()
#define G_LogPrintf(...) ((void)0)
#define trap_SendServerCommand(...) abort()
#define PICKUP_FORCE 2
#define G_Cod1MapEntities() 1
#define RESPAWN_SP -1
#define Pickup_Ammo(a,b) 0
#define Pickup_Armor(a,b) 0
#define Pickup_Health(a,b) 0
#define Pickup_Powerup(a,b) 0
#define Pickup_Team(a,b) 0
#define Pickup_Holdable(a,b) 0
#define Pickup_Key(a,b) 0
#define Pickup_Treasure(a,b) 0
#define Pickup_Clipboard(a,b) 0
/* Collision, ammo arithmetic and floor placement are separate tests. */
qboolean BG_CanItemBeGrabbed(const entityState_t *item,const playerState_t *ps){return qtrue;}
weapon_t BG_PlayerAmmoIndex(const playerState_t *ps,weapon_t w){return w;}
weapon_t BG_FindClipForWeapon(weapon_t w){return w;}
static void G_AddPickupAmmo(gentity_t *p,int w,int amount,int fill){}
static int G_Cod1DropInventoryWeapon(gentity_t *other,gentity_t *item,int old){
    playerState_t *ps=&other->client->ps;
    int slot=CW_OccupiedSlot(ps,old);
    CHECK(slot>0);ps->cod1Slots[slot]=0;COM_BitClear(ps->weapons,old);drops++;
    return 1;
}
/*definitions*/

static int word(void){
    int n;CHECK(fread(&n,4,1,stdin)==1 && n>0);return n;
}
static void load(void){
    int i,n,c;char name[64];
    _setmode(_fileno(stdin),_O_BINARY);
    c=word();CHECK(c<=CW_MAX_DEFS);
    for(i=0;i<c;i++){
        n=word();CHECK(n<64 && fread(name,1,n,stdin)==n);name[n]=0;
        n=word();CHECK(n<CW_TEXT_SIZE && fread(cwInput,1,n,stdin)==n);
        CHECK(CW_Parse(&cwDefs[i],name,cwInput,n)>0);
        cwFamilyRoot[i]=i;cwCount++;
    }
    cg.snap=&snap;cg.time=300;level.time=300;
    cgs.gametype=cg_gameType.integer=g_gametype.integer=GT_SINGLE_PLAYER;
    cgs.cod1MapEntities=qtrue;actor.client=&client;actor.health=100;
}
/* 0: pickup is in nextSnap, 1: the same pickup already in snap,
 * 2: snapshot transition without prediction, previous local prediction. */
static void pickupFrame(int w,int owned,int noise,int predictable,int phase,int mode,int replace,int lost){
    playerState_t before,*ps=&client.ps;
    int prev=w==WP_BAR?WP_M1CARBINE:WP_BAR,n=w+100,change;
    memset(&client,0,sizeof(client));
    ps->stats[STAT_HEALTH]=100;ps->weapon=prev;ps->eventSequence=255;
    COM_BitSet(ps->weapons,prev);
    ps->cod1Slots[CW_SLOT_PRIMARY]=prev;
    if(owned)COM_BitSet(ps->weapons,w);
    if(replace){
        COM_BitSet(ps->weapons,WP_M1CARBINE);
        ps->cod1Slots[CW_SLOT_PRIMARYB]=WP_M1CARBINE;
        client.pers.autoActivate=PICKUP_FORCE;
    }
    CW_SyncSlots(ps);before=*ps;
    client.pers.predictItemPickup=predictable;
    pickup.item=&bg_itemlist[n];pickup.item->giType=IT_WEAPON;pickup.item->giTag=w;
    pickup.s.modelindex=n;pickup.active=1;pickup.noise_index=noise?207:0;
    sounds=ammoSounds=changes=drops=bankCalls=0;
    Touch_Item(&pickup,&actor,NULL);
    CHECK(COM_BitCheck(ps->weapons,w) && CW_OccupiedSlot(ps,w));
    CHECK(ps->eventSequence==before.eventSequence+1+noise);
    CHECK(drops==replace && ps->weapon==(replace?WP_NONE:prev));
    if(lost){ps->eventSequence=before.eventSequence;memset(ps->events,0,sizeof(ps->events));}
    snap.ps=phase?*ps:before;next.ps=*ps;cg.nextSnap=phase?NULL:&next;
    cg.weaponSelect=prev;cg.weaponSelectTime=7;cg_autoswitch.integer=mode;
    cg.itemPickup=0;cg.cod1WeaponAmmoPickup=0;
    if(phase==2){
        cg.predictedPlayerState=before;
        transition(&snap.ps,&before);
    }else{
        predict();
        CHECK(!memcmp(&cg.predictedPlayerState,ps,sizeof(*ps)));
        transition(&cg.predictedPlayerState,&before);
    }
    CHECK(changes==replace && sounds==(!noise&&!owned&&!lost) && ammoSounds==(!noise&&owned&&!lost));
    CHECK(cg.itemPickup==(lost?0:n) && cg.cod1WeaponAmmoPickup==(owned&&!lost));
    /* An explicit replacement repairs the slot even when no event arrives.
     * For the four tested modes every fresh acquisition except Off selects. */
    change=replace || (!owned && mode!=0);
    if(cg.weaponSelect!=(change?w:prev) || cg.weaponSelectTime!=(change?cg.time:7)){
        CHECK(!owned && !replace && phase && (mode==2 || mode==4));
        if(mode==2)wrong2++;else wrong4++;
    }
    if(!replace && !owned)bankOnNew+=bankCalls;
    if(replace)swaps++;
    cases++;
}
static void controls(void){
    int n=100+WP_SPRINGFIELD,legacy=100+WP_MAUSER;
    memset(&snap.ps,0,sizeof(snap.ps));cg.snap=&snap;cg.nextSnap=NULL;
    memset(&cg.predictedPlayerState,0,sizeof(cg.predictedPlayerState));
    cg.weaponSelect=WP_BAR;cg_autoswitch.integer=2;
    COM_BitSet(snap.ps.weapons,WP_SPRINGFIELD);
    cgs.cod1MapEntities=qfalse;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    cgs.cod1MapEntities=qtrue;cgs.gametype=GT_TEAM;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    cgs.gametype=GT_SINGLE_PLAYER;
    CHECK(!CW_WeaponDef(WP_MAUSER));
    bg_itemlist[legacy].giType=IT_WEAPON;bg_itemlist[legacy].giTag=WP_MAUSER;
    COM_BitSet(snap.ps.weapons,WP_MAUSER);
    CG_ItemPickup(legacy,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    snap.ps.aiChar=1;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    snap.ps.aiChar=0;cg.predictedPlayerState.weaponstate=WEAPON_RELOADING;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    cg.predictedPlayerState.weaponstate=WEAPON_READY;snap.ps.eFlags=EF_MELEE_ACTIVE;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    snap.ps.eFlags=0;cg_autoswitch.integer=5;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_BAR);
    cg_autoswitch.integer=3;
    CG_ItemPickup(n,EV_ITEM_PICKUP);CHECK(cg.weaponSelect==WP_SPRINGFIELD);
}
int main(void){
    const int modes[]={0,1,2,4};
    int w,a,b,c,p,m;
    load();
    for(w=1;w<WP_NUM_WEAPONS;w++)if(CW_WeaponDef(w)){
        roots++;
        for(a=0;a<2;a++)for(b=0;b<2;b++)for(c=0;c<2;c++)for(p=0;p<3;p++)for(m=0;m<4;m++)
            pickupFrame(w,a,b,c,p,modes[m],0,0);
    }
    CHECK(roots>=(cwCount>=33?28:10));
    for(b=0;b<2;b++)for(c=0;c<2;c++)for(p=0;p<3;p++)for(a=0;a<2;a++)
        pickupFrame(WP_SPRINGFIELD,0,b,c,p,0,1,a);
    controls();
    printf("cases=%d roots=%d replacements=%d wrong mode2=%d mode4=%d bank lookups on new=%d\n",
           cases,roots,swaps,wrong2,wrong4,bankOnNew);
    CHECK(!wrong2 && !wrong4 && !bankOnNew);
    return 0;
}
'''


def options():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group()
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    p.add_argument("--asan",action="store_true")
    return p.parse_args()


if __name__=="__main__":
    main(options())

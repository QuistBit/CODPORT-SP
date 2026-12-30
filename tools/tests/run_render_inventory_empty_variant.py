"""Exercise native empty-weapon events and selection when an SP weapon has no RTCW bank.

An x86 MSVC developer shell is required. --main or --manifest streams the installed
SP definitions to the isolated test. Without either, small synthetic definitions are used.
"""
from pathlib import Path
import re
import subprocess
import tempfile

from run_render_inventory_quiet import function
from run_render_inventory_selection import definitions, options
from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def payload(args):
    if args.main or args.manifest:
        return definitions(args)

    def word(n):
        return n.to_bytes(4, "little")

    def field(s):
        return word(len(s)) + s.encode("ascii")

    data = {n: r"WEAPONFILE\weaponSlot\primary" for n in (
        "kar98k_pavlovsniper", "kar98k", "m1carbine_medic", "m1carbine",
        "sten_engineer", "sten", "30cal", "bar", "mp44", "mp44_semi", "thompson")}
    data["mp44"] += r"\altWeapon\mp44_semi"
    data["mp44_semi"] += r"\altWeapon\mp44"
    data["luger"] = r"WEAPONFILE\weaponSlot\pistol"
    for name in ("fraggrenade", "mk1britishfrag"):
        data[name] = r"WEAPONFILE\weaponSlot\grenade\slotStackable\1\clipOnly\1"
    return word(len(data)) + b"".join(field(k)+field(v) for k,v in sorted(data.items()))


def source(override=None):
    def read(rel):
        p = ROOT / "tools/source-revisions/campaign/src" / rel
        return (p if p.exists() else ROOT / "src" / rel).read_text("utf-8")

    wp = override or read("cgame/cg_weapons.c")
    bg = read("game/bg_misc.c")
    ev = read("cgame/cg_event.c")
    pm = read("game/bg_pmove.c")
    inv = read("game/bg_cod1_inventory.h")
    names = re.findall(r'case\s+WP_\w+\s*:\s*name\s*=\s*("[\w-]+")',
                       function(inv, "static int CW_WeaponRoot("))
    dry = pm.index("if ( ammoNeeded > ammoAvailable )", pm.index("ammoNeeded = cod1Weapon ? 1"))
    no_ammo = ev.index("case EV_NOAMMO:")
    pieces = (
        bg[bg.index("gitem_t bg_itemlist[]"):bg.index(";", bg.index("int bg_numItems =")) + 1],
        bg[bg.index("int weapAlts["):bg.index("\n};", bg.index("int weapAlts["))+3],
        *(function(bg, s) for s in ("weapon_t BG_FindClipForWeapon(", "weapon_t BG_FindAmmoForWeapon(",
                                    "weapon_t BG_PlayerAmmoIndex(", "qboolean BG_AkimboFireSequence( int weapon,")),
        function(pm, "int PM_WeaponAmmoAvailable("),
        "static void dryFire(void){ int cod1Weapon=CW_Active(pm->ps),ammoNeeded=1;",
        "const cwDef_t *cod1Def=CW_PSDef(pm->ps);int ammoAvailable=PM_WeaponAmmoAvailable(pm->ps->weapon);",
        pm[dry:pm.index("return;", dry)+7], "}}}",
        wp[wp.index("static int maxWeapBanks"):wp.index("};", wp.index("int weapBanksMultiPlayer["))+2],
        "#define CG_WeaponIndex findBank",
        function(wp, "int CG_WeaponIndex( int weapnum, int *bank, int *cycle ) {"),
        "#undef CG_WeaponIndex",
        LOOKUP,
        *(function(wp, s) for s in ("static qboolean CG_WeaponHasAmmo( int i ) {",
            "static qboolean CG_WeaponCanSelect(", "static qboolean CG_WeaponSelectable( int i ) {",
            "static int getNextWeapInBank(", "static int getNextWeapInBankBynum(",
            "static int getNextBankWeap(", "static int getAltWeapon( int weapnum ) {",
            "int getEquivWeapon( int weapnum ) {", "void CG_FinishWeaponChange( int lastweap, int newweap ) {",
            "void CG_NextWeap( qboolean switchBanks ) {", "static qboolean CG_Cod1CycleSlot(")),
        "#define CG_NextWeap(dir) (++legacy, CG_NextWeap(dir))",
        function(wp, "void CG_OutOfAmmoChange( void ) {"),
        "static void consume(entityState_t *es) { switch(queued) {",
        ev[no_ammo:ev.index("case EV_CHANGE_WEAPON:", no_ammo)],
        "default:break;} }",
    )
    return PREFIX + "\n".join(pieces) + TEST.replace("/* roots */", ",".join(names))


PREFIX = r"""
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#define CHECK(x) do{if(!(x)){printf("line %d %s\n",__LINE__,#x);exit(2);}}while(0)
cg_t cg;
cgs_t cgs;
vmCvar_t cg_gameType;
static snapshot_t snap;
static pmove_t movement,*pm=&movement;
static int queued,legacy,changes;
#define PM_AddEvent(e) (queued=(e))
#define PM_ContinueWeaponAnim(x) ((void)0)
#define CG_PlaySwitchSound(a,b) (++changes)
#define CG_SetSniperZoom(a,b) ((void)0)
#define DEBUGNAME(x) ((void)0)
void QDECL Com_Printf(const char *msg,...){abort();}
void QDECL Com_Error(int n,const char *msg,...){abort();}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){}
"""


LOOKUP = r"""
/* The old caller used both outputs even when the lookup failed. Supply a
 * defined empty bank in that case so the negative control never depends
 * on stack contents. The return value and all successes stay authentic. */
static int CG_WeaponIndex(int w,int *bank,int *cycle) {
    int found=findBank(w,bank,cycle);
    if(!found && bank && cycle){*bank=0;*cycle=0;}
    return found;
}
"""


TEST = r"""
static struct {char name[64],text[CW_TEXT_SIZE];int n;} input[CW_MAX_DEFS];
static int files,trials,badSelection,badFallback,empty,shared,high,grenades,controls;
static int word(void){
    int n;CHECK(fread(&n,4,1,stdin)==1 && n>0);return n;
}
static int readDef(const char *path,char *data,int max){
    int i;
    CHECK(!strncmp(path,"weapons/sp/",11));
    for(i=0;i<files;i++)if(!Q_stricmp(path+11,input[i].name)){
        CHECK(input[i].n<=max);
        memcpy(data,input[i].text,input[i].n);
        return input[i].n;
    }
    return -1;
}
static void load(void){
    const char *names[]={/* roots */};
    int i,n;
    _setmode(_fileno(stdin),_O_BINARY);
    files=word();CHECK(files<=CW_MAX_DEFS);
    for(i=0;i<files;i++){
        n=word();CHECK(n<64 && fread(input[i].name,1,n,stdin)==n);
        n=word();CHECK(n<CW_TEXT_SIZE && fread(input[i].text,1,n,stdin)==n);
        input[i].n=n;
    }
    for(i=0;i<sizeof(names)/sizeof(*names);i++)CHECK(CW_AddFamily(readDef,names[i])!=-1);
    CHECK(CW_Count()==files);
    CHECK(VERYBIGEXPLOSION==31 && WP_MP44==32 && !CW_WeaponDef(VERYBIGEXPLOSION));
}
static playerState_t *setup(int weapon,int slot){
    playerState_t *ps=&snap.ps;
    memset(ps,0,sizeof(*ps));
    cgs.cod1MapEntities=qtrue;
    cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    cg.snap=&snap;cg.time=500;cg.weaponSelect=weapon;cg.weaponSelectTime=7;
    ps->weapon=weapon;ps->stats[STAT_HEALTH]=100;
    COM_BitSet(ps->weapons,weapon);
    ps->cod1Slots[slot]=weapon;
    return ps;
}
static void grant(playerState_t *ps,int w,int slot,int clip,int stock){
    CHECK(CW_SlotCompatible(slot,w));
    COM_BitSet(ps->weapons,w);
    if(!ps->cod1Slots[slot])ps->cod1Slots[slot]=w;
    ps->ammoclip[BG_FindClipForWeapon(w)]=clip;
    ps->ammo[BG_PlayerAmmoIndex(ps,w)]=stock;
}
static void frame(int event,int expected,int unbanked){
    entityState_t es={0};
    playerState_t before;
    int w=snap.ps.weapon,bank,cycle;
    CHECK(unbanked==!findBank(w,&bank,&cycle));
    cg.weaponSelect=w;cg.weaponSelectTime=7;
    pm->ps=&cg.predictedPlayerState;
    *pm->ps=snap.ps;
    es.number=snap.ps.clientNum;es.weapon=w;
    queued=changes=legacy=0;
    dryFire();
    CHECK(queued==event);
    CHECK(pm->ps->weaponTime==(event==EV_NOAMMO?500:0));
    before=*pm->ps;
    consume(&es);
    CHECK(!memcmp(&before,pm->ps,sizeof before));
    if(unbanked && legacy)badFallback++;
    if(cg.weaponSelect!=expected || changes!=(expected!=w) || cg.weaponSelectTime!=(expected==w?7:cg.time)){
        if(badSelection<3)printf("current=%d want=%d got=%d changes=%d legacy=%d\n",w,expected,cg.weaponSelect,changes,legacy);
        ++badSelection;
    }
    if(expected==w && event==EV_NOAMMO)empty++;
    if(event!=EV_NOAMMO || !unbanked)controls++;
    ++trials;
}
int main(void){
    static const int pairs[][2]={
        {WP_KAR98K_PAVLOV,WP_KAR98K},{WP_M1CARBINE_MEDIC,WP_M1CARBINE},
        {WP_STEN_ENGINEER,WP_STEN},{WP_BROWNING30CAL,WP_BAR}
    };
    int i,j,slot,other,source;
    playerState_t *ps;
    load();
    for(i=0;i<4;i++)for(slot=1;slot<=2;slot++){
        int w=pairs[i][0],base=pairs[i][1];
        other=3-slot;
        ps=setup(w,slot);
        CHECK(CW_WeaponDef(w) && CW_WeaponDef(base) && CW_SlotCompatible(slot,w));
        CHECK(BG_FindClipForWeapon(w)==BG_FindClipForWeapon(base));
        CHECK(BG_PlayerAmmoIndex(ps,w)==BG_PlayerAmmoIndex(ps,base));
        frame(EV_NOAMMO,w,1);
        grant(ps,base,other,0,0);
        /* The shared physical pair is empty. Spare values in the private
         * variant indices do not make either weapon usable. */
        ps->ammo[w]=ps->ammoclip[w]=9;
        frame(EV_NOAMMO,w,1);
        grant(ps,WP_LUGER,CW_SLOT_PISTOL,1,0);
        frame(EV_NOAMMO,WP_LUGER,1);
        grant(ps,base,other,0,3);
        frame(EV_EMPTYCLIP,w,1);
        grant(ps,base,other,3,0);
        frame(0,w,1);
        for(source=0;source<2;source++){
            playerState_t mode;
            ps=setup(w,slot);
            COM_BitSet(ps->weapons,VERYBIGEXPLOSION);
            grant(ps,WP_MP44,other,source,1-source);
            CW_SetMode(ps,WP_MP44,CW_Find("mp44_semi"));
            mode=*ps;mode.weapon=WP_MP44;
            CHECK(CW_PSDef(&mode)==CW_Get(CW_Find("mp44_semi")));
            CHECK(COM_BitCheck(ps->weapons,31) && COM_BitCheck(ps->weapons,32));
            frame(EV_NOAMMO,WP_MP44,1);++high;
            COM_BitClear(ps->weapons,32);
            CHECK(COM_BitCheck(ps->weapons,31));
            frame(EV_NOAMMO,w,1);++high;
        }
        ps=setup(w,slot);
        grant(ps,WP_GRENADE_PINEAPPLE,CW_SLOT_GRENADE,0,0);
        grant(ps,WP_MK1,CW_SLOT_GRENADE,1,0);
        frame(EV_NOAMMO,WP_MK1,1);++grenades;
        COM_BitClear(ps->weapons,WP_MK1);
        frame(EV_NOAMMO,w,1);++grenades;
        for(j=0;j<4;j++)if(j!=i)for(source=0;source<2;source++){
            int candidate=pairs[j][0],partner=pairs[j][1];
            ps=setup(w,slot);
            grant(ps,candidate,other,source,1-source);
            CHECK(!COM_BitCheck(ps->weapons,partner));
            frame(EV_NOAMMO,candidate,1);++shared;
            COM_BitClear(ps->weapons,candidate);
            /* Stale slot plus live shared cells never confer ownership. */
            frame(EV_NOAMMO,w,1);++shared;
            COM_BitSet(ps->weapons,partner);
            frame(EV_NOAMMO,partner,1);++shared;
        }
    }
    /* A banked primary keeps its original search. Other maps, modes and
     * AI are not routed into the SP slot cycle on a bank miss. */
    ps=setup(WP_M1CARBINE,1);grant(ps,WP_KAR98K,2,1,0);
    frame(EV_NOAMMO,WP_KAR98K,0);
    for(i=0;i<3;i++){
        entityState_t es={0};
        ps=setup(WP_STEN_ENGINEER,1);
        grant(ps,WP_LUGER,CW_SLOT_PISTOL,1,0);
        if(i==0)cgs.cod1MapEntities=qfalse;
        if(i==1)cgs.gametype=cg_gameType.integer=GT_TEAM;
        if(i==2)ps->aiChar=1;
        cg.predictedPlayerState=*ps;
        es.number=ps->clientNum;es.weapon=ps->weapon;
        legacy=0;queued=EV_NOAMMO;
        consume(&es);
        CHECK(legacy==1);
        ++controls;++trials;
    }
    printf("definitions=%d cases=%d shared=%d bit32=%d grenade=%d no_candidate=%d controls=%d wrong=%d legacy=%d\n",
           files,trials,shared,high,grenades,empty,controls,badSelection,badFallback);
    CHECK(!badSelection && !badFallback);
    return 0;
}
"""


def main(args, override=None, directory=None):
    data = payload(args)
    with tempfile.TemporaryDirectory(prefix="empty_variant_", dir=directory) as tmp:
        work = stage(Path(tmp))
        (work / "test.c").write_text(source(override), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
                        "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game", "/I../renderer",
                        *flags, "test.c", "../game/q_math.c", "../game/q_shared.c",
                        "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "test.exe"], cwd=work, input=data, check=True)


if __name__ == "__main__":
    main(options())

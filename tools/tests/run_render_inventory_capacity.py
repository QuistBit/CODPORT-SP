"""MSVC x86 pickup capacity tests for the ordinary GAME and CGAME item paths.

Use --main or --manifest to stream the local SP WeaponDefs without extraction.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage

NAMES = ("stielhandgranate", "fraggrenade", "mk1britishfrag", "rgd-33russianfrag",
         "panzerfaust", "bar", "30cal", "kar98k", "kar98k_pavlovsniper",
         "m1carbine", "m1carbine_medic", "sten", "sten_engineer")
BASE = "tools/source-revisions/campaign/src/game/"


def inputs(args):
    if not (args.manifest or args.main):
        mock = (br"WEAPONFILE\weaponSlot\grenade\slotStackable\1\clipOnly\1\clipSize\10"
                br"\maxAmmo\10\sharedAmmoCapName\grenades\sharedAmmoCap\10")
        return [mock]*4 + [br"WEAPONFILE\weaponSlot\primary\clipOnly\1\clipSize\1\maxAmmo\1",
                           br"WEAPONFILE\weaponSlot\primary\clipSize\20\maxAmmo\300\startAmmo\200"] + [
                           br"WEAPONFILE\weaponSlot\primary\clipSize\20\maxAmmo\300\startAmmo\200",
                           *[br"WEAPONFILE\weaponSlot\primary\clipSize\5\maxAmmo\125\startAmmo\60"]*2,
                           *[br"WEAPONFILE\weaponSlot\primary\clipSize\15\maxAmmo\400\startAmmo\300"]*2,
                           *[br"WEAPONFILE\weaponSlot\primary\clipSize\32\maxAmmo\320\startAmmo\224"]*2]
    selected = {}
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                key = info.filename.lower().replace("\\","/")
                if key.startswith("weapons/sp/") and key[11:] in NAMES:
                    if not 0 < info.file_size < 16384:
                        raise ValueError(f"Bad size for {key}")
                    selected[key[11:]] = archive.read(info)
    return [selected[k] for k in NAMES]


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start)+2]


def main(args, override=None, directory=None):
    def source(name):
        key = BASE + name
        return override[key] if override and key in override else (ROOT / key).read_text("utf-8")
    bg = source("bg_misc.c")
    item = source("g_items.c")
    command = (ROOT / "src/game/g_cmds.c").read_text("utf-8")
    branch = command[command.index('if ( Q_stricmpn( name, "allammo", 7 )'):
                     command.index('if ( give_all || Q_stricmpn( name, "armor", 5 )')]
    payload = b"".join(len(d).to_bytes(4,"little")+d for d in inputs(args))
    grants = command[command.index("static int G_Cod1GiveUsesDefinitions("):
                     command.index("/*\n==================\nCmd_Give_f")]
    fields = bg.index("ammotable_t ammoTable[WP_NUM_WEAPONS]")
    data = "\n".join([
        bg[bg.index("#define MAX_AMMO_45"):bg.index("\n};",fields)+3],
        bg[bg.index("gitem_t bg_itemlist[]"):bg.index(";",bg.index("int bg_numItems ="))+1],
        function(bg,"weapon_t BG_FindClipForWeapon("),
        function(bg,"weapon_t BG_FindAmmoForWeapon("),
        function(bg,"weapon_t BG_PlayerAmmoIndex("),
        function(bg,"qboolean isClipOnly("),
        function(bg,"qboolean    BG_CanItemBeGrabbed("),
        item[item.index("void Fill_Clip("):item.index("//====",item.index("int Pickup_Ammo("))],
        function(item,"static int G_Cod1PickupWeapon("), grants
    ])
    with tempfile.TemporaryDirectory(prefix="teamhud_capacity_",dir=directory) as tmp:
        work = stage(Path(tmp))
        header = "bg_cod1_pickup_clip.h"
        if header in bg:
            assert header in item
            (work / "../game" / header).write_text(source(header),encoding="utf-8")
            data = f'#include "{header}"\n' + data
        test = PROBE.replace("/*definitions*/",data).replace("/*names*/",",".join(f'"{n}"' for n in NAMES))
        native = source("gsc_host/g_cod1_player_natives.inc")
        test = test.replace("/*give*/",native[native.index("case GSC_PLAYER_GIVE_WEAPON:"):
                                             native.index("case GSC_PLAYER_TAKE_WEAPON:")])
        test = test.replace("/*allammo*/",branch)
        (work / "test.c").write_text(test,encoding="utf-8")
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
               "/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer"]
        cmd += ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        failed = 0
        for target in ("GAMEDLL","CGAMEDLL"):
            subprocess.run(cmd + ["/D"+target,"/Fe"+target+".exe","test.c","../game/q_math.c","../game/q_shared.c",
                                  "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
            failed |= subprocess.run([work / (target+".exe")],cwd=work,input=payload).returncode
        if failed:
            raise SystemExit(1)


PROBE = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "q_shared.h"
#include "bg_public.h"
#include "bg_cod1_inventory.h"
#include <stdio.h>
#include <io.h>
#include <fcntl.h>
#define RESPAWN_SP -1
#define RESPAWN_AMMO 40
#define PICKUP_FORCE 2
typedef struct {playerState_t ps;struct {int autoActivate;} pers;} testClient_t;
typedef struct {
    entityState_t s;
    testClient_t *client;
    int aiCharacter,count,spawnflags,cod1DroppedAmmo,cod1DropClip,cod1DropReserve;
    int cod1DropOwner,cod1DropOwnerUntil;
    gitem_t *item;
} gentity_t;
vmCvar_t g_gametype,cg_gameType,g_dmflags,g_gameskill,g_weaponTeamRespawn,g_weaponRespawn;
static struct {int time;} level;
static testClient_t client;
static gentity_t player,pickup;
static int mismatch,failed,transfers,denied,cases,boxes;
static int expectedDrop,outClip,outStock,nativeMap=1,sharedTrials,badShared,badGrant;
static int G_Cod1MapEntities(void){return nativeMap;}
/* The campaign exchange fixture checks the actual placement, ownership,
 * drop lifetime and trap failures. Here capture its two committed cells. */
static gentity_t *G_Cod1DropInventoryWeapon(gentity_t *a,gentity_t *b,int w){
    int i,ac,cc;
    playerState_t *ps=&a->client->ps;
    if(w!=expectedDrop || !w || !COM_BitCheck(ps->weapons,w))abort();
    ac=BG_PlayerAmmoIndex(ps,w);cc=BG_FindClipForWeapon(w);
    outStock=ps->ammo[ac];outClip=ps->ammoclip[cc];
    ps->ammo[ac]=ps->ammoclip[cc]=0;
    COM_BitClear(ps->weapons,w);
    for(i=1;i<CW_SLOT_COUNT;i++)if(ps->cod1Slots[i]==w)ps->cod1Slots[i]=0;
    expectedDrop=0;
    return b;
}
void QDECL Com_Error(int n,const char *msg,...){abort();}
void QDECL Com_Printf(const char *msg,...){abort();}
/*definitions*/
#define REQUIRE(x) do{if(!(x)){if(failed<3)printf("failed line %d\n",__LINE__);failed++;}}while(0)
static int configure(int type,int wp,int held,int own){
    int i;
    for(i=1;i<bg_numItems;i++)if(bg_itemlist[i].giType==type && bg_itemlist[i].giTag==wp)break;
    if(i==bg_numItems)return 0;
    memset(&client,0,sizeof(client));memset(&pickup,0,sizeof(pickup));
    pickup.item=&bg_itemlist[i];pickup.s.modelindex=i;pickup.cod1DropOwner=-1;
    player.client=&client;
    if(own)COM_BitSet(client.ps.weapons,wp);
    client.ps.ammoclip[BG_FindClipForWeapon(wp)]=held;
    return 1;
}
static void check(int expected){
    int actual=BG_CanItemBeGrabbed(&pickup.s,&client.ps);
    if(actual!=expected)mismatch++;
    cases++;if(!actual)denied++;
}
static void grantEach(gentity_t *ent,int amount) {
    int give_all=0;
    const char *name="allammo";
    /*allammo*/
}
static int give(int w) {
    playerState_t before=client.ps,after=before;
    int weapon=w,definition=CW_WeaponRoot(w),i,limit,ammo,clip;
    const cwDef_t *def=CW_Get(definition);
    enum { GSC_PLAYER_GIVE_WEAPON=1 };
    if(!def)return 0;
    switch(GSC_PLAYER_GIVE_WEAPON) {
    /*give*/
    }
    client.ps=after;
    return 1;
refuse:
    return 0;
}
static void sharedPair(int incoming,int peer) {
    int ac,cc,capacity,maximum,initial,full,inClip,inStock,loaded,stock,s,other;
    playerState_t *ps=&client.ps;
    REQUIRE(configure(IT_WEAPON,incoming,0,0));
    ac=BG_PlayerAmmoIndex(ps,incoming);cc=BG_FindClipForWeapon(incoming);
    capacity=CW_MaxClip(ps,incoming);maximum=CW_MaxAmmo(ps,incoming);
    initial=(int)CW_Number(CW_WeaponDef(incoming),"startAmmo");
    REQUIRE(ac==BG_PlayerAmmoIndex(ps,peer) && cc==BG_FindClipForWeapon(peer));
    REQUIRE(capacity==CW_MaxClip(ps,peer) && maximum==CW_MaxAmmo(ps,peer));
    REQUIRE(initial>0 && initial<maximum && capacity>2);
    other=ac==WP_BAR?WP_KAR98K:WP_BAR;
    REQUIRE(give(incoming));
    REQUIRE(ps->ammoclip[cc]==capacity && ps->ammo[ac]==initial);
    ps->ammoclip[cc]=2;ps->ammo[ac]=maximum-1;
    REQUIRE(give(peer) && give(peer));
    if(ps->ammoclip[cc]!=2 || ps->ammo[ac]!=maximum-1)badGrant++;
    REQUIRE(COM_BitCheck(ps->weapons,incoming) && COM_BitCheck(ps->weapons,peer));
    REQUIRE(configure(IT_WEAPON,incoming,0,0));
    REQUIRE(give(other) && give(incoming));
    REQUIRE(ps->ammoclip[cc]==capacity && ps->ammo[ac]==initial);
    REQUIRE(ps->ammo[BG_PlayerAmmoIndex(ps,other)]==(int)CW_Number(CW_WeaponDef(other),"startAmmo"));
    for(full=0;full<3;full++)for(s=0;s<7;s++) {
        /* free slot, occupied slot retaining peer, occupied slot dropping peer */
        inClip=s==0?0:s==1?capacity:2;
        inStock=s==0?0:s==1?maximum:4;
        loaded=s==1?0:s==2||s==4?capacity-1:s==5?capacity:1;
        stock=s==1?0:s==3||s==4?maximum-1:s==6?maximum:7;
        REQUIRE(configure(IT_WEAPON,incoming,loaded,0));
        COM_BitSet(ps->weapons,peer);ps->cod1Slots[1]=peer;
        ps->ammo[ac]=stock;
        if(full) {
            COM_BitSet(ps->weapons,other);ps->cod1Slots[2]=other;
            ps->ammoclip[BG_FindClipForWeapon(other)]=1;
            ps->ammo[BG_PlayerAmmoIndex(ps,other)]=3;
        }
        ps->weapon=full==1?other:peer;
        client.pers.autoActivate=PICKUP_FORCE;
        expectedDrop=full?ps->weapon:0;
        pickup.cod1DroppedAmmo=1;pickup.cod1DropClip=inClip;pickup.cod1DropReserve=inStock;
        check(1);
        REQUIRE(G_Cod1PickupWeapon(&pickup,&player)==RESPAWN_SP && !expectedDrop);
        REQUIRE(COM_BitCheck(ps->weapons,incoming));
        REQUIRE(CW_OccupiedSlot(ps,incoming)==(full==2?1:2));
        if(full==2) {
            REQUIRE(!COM_BitCheck(ps->weapons,peer) && outClip==loaded && outStock==stock);
            REQUIRE(ps->ammoclip[cc]==inClip && ps->ammo[ac]==inStock);
        } else {
            int sum=stock+loaded+inStock+inClip;
            if(full)REQUIRE(outClip==1 && outStock==3);
            REQUIRE(COM_BitCheck(ps->weapons,peer));
            if(sum>maximum+capacity)sum=maximum+capacity;
            if(ps->ammo[ac]+ps->ammoclip[cc]!=sum || ps->ammo[ac]>maximum ||
               ps->ammoclip[cc]>capacity || (stock+inStock<=maximum && loaded+inClip<=capacity &&
               (ps->ammo[ac]!=stock+inStock || ps->ammoclip[cc]!=loaded+inClip)))badShared++;
        }
        sharedTrials++;
    }
    /* A previously owned single WP remains an ordinary duplicate pickup. */
    REQUIRE(configure(IT_WEAPON,incoming,1,1));
    ps->ammo[ac]=3;pickup.cod1DroppedAmmo=1;pickup.cod1DropClip=1;pickup.cod1DropReserve=2;
    REQUIRE(G_Cod1PickupWeapon(&pickup,&player)==RESPAWN_SP);
    REQUIRE(ps->ammoclip[cc]==1 && ps->ammo[ac]==6);
    /* A numeric peer alone is insufficient outside the local CoD map. */
    REQUIRE(configure(IT_WEAPON,incoming,2,0));
    COM_BitSet(ps->weapons,peer);ps->ammo[ac]=3;
    pickup.cod1DroppedAmmo=1;pickup.cod1DropClip=1;pickup.cod1DropReserve=2;
    nativeMap=0;
    REQUIRE(G_Cod1PickupWeapon(&pickup,&player)==RESPAWN_SP);
    nativeMap=1;
    REQUIRE(ps->ammoclip[cc]==1 && ps->ammo[ac]==2);
}
int main(void){
    const char *names[]={/*names*/};
    int tags[]={WP_GRENADE_LAUNCHER,WP_GRENADE_PINEAPPLE,WP_MK1,WP_RGD33,WP_PANZERFAUST,WP_BAR,
                WP_BROWNING30CAL,WP_KAR98K,WP_KAR98K_PAVLOV,WP_M1CARBINE,WP_M1CARBINE_MEDIC,WP_STEN,WP_STEN_ENGINEER};
    int i,j,size,k,mode;
    char data[CW_TEXT_SIZE];
    playerState_t *ps=&client.ps;
    _setmode(_fileno(stdin),_O_BINARY);
    g_gametype.integer=cg_gameType.integer=GT_SINGLE_PLAYER;
    for(i=0;i<(int)(sizeof(tags)/sizeof(tags[0]));i++){
        if(fread(&size,4,1,stdin)!=1||size<1||size>=sizeof(data)||
           fread(data,1,size,stdin)!=size||CW_Parse(&cwDefs[cwCount],names[i],data,size)<0)abort();
        cwCount++;
        if(!CW_WeaponDef(tags[i]))abort();
    }
    memset(&client,0,sizeof(client));player.client=&client;
    G_GiveWeaponSet(ps);
    for(i=0;i<WP_NUM_WEAPONS;i++)
        REQUIRE(!!COM_BitCheck(ps->weapons,i) == !!CW_WeaponDef(i));
    REQUIRE(!COM_BitCheck(ps->weapons,WP_NONE));
    grantEach(&player,1);
    for(i=5;i<13;i+=2){
        int ac=BG_PlayerAmmoIndex(ps,tags[i]),cc=BG_FindClipForWeapon(tags[i]);
        if(ps->ammo[ac]+ps->ammoclip[cc]!=1)printf("allammo 1 cell=%d stock=%d clip=%d\n",ac,ps->ammo[ac],ps->ammoclip[cc]);
        REQUIRE(ps->ammo[ac]+ps->ammoclip[cc]==1);
    }
    memset(&client,0,sizeof(client));
    nativeMap=0;G_GiveWeaponSet(ps);grantEach(&player,1);nativeMap=1;
    REQUIRE(COM_BitCheck(ps->weapons,WP_NONE));
    REQUIRE(ps->ammoclip[WP_BAR]==2);
    memset(&client,0,sizeof(client));
    g_gametype.integer=GT_WOLF;grantEach(&player,1);g_gametype.integer=GT_SINGLE_PLAYER;
    REQUIRE(ps->ammoclip[WP_BAR]==2);
    for(i=0;i<5;i++){
        int wp=tags[i],cap=i==4?1:10;
        REQUIRE(CW_MaxClip(ps,wp)==cap && CW_Number(CW_WeaponDef(wp),"clipOnly")==1);
        REQUIRE(configure(IT_WEAPON,wp,1,0));check(0);
        REQUIRE(configure(IT_WEAPON,wp,0,1));ps->ammo[BG_PlayerAmmoIndex(ps,wp)]=1;check(0);
        REQUIRE(configure(IT_WEAPON,wp,-1,1));check(0);
        for(k=0;k<=cap;k++){
            REQUIRE(configure(IT_WEAPON,wp,k,1));check(k<cap);
            if(configure(IT_AMMO,wp,k,1)){check(k<cap);boxes++;}
        }
    }
    REQUIRE(boxes>0);
    for(i=0;i<4;i++)for(j=0;j<4;j++)if(i!=j){
        int wp=tags[i],peer=tags[j],cc=BG_FindClipForWeapon(wp),pc=BG_FindClipForWeapon(peer);
        for(mode=0;mode<5;mode++)for(k=0;k<=10;k++){
            int old=mode<2?2:0,expected=10-k,amount=7;
            if(!configure(mode==4?IT_AMMO:IT_WEAPON,wp,old,mode<2 || mode==4))continue;
            COM_BitSet(ps->weapons,peer);ps->ammoclip[pc]=k;
            check(expected>old);
            if(expected<=old)continue;
            if(expected>old+amount)expected=old+amount;
            pickup.count=amount;
            if(mode==1 || mode==3){
                pickup.cod1DroppedAmmo=1;pickup.cod1DropClip=3;pickup.cod1DropReserve=4;
            }
            if(mode==4)REQUIRE(Pickup_Ammo(&pickup,&player)==RESPAWN_SP);
            else REQUIRE(G_Cod1PickupWeapon(&pickup,&player)==RESPAWN_SP);
            if(ps->ammoclip[cc]!=expected || ps->ammoclip[pc]!=k ||
               ps->ammo[BG_PlayerAmmoIndex(ps,wp)]!=0 || !COM_BitCheck(ps->weapons,wp))transfers++;
        }
    }
    /* Ordinary magazines retain their two literal counts. */
    REQUIRE(configure(IT_WEAPON,WP_BAR,0,0));check(1);
    pickup.cod1DroppedAmmo=1;pickup.cod1DropClip=3;pickup.cod1DropReserve=4;
    REQUIRE(G_Cod1PickupWeapon(&pickup,&player)==RESPAWN_SP);
    REQUIRE(ps->ammoclip[WP_BAR]==3 && ps->ammo[WP_BAR]==4);
    for(i=5;i<13;i+=2){
        sharedPair(tags[i],tags[i+1]);
        sharedPair(tags[i+1],tags[i]);
    }
    printf("shared transfers=%d failures=%d grants=%d\n",sharedTrials,badShared,badGrant);
    failed+=badShared+badGrant;
    /* Legacy actors, multiplayer, and missing definitions keep donor rules. */
    REQUIRE(configure(IT_WEAPON,WP_GRENADE_PINEAPPLE,10,1));ps->aiChar=1;check(1);
    ps->aiChar=0;g_gametype.integer=cg_gameType.integer=GT_WOLF;check(1);
    g_gametype.integer=cg_gameType.integer=GT_SINGLE_PLAYER;cwCount=0;check(1);
    ps->ammoclip[WP_GRENADE_PINEAPPLE]=15;check(0);
#ifdef GAMEDLL
    printf("GAME ");
#else
    printf("CGAME ");
#endif
    printf("cases=%d denied=%d bad admission=%d bad transfers=%d other failures=%d\n",
           cases,denied,mismatch,transfers,failed);
    return mismatch || transfers || failed;
}
'''


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--main",type=Path)
    group.add_argument("--manifest",type=Path)
    return parser


if __name__=="__main__":
    main(arguments().parse_args())

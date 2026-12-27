#!/usr/bin/env python3
"""Check SP fire dispatch before the predicted entity is rebuilt for the frame.
Uses real CG_PredictPlayerState, Pmove, action reset, state events, CW registry,
CG_FireWeapon and recoil dispatch. Render/audio calls and traces are observed.
"""
from pathlib import Path
import re
import subprocess
import tempfile

import run_campaign_bound_prediction_test as prediction
import run_render_view_dispatch as view
import run_render_inventory_empty_variant as inventory
from run_render_inventory_quiet import function
from run_render_inventory_selection import definitions, options
from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def read(rel):
    p=ROOT / "tools/source-revisions/campaign/src" / rel
    return (p if p.exists() else ROOT / "src" / rel).read_text("utf-8")


def payload(args):
    if args.main or args.manifest:
        return definitions(args)

    def word(n):
        return n.to_bytes(4,"little")

    def field(s):
        return word(len(s))+s.encode("ascii")

    source=r"WEAPONFILE\weaponSlot\primary\weaponType\bullet\clipSize\12\maxAmmo\60\fireTime\0.1\fireDelay\0"
    defs={k:source for k in ("bar","bar_slow","mp44","kar98k","mp40","thompson")}
    defs["bar"]+=r"\altWeapon\bar_slow"
    defs["bar_slow"]+=r"\altWeapon\bar"
    defs["panzerfaust"]=source.replace("bullet","projectile")
    defs["fraggrenade"]=source.replace("bullet","grenade").replace("primary","grenade")
    return word(len(defs))+b"".join(field(k)+field(v) for k,v in sorted(defs.items()))


def source(override=None):
    wp=override or read("cgame/cg_weapons.c")
    vm=read("cgame/cg_cod1_viewmodel.h")
    state=read("cgame/cg_playerstate.c")
    action=read("game/gsc_host/g_cod1_player_natives.inc")
    events=read("cgame/cg_event.c")
    shot=wp.index("void CG_FireWeapon( centity_t *cent ) {")
    ca=events.index("case EV_FIRE_WEAPON:",events.index("void CG_EntityEvent("))
    cb=events.index("case EV_COD1_EJECT_BRASS:",ca)
    pre=prediction.CLIENT.split("@ADJUST@")[0].replace(
        "void CG_TransitionPlayerState(playerState_t *ps,playerState_t *ops){transitions++;}", "")
    stub=view.PREFIX[view.PREFIX.index("vmCvar_t cg_brassTime"):]
    stub=stub.replace("static void CG_WeaponFireRecoil(int weapon){recoil++;}",
                      "void CG_Cod1FireRecoil(void){recoil++;}")
    data=inventory.source(wp)
    data=data[data.index("static struct {char name[64],text[CW_TEXT_SIZE]"):data.index("static playerState_t *setup(")]
    return "\n".join((
        pre,
        '#include "cg_cod1_render_test.h"',
        '#include "../game/bg_cod1_viewprofile.h"',
        '#include "../game/bg_cod1_fire_event.h"',
        '#include <fcntl.h>\n#include <io.h>',
        stub,
        data,
        function(action,"static void PlayerNativeActionReset("),
        function(read("cgame/cg_ents.c"),"void CG_AdjustPositionForMover("),
        function(vm,"static qboolean CG_Cod1ViewReady("),
        function(vm,"static qboolean CG_Cod1SelectViewWeapon("),
        function(wp,"void CG_WeaponFireRecoil( int weapon ) {"),
        wp[shot:wp.index("// lightning gun only does this",shot)]+"donorFire++;\n}",
        EVENTS.replace("@EVENTS@",events[ca:cb]),
        function(state,"void CG_CheckPlayerstateEvents( playerState_t *ps, playerState_t *ops ) {"),
        "void CG_TransitionPlayerState(playerState_t *ps,playerState_t *ops){transitions++;CG_CheckPlayerstateEvents(ps,ops);}",
        TEST,
    ))


EVENTS=r"""
static int fired,seen,lastParm,seenWeapon,brass;
#define DEBUGNAME(x) ((void)0)
void CG_Cod1BrassEvent(centity_t *cent,int event,int sequence){
    if(event==EV_FIRE_WEAPON || event==EV_FIRE_WEAPON_LASTSHOT)brass=cent->currentState.eventParm;
}
void CG_Cod1BrassCorrectionEvent(centity_t *cent,int old,int event,int sequence){}
void CG_EntityEvent(centity_t *cent,vec3_t position){
    int event=cent->currentState.event&~EV_EVENT_BITS;
    if(event==EV_FIRE_WEAPON||event==EV_FIRE_WEAPON_LASTSHOT){
        seenWeapon=cent->currentState.weapon;lastParm=cent->currentState.eventParm;
        seen=event;fired++;
    }
    switch(event){
        @EVENTS@
    default:break;
    }
}
"""


TEST=r"""
static snapshot_t first,last;
static int mismatches,missing,wrongRecoil,wrongHistory,delayed,attempts;
static void reset(void){
    cg_cod1ActiveRoot=-1;
    cg_cod1ViewModel=cg_cod1LastShot=0;
    cg_cod1ShotTime=-10000;registration=1;
    donorFire=sounds=played=recoil=muzzles=lastMuzzle=aliasWeapon=lastFamily=0;
    transitions=seen=fired=lastParm=seenWeapon=brass=0;
    cg.lastFiredWeapon=0;
}
static void shot(int weapon,int definition,int prev,int clip,int next){
    playerState_t *ps;
    int slot=CW_SlotKind(weapon),e=clip==1?EV_FIRE_WEAPON_LASTSHOT:EV_FIRE_WEAPON;
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));memset(ring,0,sizeof(ring));
    memset(&first,0,sizeof(first));memset(&last,0,sizeof(last));
    cgs.cod1MapEntities=qtrue;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    pmove_fixed.integer=0;pmove_msec.integer=8;
    cg_errorDecay.integer=100;cg_errorDecay.value=100;
    bg_prone_yawcap.integer=85;bg_prone_softyawedge.integer=1;
    first.serverTime=1000;last.serverTime=1050;
    first.ps.commandTime=1000;
    first.ps.pm_type=PM_NORMAL;first.ps.stats[STAT_HEALTH]=100;
    first.ps.groundEntityNum=ENTITYNUM_NONE;first.ps.gravity=800;first.ps.speed=190;
    first.ps.viewheight=DEFAULT_VIEWHEIGHT;
    first.ps.weapon=prev;
    if(prev)COM_BitSet(first.ps.weapons,prev);
    cg.predictedPlayerState=first.ps;cg.validPPS=qtrue;
    BG_PlayerStateToEntityState(&cg.predictedPlayerState,&cg.predictedPlayerEntity.currentState,qfalse);
    cg.snap=&first;cg.nextSnap=next?&last:NULL;
    last.ps=first.ps;
    ps=next?&last.ps:&first.ps;
    COM_BitSet(ps->weapons,weapon);
    ps->cod1Slots[slot]=weapon;ps->ammoclip[BG_FindClipForWeapon(weapon)]=clip;
    CW_SetMode(ps,weapon,definition);
    PlayerNativeActionReset(ps,weapon);
    CHECK(CW_PSDef(ps)==CW_Get(definition));
    cg.oldTime=1010;cg.time=1025;latest=2;
    ring[1].serverTime=1000;ring[1].weapon=prev;
    ring[2].serverTime=1020;ring[2].weapon=weapon;
    ring[1].wbuttons=ring[2].wbuttons=WBUTTON_COD1_STANCE;
    ring[2].buttons=BUTTON_ATTACK;
    reset();++attempts;
    CG_PredictPlayerState();
    if(fired!=1 || lastParm!=definition+1 || seenWeapon!=prev || seen!=e){
        if(failures<5)printf("def=%s event=%d expect=%d parm=%d needed=%d prev=%d seen=%d fired=%d transitions=%d current=%d state=%d ammo=%d\n",
            CW_Get(definition)->name,seen,e,lastParm,definition+1,prev,seenWeapon,fired,transitions,cg.predictedPlayerState.weapon,
            cg.predictedPlayerState.weaponstate,cg.predictedPlayerState.ammoclip[BG_FindClipForWeapon(weapon)]);
        ++failures;return;
    }
    CHECK(brass==definition+1 && transitions==1 && !donorFire);
    CHECK(cg.predictedPlayerState.weapon==weapon && cg.predictedPlayerEntity.currentState.weapon==prev);
    if(aliasWeapon!=weapon)++mismatches;
    if(muzzles!=1 || lastMuzzle!=50+definition || lastFamily!=1+CW_FamilyRoot(definition) ||
       cg_cod1ShotTime!=cg.time || cg_cod1LastShot!=(clip==1))++missing;
    if(recoil!=1)++wrongRecoil;
    if(cg.lastFiredWeapon!=weapon)++wrongHistory;
    BG_PlayerStateToEntityState(&cg.predictedPlayerState,&cg.predictedPlayerEntity.currentState,qfalse);
    CHECK(cg.predictedPlayerEntity.currentState.weapon==weapon);
    if(prev!=weapon)++delayed;
}
static int controls;
static void checkControls(void){
    int i,bar=CW_Find("bar"),slow=CW_Find("bar_slow");
    CHECK(bar>=0 && slow>=0);
    for(i=0;i<20;i++){
        centity_t other,*cent=&cg.predictedPlayerEntity;
        entityState_t before,*e;
        int original=WP_MP40,expected=WP_MP40;
        memset(&cg,0,sizeof(cg));memset(&first,0,sizeof(first));
        cgs.cod1MapEntities=qtrue;cgs.gametype=GT_SINGLE_PLAYER;
        cg.snap=&first;cg.time=1100;
        cg.predictedPlayerState.weapon=WP_BAR;
        if(i==9){memset(&other,0,sizeof(other));cent=&other;}
        e=&cent->currentState;e->weapon=original;e->event=EV_FIRE_WEAPON;e->eventParm=bar+1;
        reset();
        switch(i){
        case 0:e->eventParm=0;break;
        case 1:e->eventParm=-1;break;
        case 2:e->eventParm=CW_MAX_DEFS+1;break;
        case 3:e->eventParm=slow+1;break; /* same WP, other mode */
        case 4:e->event=EV_FIRE_WEAPONB;break;
        case 5:e->aiChar=1;break;
        case 6:cg.predictedPlayerState.aiChar=1;break;
        case 7:cgs.gametype=GT_TEAM;break;
        case 8:cgs.cod1MapEntities=qfalse;break;
        case 9:break; /* Non-predicted delivery */
        case 10:e->number=2;break;
        case 11:cg.predictedPlayerState.clientNum=3;break;
        case 12:e->eventParm=CW_Find("panzerfaust")+1;expected=WP_PANZERFAUST;break;
        case 13:e->eventParm=CW_Find("fraggrenade")+1;expected=WP_GRENADE_PINEAPPLE;break;
        case 14:world=1;break;
        case 15:first.ps.persistant[PERS_HWEAPON_USE]=1;break;
        case 16:cg.demoPlayback=qtrue;break;
        case 17:first.ps.pm_flags=PMF_FOLLOW;break;
        case 18:first.ps.aiChar=1;break;
        case 19:e->eventParm=CW_Find("thompson")+1;break;
        }
        before=*e;CG_FireWeapon(cent);
        CHECK(!memcmp(&before,e,sizeof(before)));
        CHECK(!muzzles&&!recoil&&cg_cod1ShotTime==-10000);
        if(i==14 || i==15){
            CHECK(!aliasWeapon&&!cg.lastFiredWeapon&&!donorFire);
            CHECK(i==15?played==77:!played);
        }else if(i==5)CHECK(donorFire==1&&!aliasWeapon&&cg.lastFiredWeapon==expected);
        else CHECK(aliasWeapon==expected&&cg.lastFiredWeapon==expected&&!donorFire);
        world=0;
        ++controls;
    }
}
int main(void){
    int i,w,clip,next,defs=0;
    load();
    for(i=0;i<files;i++){
        const cwDef_t *d=CW_Get(i);
        cg_cod1Views[i].muzzleFx=50+i;
        if(strcmp(CW_String(d,"weaponType"),"bullet")||CW_Number(d,"fireDelay")!=0)continue;
        for(w=1;w<WP_NUM_WEAPONS;++w)if(CW_WeaponRoot(w)==CW_FamilyRoot(i))break;
        CHECK(w<WP_NUM_WEAPONS);if(w>=WP_NUM_WEAPONS)continue;
        ++defs;
        for(clip=1;clip<=2;++clip)for(next=0;next<=1;++next){
            shot(w,i,w,clip,next);
            shot(w,i,w==WP_MP40?WP_BAR:WP_MP40,clip,next);
            shot(w,i,WP_NONE,clip,next);
        }
    }
    checkControls();
    printf("controls=%d files=%d bullet=%d attempts=%d delayed=%d alias=%d muzzle=%d recoil=%d history=%d failed=%d\n",
           controls,files,defs,attempts,delayed,mismatches,missing,wrongRecoil,wrongHistory,failures);
    if(failures||!defs)return 2;
    return mismatches||missing||wrongRecoil||wrongHistory;
}
"""


def run(args,override=None,directory=None,expected=0):
    data=payload(args)
    flags=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="inventory_fire_",dir=directory) as tmp:
        host=Path(tmp)
        work=stage(host)
        units=("cgame/cg_predict.c","game/bg_pmove.c","game/bg_slidemove.c",
               "game/bg_misc.c","game/cod_jump_land.c","game/cod_step.c")
        for rel in units:
            (host / rel).write_text(read(rel),encoding="utf-8")
        (work / "test.c").write_text(source(override),encoding="utf-8")
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/fp:precise","/DWIN32","/D_WINDOWS",
             "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/Gw","/I.","/I../game",
             "/I../renderer","/I../qcommon",*flags,"test.c",*(host/p for p in units),
             "../game/q_math.c","../game/q_shared.c","/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=work,check=True)
        status=subprocess.run([work / "test.exe"],cwd=work,input=data)
        if status.returncode!=expected:
            raise SystemExit("test failed "+str(status.returncode))


if __name__=="__main__":
    run(options())

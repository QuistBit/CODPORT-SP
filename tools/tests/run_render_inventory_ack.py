#!/usr/bin/env python3
"""Exercise fresh and held native weapon pickups with no newer move command.
Run in an x86 MSVC developer prompt. --manifest/--main streams optional WeaponDefs.
"""
from pathlib import Path
import re
import subprocess
import tempfile
import run_campaign_bound_prediction_test as prediction
import run_render_inventory_empty_variant as inventory
import run_render_inventory_selection as selection
from run_render_inventory_quiet import function
from run_render_inventory_selection import definitions, options
from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def read(rel):
    p=ROOT / "tools/source-revisions/campaign/src" / rel
    return (p if p.exists() else ROOT / "src" / rel).read_text("utf-8")


def source():
    game=read("game/g_main.c")
    begin=game.index("if ( ent->eventTime && level.time - ent->eventTime > EVENT_VALID_MSEC ) {")
    end=game.index("if ( ent->freeAfterEvent )",begin)
    age=re.search(r"#define\s+EVENT_VALID_MSEC\s+(\d+)",read("game/g_local.h")).group(1)
    expiry=("#define EVENT_VALID_MSEC "+age+"\nstatic void elapsed_event(gentity_t *ent){\n"+
            game[begin:end]+"\n    ent->eventTime=0;\n}\n}\n")
    pre=prediction.CLIENT.split("@ADJUST@")[0].replace(
        "void CG_TransitionPlayerState(playerState_t *ps,playerState_t *ops){transitions++;}", "")
    data=inventory.source()
    data=data[data.index("static struct {char name[64],text[CW_TEXT_SIZE]"):data.index("static playerState_t *setup(")]
    selected=selection.sources(None)
    callbacks=selected[selected.index("static snapshot_t snap,next;"):selected.index("void BG_AddPredictableEventToPlayerstate(")]
    body=selected[selected.index("void G_AddPredictableEvent("):selected.index("static void predict(void)")]
    callbacks="\n".join(l for l in callbacks.splitlines() if not l.startswith(
        ("void QDECL Com_", "weapon_t BG_PlayerAmmoIndex", "weapon_t BG_FindClipForWeapon", "qboolean BG_CanItemBeGrabbed")))
    callbacks=callbacks.replace("static int cases,wrong2,wrong4,bankOnNew,roots,swaps;","")
    body=body.replace("static void transition(playerState_t *ps,playerState_t *ops){int respawned=0;",
        "void CG_TransitionPlayerState(playerState_t *ps,playerState_t *ops){int respawned=0;transitions++;")
    body=body.replace("case EV_GENERAL_SOUND: break;", "case EV_GENERAL_SOUND: ++custom;break;")
    return "\n".join((
        '#define CG_TEST_NATIVE_PICKUPS 1', pre,
        '#include "../game/bg_cod1_inventory.h"',
        '#include <fcntl.h>\n#include <io.h>',
        '#define CHECK(x) do {if(!(x)){printf("failed line %d: %s\\n",__LINE__,#x);exit(2);}}while(0)',
        '#define BG_CanItemBeGrabbed(a,b) qtrue',
        'vmCvar_t cg_autoswitch,g_gametype,g_weaponTeamRespawn,g_weaponRespawn;',
        'static int custom;',
        data,
        function(read("cgame/cg_ents.c"),"void CG_AdjustPositionForMover("),
        function(read("cgame/cg_cod1_pickup_sound.inc"),"int CG_Cod1WeaponPickupItem("),
        callbacks,
        body,
        expiry,
        TEST,
    ))


TEST=r"""
static int runs,withMove,withoutMove,late,notice,switches,repeat;
static int itemIndex(int w){
    for(int i=1;i<bg_numItems;++i)
        if(bg_itemlist[i].giType==IT_WEAPON && bg_itemlist[i].giTag==w)return i;
    return 0;
}
static void one(int w,int scenario,int noise,int predictable,int onNext,int timing,int mode,
                int age,int count,int synchronous,int idleSeen){
    playerState_t *ps=&client.ps,before;
    int n=itemIndex(w),from=WP_BAR,owned=scenario==1,replaced=scenario==2;
    int shift=age?1000:0;
    int fixed=timing==1, moves=timing==0, commandTime=shift+(fixed?1008:1004);
    int should=w!=from&&(replaced||(!owned&&mode!=0));
    CHECK(n>0&&n<256&&CW_WeaponDef(w));
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));memset(ring,0,sizeof(ring));
    memset(&snap,0,sizeof(snap));memset(&next,0,sizeof(next));
    memset(&client,0,sizeof(client));memset(&actor,0,sizeof(actor));memset(&pickup,0,sizeof(pickup));
    cgs.cod1MapEntities=qtrue;cgs.gametype=cg_gameType.integer=g_gametype.integer=GT_SINGLE_PLAYER;
    pmove_fixed.integer=fixed;pmove_msec.integer=8;
    cg_errorDecay.integer=100;cg_errorDecay.value=100;
    bg_prone_yawcap.integer=85;bg_prone_softyawedge.integer=1;
    cg_autoswitch.integer=mode;
    level.time=1050+shift;actor.client=&client;actor.health=100;
    ps->commandTime=commandTime;
    ps->pm_type=PM_NORMAL;ps->stats[STAT_HEALTH]=100;
    ps->groundEntityNum=ENTITYNUM_NONE;ps->gravity=800;ps->speed=190;
    ps->viewheight=DEFAULT_VIEWHEIGHT;
    ps->weapon=from;ps->eventSequence=age?count:(onNext?255:0);
    if(age){
        for(int i=count-MAX_EVENTS;i<count;i++)if(i>=0){
            ps->events[i&(MAX_EVENTS-1)]=EV_COD1_FOOTSTEP;
            ps->eventParms[i&(MAX_EVENTS-1)]=133;
        }
        /* With a reset, even event id, item index and sequence could all
         * equal the previous packet. The client cannot infer an epoch. */
        if(count==1&&!noise&&!owned){ps->events[0]=EV_ITEM_PICKUP;ps->eventParms[0]=n;}
    }
    ps->oldEventSequence=ps->entityEventSequence=ps->eventSequence;
    COM_BitSet(ps->weapons,from);ps->cod1Slots[1]=from;ps->ammoclip[BG_FindClipForWeapon(from)]=2;
    if(owned)COM_BitSet(ps->weapons,w);
    if(replaced){
        COM_BitSet(ps->weapons,WP_M1CARBINE);
        ps->cod1Slots[2]=WP_M1CARBINE;
        client.pers.autoActivate=PICKUP_FORCE;
    }
    CW_SyncSlots(ps);before=*ps;
    client.pers.predictItemPickup=predictable;
    pickup.item=&bg_itemlist[n];pickup.s.modelindex=n;pickup.active=1;pickup.noise_index=noise?207:0;
    sounds=ammoSounds=changes=drops=bankCalls=custom=transitions=0;
    if(age){
        actor.eventTime=level.time-age;
        elapsed_event(&actor);
        CHECK(ps->eventSequence==count);
        if(age>EVENT_VALID_MSEC){
            CHECK(!actor.eventTime&&ps->oldEventSequence==count&&ps->entityEventSequence==count);
            for(int i=0;i<MAX_EVENTS;i++)CHECK(!ps->events[i]&&!ps->eventParms[i]);
            if(idleSeen)before=*ps;
        }else CHECK(actor.eventTime==level.time-age);
    }
    Touch_Item(&pickup,&actor,NULL);
    if(age)CHECK(actor.eventTime==level.time&&actor.r.eventTime==level.time);
    CHECK(COM_BitCheck(ps->weapons,w)&&CW_OccupiedSlot(ps,w));
    CHECK(ps->eventSequence==before.eventSequence+1+noise);
    CHECK(drops==replaced&&ps->weapon==(replaced?WP_NONE:from));
    cg.predictedPlayerState=before;cg.validPPS=qtrue;
    BG_PlayerStateToEntityState(&cg.predictedPlayerState,&cg.predictedPlayerEntity.currentState,qfalse);
    snap.serverTime=1000+shift;next.serverTime=1050+shift;snap.ps=onNext?before:*ps;next.ps=*ps;
    cg.snap=&snap;cg.nextSnap=onNext?&next:NULL;
    cg.oldTime=1010+shift;cg.time=1025+shift;latest=2;cg.weaponSelect=from;cg.weaponSelectTime=7;
    ring[1].serverTime=shift+(fixed?1001:1004);ring[1].weapon=from;
    ring[2].serverTime=shift+(fixed?1005:moves?1010:1004);ring[2].weapon=ps->weapon;
    ring[1].wbuttons=ring[2].wbuttons=WBUTTON_COD1_STANCE;
    /* CG_TransitionSnapshot owns this call in synchronous mode. */
    cg_synchronousClients.integer=synchronous;
    if(synchronous)CG_TransitionPlayerState(&cg.snap->ps,&before);
    CG_PredictPlayerState();
    CHECK(cg.predictedPlayerState.eventSequence==ps->eventSequence);
    CHECK(moves?cg.predictedPlayerState.commandTime>commandTime:cg.predictedPlayerState.commandTime==commandTime);
    ++runs;if(moves)++withMove;else ++withoutMove;
    if(cg.itemPickup!=n||cg.cod1WeaponAmmoPickup!=owned)++notice;
    if(cg.weaponSelect!=(should?w:from))++switches;
    if(moves)CHECK(cg.itemPickup==n&&cg.cod1WeaponAmmoPickup==owned&&cg.weaponSelect==(should?w:from));
    if(cg.itemPickup && (cg.itemPickupTime!=cg.time || custom!=noise ||
        sounds!=(!owned&&!noise) || ammoSounds!=(owned&&!noise)))abort();
    /* The ack can be rendered twice. A later real command must neither
     * lose the event nor deliver it twice. */
    cg.oldTime=cg.time;cg.time+=4;
    CG_PredictPlayerState();
    cg.oldTime=cg.time;cg.time+=24;
    snap=next;cg.snap=&snap;cg.nextSnap=NULL;
    latest=3;ring[3]=ring[2];ring[3].serverTime=1020+shift;
    CG_PredictPlayerState();
    if(!cg.itemPickup)++late;
    if(sounds>1||ammoSounds>1||custom>1||(cg.itemPickup&&cg.itemPickupTime!=1025+shift))++repeat;
    cg_synchronousClients.integer=0;
}
static int controls;
static void negative(int fault){
    playerState_t *ps,*old;
    int slot,n=itemIndex(WP_THOMPSON);
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));memset(ring,0,sizeof(ring));
    memset(&snap,0,sizeof(snap));memset(&next,0,sizeof(next));
    pmove_fixed.integer=0;pmove_msec.integer=8;
    cgs.cod1MapEntities=qtrue;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    old=&cg.predictedPlayerState;
    old->stats[STAT_HEALTH]=100;old->pm_type=PM_NORMAL;old->commandTime=1004;
    old->eventSequence=3;old->weapon=WP_BAR;COM_BitSet(old->weapons,WP_BAR);
    snap.ps=*old;next.ps=*old;ps=&next.ps;
    snap.serverTime=1000;next.serverTime=1050;cg.snap=&snap;cg.nextSnap=&next;
    cg.validPPS=qtrue;cg.oldTime=1010;cg.time=1025;latest=2;cg.weaponSelect=WP_BAR;
    ring[1].serverTime=ring[2].serverTime=1004;
    slot=ps->eventSequence&(MAX_EVENTS-1);
    BG_AddPredictableEventToPlayerstate(EV_ITEM_PICKUP,n,ps);
    switch(fault){
    case 0:cgs.cod1MapEntities=qfalse;break;
    case 1:cgs.gametype=cg_gameType.integer=GT_TEAM;break;
    case 2:cg.mapRestart=qtrue;break;
    case 3:cg.clientNum=1;break;
    case 4:old->clientNum=1;break;
    case 5:ps->persistant[PERS_SPAWN_COUNT]++;break;
    case 6:old->aiChar=1;break;
    case 7:ps->aiChar=1;break;
    case 8:ps->pm_flags=PMF_FOLLOW;break;
    case 9:ps->pm_type=PM_INTERMISSION;break;
    case 10:ps->persistant[PERS_TEAM]=TEAM_SPECTATOR;break;
    case 11:old->stats[STAT_HEALTH]=0;break;
    case 12:ps->stats[STAT_HEALTH]=0;break;
    case 13:old->commandTime+=10;break;
    case 14:old->eventSequence=ps->eventSequence;break;
    case 15:old->eventSequence=ps->eventSequence+1;break;
    case 16:ps->eventParms[slot]=0;break;
    case 17:ps->eventParms[slot]=bg_numItems;break;
    case 18:ps->events[slot]=EV_GENERAL_SOUND;break;
    case 19:ps->eventParms[slot]=itemIndex(WP_MAUSER);CHECK(ps->eventParms[slot]>0);break;
    case 20:
        for(int i=1;i<bg_numItems;++i)
            if(bg_itemlist[i].giType==IT_HEALTH){ps->eventParms[slot]=i;break;}
        CHECK(ps->eventParms[slot]!=n);
        break;
    case 21:
        for(int i=0;i<MAX_EVENTS;++i)BG_AddPredictableEventToPlayerstate(EV_GENERAL_SOUND,n,ps);
        break;
    case 22:
        ps->events[slot]=EV_GENERAL_SOUND;
        ps->events[slot-1]=EV_ITEM_PICKUP;
        ps->eventParms[slot-1]=n;
        break;
    }
    transitions=0;CG_PredictPlayerState();
    CHECK(transitions==0&&cg.weaponSelect==WP_BAR&&!cg.itemPickup);
    ++controls;
}
int main(void){
    int i,scenario,noise,predictable,onNext,timing,mode;
    static const int weapons[]={WP_THOMPSON,WP_STEN_ENGINEER,WP_KAR98K_PAVLOV,WP_BROWNING30CAL};
    load();
    for(i=0;i<4;i++)for(scenario=0;scenario<3;scenario++)for(noise=0;noise<2;noise++)
    for(predictable=0;predictable<2;predictable++)for(onNext=0;onNext<2;onNext++)
    for(timing=0;timing<3;timing++)for(mode=0;mode<=4;mode+=2)
        one(weapons[i],scenario,noise,predictable,onNext,timing,mode,0,0,0,0);
    /* Match both observed pauses (1000 and 1050 ms), with an idle
     * snapshot accepted in between or with the clearing step skipped. */
    static const int counts[]={1,4,5,16,17,18,19,254,255,256,257};
    for(int sync=0;sync<2;sync++)for(int age=950;age<=1100;age+=50)
    for(int idle=0;idle<=(age>EVENT_VALID_MSEC);idle++)
    for(size_t c=0;c<sizeof(counts)/sizeof(counts[0]);c++)
    for(predictable=0;predictable<2;predictable++)for(scenario=0;scenario<3;scenario++)
    for(noise=0;noise<2;noise++)for(onNext=0;onNext<(sync?1:2);onNext++)
    for(timing=sync?2:0;timing<3;timing++)
        one(WP_THOMPSON,scenario,noise,predictable,onNext,timing,0,age,counts[c],sync,idle);
    for(i=0;i<23;i++)negative(i);
    printf("controls=%d files=%d runs=%d moved=%d noMove=%d missing=%d stillMissing=%d lostSelect=%d repeated=%d\n",
           controls,files,runs,withMove,withoutMove,notice,late,switches,repeat);
    return notice||late||switches||repeat;
}
"""


def run(args,override=None,directory=None,expected=0):
    data=definitions(args)
    flags=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="inventory_ack_",dir=directory) as tmp:
        host=Path(tmp)
        work=stage(host)
        units=("cgame/cg_predict.c","game/bg_pmove.c","game/bg_slidemove.c",
               "game/bg_misc.c","game/cod_jump_land.c","game/cod_step.c")
        for rel in units:
            (host / rel).write_text(override if rel=="cgame/cg_predict.c" and override else read(rel),encoding="utf-8")
        (work / "test.c").write_text(source(),encoding="utf-8")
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

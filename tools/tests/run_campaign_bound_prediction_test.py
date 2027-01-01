"""Run live GAME seat publication and CGAME bound prediction in x86 MSVC.

No client, map or installed data is needed. The vehicle fixture supplies tag
matrices and committed owners. Real GAME emits twelve player states including
normal exit and forced retirement. CGAME receives them as decoded snapshots,
uses the real command loop, Pmove, view angles, lean, stance and weapon timing.
Animation, collision in empty space, traps and the final event sink are isolated.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_seat_test import source as seat_source, stage as seat_stage, ROOT as SEAT_ROOT, GAME
from run_render_material_common import ROOT
from run_render_inventory_quiet import function
from run_render_material_efx_sampling import stage

assert SEAT_ROOT==ROOT
SEAT=r'''
#include "bg_cod1_lean.h"
static void emit(FILE *out,int mode){
    playerState_t *ps=&g_clients[0].ps;
    assert(G_Cod1PlayerLinkEndFrame(g_entities));
    assert(ps->cod1LinkMode==mode);
    assert(!!(ps->stats[STAT_COD1_MODE]&COD1_VEHICLE_WEAPON)==!!mode);
    assert(fwrite(ps,sizeof(*ps),1,out)==1);
}
int main(void){
    playerState_t *ps=&g_clients[0].ps;
    FILE *f=fopen("seat.bin","wb");
    assert(f);
    for(int k=0;k<4;k++){
        setup(17);
        ps->gravity=800;ps->speed=190;ps->commandTime=1000;
        ps->stats[STAT_COD1_EDGES]|=COD1_LEAN_ACTIVE;
        ps->groundEntityNum=ENTITYNUM_NONE;
        ps->mins[0]=ps->mins[1]=-15;ps->maxs[0]=ps->maxs[1]=15;ps->maxs[2]=48;
        ps->standViewHeight=ps->viewheight=36;
        ps->crouchViewHeight=16;ps->deadViewHeight=-16;
        if(k&1)gscVehicleBank.definitions[0].type=4;
        assert(toggle(car,man));
        assert(ps->delta_angles[YAW]==24576-17&&fabs(ps->viewangles[YAW]-135)<.001f);
        assert(!ps->viewlocked&&ps->viewlocked_entNum==((k&1)?ENTITYNUM_NONE:CAR));
        emit(f,1);
        assert(ps->origin[0]==100&&ps->origin[1]==4&&ps->origin[2]==64);
        tagX+=20;level.time+=50;level.framenum++;
        emit(f,1);
        assert(ps->origin[1]==24);
        if(k&2){
            assert(EntityLinksRetire(&car,0));
            assert(GscVehicleRetireReferences(&car)==gscVehicles);
        }else assert(toggle(car,man));
        assert(!G_Cod1EntityLinkPlayerBound(&man)&&ps->viewlocked_entNum==ENTITYNUM_NONE);
        emit(f,0);
        assert((k&2)?ps->origin[1]==24:ps->origin[1]==-20);
    }
    return fclose(f);
}
'''
def seats(work,flags):
    seat_stage(work)
    body=seat_source().split("static void positions(")[0]+SEAT
    (work / "seat.c").write_text(body,encoding='utf-8')
    args=["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
          "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
          "/I", GAME, "/I", ROOT / "src/game/gsc_host", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
          "seat.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"]
    subprocess.run(args,cwd=work,check=True)
    subprocess.run([work / "seat.exe"],cwd=work,check=True)


CLIENT=r'''
#include "cg_local.h"
#include "../game/bg_local.h"

#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <assert.h>
#include "../game/bg_cod1_lean.h"
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
vmCvar_t cg_animState,cg_autoactivate,cg_engineerChargeTime,cg_errorDecay,cg_gameType,
    cg_nopredict,cg_norender,cg_predictItems,cg_reloading,cg_showmiss,cg_soldierChargeTime,
    cg_synchronousClients,pmove_fixed,pmove_msec,bg_prone_yawcap,bg_prone_softyawedge;
static int transitions,cmCalls;
static usercmd_t ring[6];
static int latest;
void QDECL CG_Printf(const char*msg,...){(void)msg;}
void QDECL Com_Printf(const char*msg,...){(void)msg;}
void QDECL Com_Error(int level,const char*msg,...){
    fprintf(stderr,"unexpected error %d %s\n",level,msg);exit(2);
}
void CG_TransitionPlayerState(playerState_t *ps,playerState_t *ops){transitions++;}
#ifndef CG_TEST_NATIVE_PICKUPS
int CG_Cod1WeaponPickupItem(int index){abort();return 0;}
int CG_Cod1AliasPickupItem(int index){abort();return 0;}
#endif
int trap_GetCurrentCmdNumber(void){return latest;}
qboolean trap_GetUserCmd(int n,usercmd_t*out){
    if(n<=0 || n>latest)return qfalse;
    *out=ring[n];return qtrue;
}
void trap_Cvar_Set(const char*k,const char*v){assert(0);}
void trap_SnapVector(float *v){for(int i=0;i<3;i++)v[i]=(float)(int)v[i];}
clipHandle_t trap_CM_InlineModel(int index){assert(0);return 0;}
clipHandle_t trap_CM_TempBoxModel(const vec3_t a,const vec3_t b){assert(0);return 0;}
clipHandle_t trap_CM_TempCapsuleModel(const vec3_t a,const vec3_t b){assert(0);return 0;}
int trap_CM_PointContents(const vec3_t a,clipHandle_t h){return 0;}
int trap_CM_TransformedPointContents(const vec3_t p,clipHandle_t h,const vec3_t o,const vec3_t a){assert(0);return 0;}
#define TRACEARGS trace_t*r,const vec3_t s,const vec3_t e,const vec3_t mn,const vec3_t mx,clipHandle_t h,int mask
static void air(trace_t *r,const vec3_t e){
    ++cmCalls;
    memset(r,0,sizeof(*r));r->fraction=1;r->entityNum=ENTITYNUM_NONE;VectorCopy(e,r->endpos);
}
void trap_CM_BoxTrace(TRACEARGS){air(r,e);}
void trap_CM_CapsuleTrace(TRACEARGS){air(r,e);}
void trap_CM_TransformedBoxTrace(TRACEARGS,const vec3_t o,const vec3_t a){assert(0);}
void trap_CM_TransformedCapsuleTrace(TRACEARGS,const vec3_t o,const vec3_t a){assert(0);}
int BG_AnimScriptAnimation(playerState_t*ps,aistateEnum_t x,scriptAnimMoveTypes_t m,qboolean c){return 0;}
int BG_AnimScriptEvent(playerState_t*ps,scriptAnimEventTypes_t e,qboolean c,qboolean f){return 0;}
void BG_UpdateConditionValue(int c,int op,int v,qboolean x){}
void BG_AnimUpdatePlayerStateConditions(pmove_t*m){}
float BG_AnimGetFootstepGap(playerState_t*ps,float x){return 0;}


@ADJUST@

/* Sample the personal weapon input inside the bound post-timer call.
 * The following full prediction tests still use the real PM_Weapon. */
static int personalCalls;
static usercmd_t personalCommand;
static void PM_Weapon(void){personalCommand=pm->cmd;++personalCalls;}
@AFTER_TIMER@

static void seatTrigger(playerState_t *ps,int armed){
    pmove_t move={0};
    pmove_t *saved=pm;
    playerState_t sample=*ps;
    if(!armed)sample.stats[STAT_COD1_MODE]&=~COD1_VEHICLE_WEAPON;
    pm=&move;move.ps=&sample;
    for(int bits=0;bits<4;bits++){
        move.cmd.buttons=BUTTON_ACTIVATE|BUTTON_GESTURE|
            (bits&1?BUTTON_ATTACK:0)|(bits&2?BUTTON_SPRINT:0);
        move.cmd.wbuttons=WBUTTON_LEANRIGHT;
        usercmd_t original=move.cmd,expected=original;
        if(armed)expected.buttons&=~(BUTTON_ATTACK|BUTTON_SPRINT);
        personalCalls=0;
        assert(PM_Cod1AfterTimer(&move,&pml,0)==1&&personalCalls==1);
        assert(!memcmp(&personalCommand,&expected,sizeof(expected)));
        assert(!memcmp(&move.cmd,&original,sizeof(original)));
    }
    pm=saved;
}

static snapshot_t first,last;
static playerState_t rows[4][3];
static int total,positions,looks,timers,freeErr,rejections,pairs,freeCases,lookOnly,stale;

#define FAIL(field) do { ++(field); if((field)<3)fprintf(stderr,#field " at line %d case %d\n",__LINE__,total); } while(0)

static playerState_t *prepare(int k,int a,int b,int fixed){
    ++total;
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));memset(ring,0,sizeof(ring));
    cgs.cod1MapEntities=qtrue;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    pmove_fixed.integer=fixed;pmove_msec.integer=8;
    cg_errorDecay.integer=100;cg_errorDecay.value=100;
    bg_prone_yawcap.integer=85;bg_prone_softyawedge.integer=1;
    first.ps=rows[k][a];last.ps=rows[k][b];
    first.serverTime=1000;last.serverTime=1050;
    first.ps.weaponTime=last.ps.weaponTime=200;
    first.ps.pm_time=last.ps.pm_time=70;
    cg.snap=&first;cg.nextSnap=&last;
    cg.oldTime=1010;cg.time=1025;
    latest=2;
    for(int i=1;i<=latest;i++){
        ring[i].serverTime=i==2?1020:1000;
        ring[i].angles[YAW]=17+(i==2?4096:0);
        ring[i].angles[PITCH]=i==2?2048:0;
        ring[i].wbuttons=WBUTTON_COD1_STANCE;
        ring[i].forwardmove=127;ring[i].rightmove=100;ring[i].upmove=24;
    }
    transitions=cmCalls=0;
    return &cg.predictedPlayerState;
}

static void live(int k,int fixed,int scenario){
    playerState_t *ps=prepare(k,0,1,fixed);
    int ms=fixed?24:20;
    switch(scenario){
    case 1:ring[2].upmove=-127;break;
    case 2:ring[2].wbuttons|=WBUTTON_LEANRIGHT;break;
    case 3:ring[2].wbuttons|=WBUTTON_LEANRIGHT;last.ps.stats[STAT_COD1_MODE]|=COD1_BLOCK_LEAN_RIGHT;break;
    case 4:last.ps.pm_flags|=PMF_IGNORE_INPUT;ring[2].wbuttons|=WBUTTON_LEANRIGHT;break;
    case 5:cg.thisFrameTeleport=qtrue;break;
    case 6:cg.nextFrameTeleport=qtrue;break;
    case 7:cg.nextSnap=NULL;break;
    case 8:last.ps.pm_type=PM_DEAD;last.ps.stats[STAT_HEALTH]=0;last.ps.cod1LinkMode=5;
           last.ps.cod1EyeHeight=51;last.ps.cod1EyeTarget=8;last.ps.leanf=.5f;break;
    case 9:first.ps.cod1LinkMode=0;break;
    case 10:ring[2].serverTime=1160;ms=160;break;
    case 11:ring[2].wbuttons|=WBUTTON_COD1_PRONE;break;
    }
    CG_PredictPlayerState();
    int fromA=scenario>=5 && scenario<=7;
    if(ps->origin[0]!=100 || ps->origin[1]!=(fromA?4:14) || ps->origin[2]!=64 ||
       ps->velocity[0]!=72 || ps->velocity[1] || ps->velocity[2] ||
       ps->groundEntityNum!=ENTITYNUM_NONE || VectorLength(cg.predictedError)!=0 ||
       (scenario==5 && cg.thisFrameTeleport))FAIL(positions);
    if(ps->commandTime!=1000+ms || transitions!=1 ||
       ps->pm_time!=(ms>=70?0:70-ms) || (scenario!=8 && ps->weaponTime!=200-ms))FAIL(timers);
    if(scenario==8){
        if(ps->cod1LinkMode!=5 || ps->viewangles[YAW]!=135 ||
           ps->cod1EyeHeight>=51 || ps->leanf>=.5f || !cmCalls)FAIL(looks);
    }else{
        if(ps->cod1LinkMode!=1 || ps->viewangles[YAW]!=157.5f || ps->viewangles[PITCH]!=11.25f ||
           ((scenario==2)!=(ps->leanf>0)) || ((scenario==1)!=!!(ps->pm_flags&PMF_DUCKED)) ||
           (ps->pm_flags&PMF_COD1_PRONE) || ps->cod1EyeTarget!=(scenario==1?40:60))FAIL(looks);
    }
}

static void pair(int k,int n){
    playerState_t *ps=prepare(k,0,1,0);
    ++pairs;
    first.ps.cod1LinkAngles[YAW]=170;last.ps.cod1LinkAngles[YAW]=-170;
    first.ps.viewangles[PITCH]=0;last.ps.viewangles[PITCH]=720;
    first.ps.velocity[0]=0;last.ps.velocity[0]=72;
    first.ps.bobCycle=250;last.ps.bobCycle=4;
    latest=1;
    if(n==1)cg.time=975;
    if(n==2)cg.time=1075;
    if(n>=3)last.serverTime=1003-n;
    CG_PredictPlayerState();
    float f=n==0?.5f:n==1?-.5f:1.5f;
    if(n<3){
        if(ps->origin[1]!=4+20*f || ps->velocity[0]!=72*f || ps->bobCycle!=250+(int)(10*f) ||
           ps->cod1LinkAngles[YAW]!=170+20*f || ps->viewangles[PITCH]!=360*f)FAIL(positions);
    }else if(ps->origin[1]!=24 || ps->cod1LinkAngles[YAW]!=-170 ||
             ps->viewangles[PITCH]!=720 || ps->bobCycle!=4)FAIL(positions);
    if(ps->commandTime!=1000 || transitions || ps->pm_time!=70)FAIL(timers);
}

static void pre(int k){
    playerState_t *ps=prepare(k,0,1,1);
    latest=1;ring[1].angles[YAW]=17+4096;ring[1].serverTime=1020;
    ++lookOnly;
    CG_PredictPlayerState();
    if(ps->origin[1]!=14 || ps->viewangles[YAW]!=157.5f || ps->commandTime!=1000 ||
       ps->pm_time!=70 || ps->weaponTime!=200 || transitions)FAIL(looks);
}

static void detached(int k,int fixed){
    playerState_t *ps=prepare(k,0,1,fixed);
    CG_PredictPlayerState();
    ++freeCases;
    /* The next selected B is independent of whether the previous player
     * remained alive, had a viewlocked_entNum, or changed teleport bits. */
    first.ps=last.ps;
    last.ps=rows[k][2];last.ps.commandTime=1025;
    last.ps.weaponTime=175;last.ps.pm_time=45;
    ring[1].serverTime=1025;ring[2].serverTime=1060;
    first.serverTime=1050;last.serverTime=1100;
    cg.time=1075;cg.oldTime=1025;
    transitions=cmCalls=0;
    CG_PredictPlayerState();
    playerState_t result=*ps;
    if(result.cod1LinkMode || result.commandTime!=(fixed?1064:1060) || !transitions || !cmCalls ||
       !memcmp(result.origin,last.ps.origin,sizeof(result.origin)))FAIL(freeErr);
    /* Compare with ordinary unbound prediction at the same target. */
    first.ps=last.ps;
    cg.validPPS=qfalse;
    CG_PredictPlayerState();
    if(memcmp(result.origin,ps->origin,sizeof(result.origin)) ||
       memcmp(result.velocity,ps->velocity,sizeof(result.velocity)) ||
       memcmp(result.viewangles,ps->viewangles,sizeof(result.viewangles)))FAIL(freeErr);
}

static void refuse(int k,int kind){
    playerState_t *ps=prepare(k,0,1,0);
    ++stale;
    switch(kind){
    case 0:last.ps.stats[STAT_COD1_EDGES]&=~COD1_LEAN_ACTIVE;break;
    case 1:ring[2].wbuttons=0;break;
    case 2:last.ps.cod1LinkMode=5;break;
    case 3:last.ps.standViewHeight=35;break;
    case 4:last.ps.stats[STAT_COD1_MODE]|=3<<COD1_STANCE_PERMISSION_SHIFT;break;
    }
    CG_PredictPlayerState();
    if(transitions || ps->origin[1]!=14 || ps->commandTime!=1000 ||
       ps->pm_time!=70 || ps->weaponTime!=200 || ps->velocity[2])FAIL(rejections);
}
static void control(int k,int n){
    playerState_t *ps=prepare(k,0,1,0);
    if(n<5){
        if(!n)cg.demoPlayback=qtrue;
        if(n==1)first.ps.pm_flags|=PMF_FOLLOW;
        if(n==2)cg_nopredict.integer=1;
        if(n==3)cg_synchronousClients.integer=1;
        if(n==4)first.ps.eFlags|=EF_MG42_ACTIVE;
        CG_PredictPlayerState();
        if(ps->commandTime!=1000 || ps->pm_time!=70 || transitions ||
           ps->viewangles[YAW]!=(n<2?135:157.5f) || ps->origin[1]!=14)FAIL(freeErr);
        cg_nopredict.integer=cg_synchronousClients.integer=0;
    }else{
        /* Link mode alone must not select campaign movement in other profiles. */
        if(n==5)cgs.cod1MapEntities=qfalse;
        if(n==6)cgs.gametype=GT_FFA;
        if(n==7)last.ps.cod1LinkMode=0;
        if(n==8){last.ps.cod1LinkMode=2;last.ps.pm_type=PM_NOCLIP;}
        if(n==9){last.ps.cod1LinkMode=4;last.ps.pm_type=PM_DEAD;last.ps.stats[STAT_HEALTH]=0;}
        CG_PredictPlayerState();
        if(ps->commandTime!=1020 || transitions!=1 ||
           !memcmp(ps->origin,last.ps.origin,sizeof(ps->origin)))FAIL(freeErr);
    }
}
int main(void){
    FILE *f=fopen("../seat.bin","rb");assert(f);
    assert(fread(rows,sizeof(rows),1,f)==1 && fgetc(f)==EOF);fclose(f);
    for(int k=0;k<4;k++){
        seatTrigger(&rows[k][0],1);
        seatTrigger(&rows[k][1],0);
        for(int fixed=0;fixed<2;fixed++){
            for(int i=0;i<12;i++)live(k,fixed,i);
            detached(k,fixed);
        }
        pre(k);
        for(int i=0;i<10;i++)control(k,i);
        for(int i=0;i<5;i++){pair(k,i);refuse(k,i);}
    }
    printf("cases=%d pairs=%d fixed_first=%d detached=%d refused=%d errors position=%d angle=%d timers=%d free=%d refusal=%d\n",
           total,pairs,lookOnly,freeCases,stale,positions,looks,timers,freeErr,rejections);
    return !!(positions+looks+timers+freeErr+rejections);
}

'''


def main(args, override=None, directory=None):
    def source(name):
        if override and name in override:
            return override[name]
        path = ROOT / "tools/source-revisions/campaign/src" / name
        return (path if path.exists() else ROOT / "src" / name).read_text("utf-8")

    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="bound_prediction_", dir=directory) as tmp:
        host = Path(tmp)
        seats(host, flags)
        work = stage(host)
        units = ("cgame/cg_predict.c", "game/bg_pmove.c", "game/bg_slidemove.c",
                 "game/bg_misc.c", "game/cod_jump_land.c", "game/cod_step.c")
        for rel in (*units, *(override or {})):
            (host / rel).write_text(source(rel), encoding="utf-8")
        adjust = function(source("cgame/cg_ents.c"), "void CG_AdjustPositionForMover(")
        timer = function(source("game/bg_pmove.c"), "static int PM_Cod1AfterTimer(")
        (work / "test.c").write_text(CLIENT.replace("@ADJUST@", adjust).replace("@AFTER_TIMER@", timer), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/Gw",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon", *flags,
               "test.c", *(host / p for p in units), "../game/q_math.c", "../game/q_shared.c",
               "/link", "/OPT:REF", "/incremental:no"]
        subprocess.run(cmd, cwd=work, check=True)
        subprocess.run([work / "test.exe"], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    main(parser.parse_args())

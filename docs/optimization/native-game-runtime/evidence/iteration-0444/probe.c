#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_prone_pitch.h"
#include "bg_cod1_lean.h"
#include "bg_cod1_speed.h"
pmove_t *pm;
pml_t pml;
#include "movement.inc"
#include "mode.inc"
#include "bg_cod1_link_cmd.h"

static pmove_t move;
static playerState_t ps;
static int traces;
static float fraction=.25f;
static void collide(trace_t *hit,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                    const vec3_t end,int owner,int mask) {
    assert(owner==0 && mask==MASK_PLAYERSOLID && start[2]==93);
    assert(mins[0]==-8 && maxs[2]==8 && end[2]<=start[2]);
    memset(hit,0,sizeof(*hit));
    hit->fraction=fraction;
    traces++;
}
static void init(int health) {
    memset(&ps,0,sizeof(ps));memset(&move,0,sizeof(move));memset(&pml,0,sizeof(pml));
    pm=&move;move.ps=&ps;move.trace=collide;
    ps.stats[STAT_HEALTH]=health;
    ps.pm_type=health>0?PM_NORMAL:PM_DEAD;
    ps.stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
    ps.commandTime=1000;ps.pm_time=70;
    ps.groundEntityNum=8;
    VectorSet(ps.origin,11,22,33);VectorSet(ps.velocity,7,-8,9);
    VectorSet(ps.viewangles,12,23,34);VectorSet(ps.delta_angles,256,512,1024);
    ps.cod1EyeTarget=60;ps.cod1EyeHeight=60;ps.viewheight=60;
    move.cmd.forwardmove=80;move.cmd.rightmove=41;move.cmd.upmove=20;
    move.cmd.wbuttons=WBUTTON_COD1_STANCE;
}
#include "bg_cod1_link_stance.h"
static int stance(void) {
    return (ps.pm_flags&PMF_COD1_PRONE)?1:((ps.pm_flags&PMF_DUCKED)?2:0);
}
static int request(void) {
    return (move.cmd.wbuttons&WBUTTON_COD1_PRONE)?16384:(move.cmd.upmove<0?32768:0);
}
static void one(int id,int mode,int old,int want,int denied,int held) {
    int t,prior=0,intent,h=old==2?11:old?40:60;
    init(mode==1?100:0);
    ps.cod1LinkMode=Cod1LinkInputMode(0,0,ps.stats[STAT_HEALTH],1);
    assert(ps.cod1LinkMode==mode);
    VectorSet(ps.mins,-15,-15,-24);VectorSet(ps.maxs,15,15,46);
    ps.crouchViewHeight=16;ps.standViewHeight=36;ps.deadViewHeight=DEAD_VIEWHEIGHT;
    ps.viewheight=h-24;ps.cod1EyeTarget=h;ps.cod1EyeHeight=(float)h;
    ps.stats[STAT_COD1_MODE]=denied<<COD1_STANCE_PERMISSION_SHIFT;
    if(old)ps.pm_flags|=PMF_DUCKED;
    if(old==2)ps.pm_flags|=PMF_COD1_PRONE;
    if(held)ps.pm_flags|=PMF_IGNORE_INPUT;
    if(want==2)move.cmd.wbuttons|=WBUTTON_COD1_PRONE;
    move.cmd.upmove=want==1?-127:0;
    intent=BG_Cod1LinkRequest(&move.cmd);
    assert(intent==want);
    for(t=1;t<=14;++t) {
        int result,cmd=request();
        if(held)move.cmd.upmove=0;
        unsigned bits;
        pml.msec=50;pml.frametime=50*.001f;
        move.cmd.serverTime=ps.commandTime=1000+50*t;
        assert(BG_Cod1LinkEnterMove(pm,&pml,ps.cod1LinkMode));
        result=BG_Cod1LinkStance(pm,&pml,&intent,1);
        assert(result!=C1LS_UNAVAILABLE);
        if(result==C1LS_DROP) {
            assert(t==1 && stance()==(old==2?1:old?2:0) && cmd==request());
            printf("%d drop\n",id);
            return;
        }
        PM_DropTimers();
        assert(ps.groundEntityNum==ENTITYNUM_NONE && ps.pm_time==(t==1?20:0));
        assert(move.mins[0]==-15 && move.mins[1]==-15 && move.mins[2]==-24);
        assert(move.maxs[0]==15 && move.maxs[1]==15 && !traces);
        assert(ps.origin[0]==11 && ps.origin[1]==22 && ps.origin[2]==33);
        assert(ps.velocity[0]==7 && ps.velocity[1]==-8 && ps.velocity[2]==9);
        if(result!=C1LS_OK) {
            assert(!prior && t==1);
            prior=result==C1LS_STAND?140:141;
        }
        memcpy(&bits,&ps.cod1EyeHeight,4);
        /* Dead movement clears the RTCW axes, where crouch is encoded.
         * Its original stance bits are independent of these axes. */
        if(!held && mode==1)assert(intent==BG_Cod1LinkRequest(&move.cmd));
        printf("%d %d %d %d %08x %d %d %d %d %d %d\n",id,t,stance(),ps.viewheight+24,bits,
            ps.cod1EyeStart,ps.cod1EyeTarget,ps.cod1EyeDown,(int)move.maxs[2]+24,
            intent==2?16384:intent==1?32768:0,prior);
    }
}
static void movingPrecision(int wide,int id,int target,int down,int dt,int height) {
    int intent=0;
    unsigned bits;
    init(100);
    ps.cod1LinkMode=C1LINK_BOUND;
    ps.pm_flags=PMF_IGNORE_INPUT|PMF_COD1_PRONE|PMF_DUCKED;
    ps.crouchViewHeight=40;ps.standViewHeight=60;
    ps.cod1EyeTarget=target;ps.cod1EyeDown=down;
    ps.cod1EyeStart=dt==999?0:1050-dt;ps.cod1EyeHeight=(float)height;
    move.cmd.serverTime=1050;
    pml.msec=50;pml.frametime=.05f;
    assert(BG_Cod1LinkEnterMove(pm,&pml,ps.cod1LinkMode));
    assert(BG_Cod1LinkStance(pm,&pml,&intent,wide)==C1LS_OK);
    assert(!intent && stance()==1 && !traces);
    memcpy(&bits,&ps.cod1EyeHeight,4);
    printf("held %d %d %d %08x %d %d %d\n",id,(int)move.maxs[2],ps.viewheight,bits,
           ps.cod1EyeStart,ps.cod1EyeTarget,ps.cod1EyeDown);
}
static void moving(int id,int target,int down,int dt,int height) {
    movingPrecision(1,id,target,down,dt,height);
    movingPrecision(0,id,target,down,dt,height);
}
int main(void) {
    int intent=0;
    #include "cases.inc"
    #include "held.inc"
    init(100);
    assert(BG_Cod1LinkStance(pm,&pml,&intent,1)==C1LS_UNAVAILABLE);
    ps.cod1LinkMode=C1LINK_BOUND;
    assert(BG_Cod1LinkStance(pm,&pml,&intent,1)==C1LS_UNAVAILABLE);
    assert(ps.cod1EyeHeight==60 && !move.maxs[2]);
    return 0;
}

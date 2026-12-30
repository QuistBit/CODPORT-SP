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
#include "bg_cod1_posture_state.h"
#include "bg_cod1_stance_move.h"
#include "linked.inc"
#include "bg_cod1_prone_turn.h"
#include "add.inc"

static pmove_t move;
static playerState_t ps;

static int test,probes,solid;
static float hitFraction[2];
static void collide(trace_t *hit,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                    const vec3_t end,int owner,int mask) {
    assert(!owner && mask==MASK_DEADSOLID);
    int index=probes++&1;
    float f=hitFraction[index];
    int flags=(solid>>(2*index))&3;
    memset(hit,0,sizeof(*hit));
    for(int k=0;k<3;k++){
        assert(mins[k]==-6 && maxs[k]==6);
        hit->endpos[k]=(float)((double)start[k]+(double)f*((double)end[k]-start[k]));
    }
    hit->fraction=f;hit->allsolid=flags&1;hit->startsolid=flags>>1;
    printf("T %d %.9g %.9g %.9g %.9g %.9g %.9g\n",test,start[0],start[1],start[2],end[0],end[1],end[2]);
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
static void one(int id,int yaw,int moving,float first,float second,int flags,int held,int mode,int fixed,int span,float body,int automatic,int ground,int limit,int prior){
    cod1ProneOrientation_t pose={body,9,10,11};
    test=id;probes=0;solid=flags;hitFraction[0]=first;hitFraction[1]=second;
    init(mode==1?100:0);
    ps.cod1LinkMode=Cod1LinkInputMode(0,0,ps.stats[STAT_HEALTH],1);
    assert(ps.cod1LinkMode==mode);
    ps.pm_flags=PMF_DUCKED|PMF_COD1_PRONE|(held?PMF_IGNORE_INPUT:0);
    ps.cod1PronePitchValid=1;
    ps.groundEntityNum=ground==2047?ENTITYNUM_NONE:ground;
    VectorSet(ps.mins,-15,-15,-24);VectorSet(ps.maxs,15,15,48);
    ps.origin[2]=57;
    if(prior>=0){VectorSet(ps.origin,15,25,59);pose.height=pose.torso=pose.waist=0;}
    ps.standViewHeight=36;ps.crouchViewHeight=16;ps.deadViewHeight=-16;
    ps.cod1EyeTarget=11;ps.cod1EyeHeight=11;ps.viewheight=-13;
    if(!moving || held)move.cmd.forwardmove=move.cmd.rightmove=0;
    move.cmd.upmove=0;
    if(!held)move.cmd.wbuttons|=WBUTTON_LEANLEFT;
    VectorSet(move.cmd.angles,8192,(yaw-512)&65535,0);
    int requested=BG_Cod1LinkRequest(&move.cmd);
    if(prior>=0 && fixed){
        for(int k=0;k<2;k++){
            assert(BG_Cod1LinkAngles(pm,&pose,prior,(float)(prior*.001),limit,automatic,MASK_DEADSOLID,1,1));
            printf("P %d %d %.9g %.9g %d\n",id,k,pose.yaw,ps.leanf,probes);
            assert(ps.commandTime==1000 && ps.pm_time==70);
        }
    }
    while(ps.commandTime<1000+span){
        int step=fixed?fixed:66;
        if(1000+span-ps.commandTime<step)step=1000+span-ps.commandTime;
        pml.msec=step;pml.frametime=COD1_PP_Mul(step,.001f);
        ps.commandTime+=step;move.cmd.serverTime=ps.commandTime;
        assert(BG_Cod1LinkAngles(pm,&pose,step,pml.frametime,limit,automatic,MASK_DEADSOLID,1,1));
        assert(BG_Cod1LinkEnterMove(pm,&pml,mode));
        assert(BG_Cod1LinkStance(pm,&pml,&requested,1)>=0);
        PM_DropTimers();
        printf("S %d %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %d %.9g %d %d\n",id,ps.commandTime,pose.yaw,
            pose.height,pose.torso,pose.waist,ps.viewangles[0],ps.viewangles[1],ps.viewangles[2],
            ps.delta_angles[1],ps.leanf,ps.pm_time,ps.delta_angles[0]);
    }
}
static void controls(void) {
    cod1ProneOrientation_t pose={0,9,10,11},before=pose;
    init(100);
    probes=0;
    test=-1;
    assert(!BG_Cod1LinkAngles(pm,&pose,50,.05f,45,0,MASK_DEADSOLID,1,1));
    ps.cod1LinkMode=C1LINK_BOUND;
    ps.pm_flags=PMF_DUCKED|PMF_COD1_PRONE;
    assert(!BG_Cod1LinkAngles(pm,&pose,50,.05f,45,0,MASK_DEADSOLID,1,1));
    ps.cod1PronePitchValid=1;
    move.trace=NULL;
    assert(!BG_Cod1LinkAngles(pm,&pose,50,.05f,45,0,MASK_DEADSOLID,1,1));
    move.trace=collide;
    assert(!BG_Cod1LinkAngles(pm,NULL,50,.05f,45,0,MASK_DEADSOLID,1,1));
    ps.cod1LinkMode=C1LINK_DEAD_BOUND;
    assert(!BG_Cod1LinkAngles(pm,&pose,50,.05f,45,0,MASK_DEADSOLID,1,1));
    assert(!probes && !memcmp(&pose,&before,sizeof(pose)) && ps.viewangles[YAW]==23 && !ps.leanf);
}
int main(void){
   setvbuf(stdout,NULL,_IONBF,0);
   controls();
   #include "cases.inc"
   return 0;
}

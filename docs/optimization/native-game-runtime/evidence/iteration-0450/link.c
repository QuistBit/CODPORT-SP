#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "../iteration-0449/bg_cod1_posture_state.h"
#include "geometry.inc"
#include "bg_cod1_stance_trace.h"
#include "stance.inc"
#include "bg_cod1_speed.h"
#include "pitch.inc"
pmove_t *pm;
pml_t pml;
#include "move.inc"
static cod1ProneOrientation_t localPose;
#include "lean.inc"
#include "../iteration-0449/movement.inc"
#include "../iteration-0449/mode.inc"
#include "linkcmd.inc"
#include "../iteration-0449/linked.inc"
#include "angle.inc"
#include "imports.inc"
void QDECL Com_Error(int code,const char *fmt,...){abort();}
vec3_t vec3_origin;
static int client,playerMask,clips,phase;
static int series,indexNow,inside,callCount;
static float lift,back,ground;
static pmove_t move;
static playerState_t ps;
static vec3_t normal;
static void CM_BoxTrace(trace_t *hit,const vec3_t a,const vec3_t b,const vec3_t lo,const vec3_t hi,int model,int mask,int capsule){
    float dz=b[2]-a[2];
    float f=dz==10?lift:dz==-.25f?ground:dz<-.25f?back:1;
    assert(phase==1 && !model && capsule==1);
    phase=2;
    if(lo[0]==-8){
        for(int k=0;k<3;k++)assert(lo[k]==-8 && hi[k]==8);
        printf("D %.9g %.9g %.9g %.9g %.9g %.9g %d\n",a[0],a[1],a[2],b[0],b[1],b[2],mask);
        assert(mask==0x281c011);
        f=1;
    }else if(lo[0]==-6){
        for(int k=0;k<3;k++)assert(lo[k]==-6 && hi[k]==6);
        printf("P %.9g %.9g %.9g %.9g %.9g %.9g %d\n",a[0],a[1],a[2],b[0],b[1],b[2],mask);
        assert(mask==0x810011);
        f=1;
    }else{
        assert(lo[0]==-15 && lo[1]==-15 && lo[2]==-24 && hi[0]==15 && hi[1]==15);
        assert(a[0]==11 && b[0]==11 && a[1]==22 && b[1]==22);
        printf("T %d %d %.9g %.9g %.9g %d\n",series,indexNow,a[2]-24,b[2]-24,hi[2]+24,mask);
        assert(mask==(playerMask&~0xc000));
    }
    memset(hit,0,sizeof(*hit));
    hit->fraction=f;
    hit->startsolid=dz==-.25f && inside;
    for(int k=0;k<3;k++)hit->endpos[k]=a[k]+f*(b[k]-a[k]);
    VectorCopy(normal,hit->plane.normal);
    ++callCount;
}
static void clipped(int owner,int capsule,int mask){
    assert(owner==7 && capsule==1 && phase==2);
    assert(mask==0x281c011 || mask==0x810011 || mask==(playerMask&~0xc000));
    ++clips;phase=0;
}
static void CG_ClipMoveToEntities(const vec3_t a,const vec3_t lo,const vec3_t hi,const vec3_t b,
                                  int owner,int mask,int capsule,trace_t *hit){
    assert(client);clipped(owner,capsule,mask);
}
static void SV_ClipMoveToEntities(moveclip_t *clip){
    assert(!client);clipped(clip->passEntityNum,clip->capsule,clip->contentmask);
}
#include "server.inc"
#define VMA(i) ((void *)(args[i]))
static int dispatch(int op,trace_t *out,const vec3_t a,const vec3_t b,const vec3_t c,const vec3_t d,int skip,int mask){
    intptr_t args[]={op,(intptr_t)out,(intptr_t)a,(intptr_t)b,(intptr_t)c,(intptr_t)d,skip,mask};
    assert(!phase && op==(client?CG_CM_CAPSULETRACE:G_TRACECAPSULE));
    phase=1;
    switch(op){
    #include "dispatch.inc"
    default:abort();
    }
}
#define syscall dispatch
#include "wrappers.inc"
#undef syscall
static void beginSeries(int id,float first,float second,float fraction,int solid){
    localPose.height=9;localPose.torso=10;localPose.waist=11;
    series=id;lift=first;back=second;ground=fraction;inside=solid;
    memset(&ps,0,sizeof(ps));memset(&move,0,sizeof(move));memset(&pml,0,sizeof(pml));
    pm=&move;move.ps=&ps;move.trace=client?CG_TraceCapsule:trap_TraceCapsule;ps.clientNum=7;
    playerMask=id==4?0x203c011:COD1_PLAYER_MASK;move.tracemask=MASK_PLAYERSOLID;
    ps.stats[STAT_HEALTH]=100;ps.pm_type=PM_NORMAL;ps.groundEntityNum=8;
    VectorSet(ps.origin,11,22,57);VectorSet(ps.mins,-15,-15,-24);VectorSet(ps.maxs,15,15,48);
    VectorSet(ps.cod1LinkAngles,10.25,-20,35.5);
    ps.cod1EyeTarget=60;ps.cod1EyeHeight=60;ps.viewheight=36;
    ps.cod1ProneYaw=102;ps.cod1ProneBodyPitch=103;ps.cod1PronePitchCentre=104;
    pml.msec=50;pml.frametime=.05f;
}
static void linkedYaw(int mode,float lean,int prior,int buttons,int fixed,int yaw){
    beginSeries(0,1,1,1,0);
    int live=mode==1;
    ps.stats[STAT_HEALTH]=live?100:0;
    ps.pm_type=live?PM_NORMAL:PM_DEAD;
    ps.cod1LinkMode=Cod1LinkInputMode(0,0,ps.stats[STAT_HEALTH],1);
    assert(ps.cod1LinkMode==mode);
    ps.stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
    ps.commandTime=1050;ps.pm_time=20;
    ps.pm_flags=prior?(PMF_COD1_PRONE|PMF_DUCKED):0;
    ps.cod1PronePitchValid=prior;ps.cod1ProneYaw=ps.cod1PronePitchCentre=ps.cod1ProneBodyPitch=0;
    ps.standViewHeight=36;ps.crouchViewHeight=16;ps.deadViewHeight=-16;
    ps.cod1EyeTarget=prior?11:live?60:8;
    ps.cod1EyeHeight=prior?11:live?60:51;
    ps.viewheight=ps.cod1EyeTarget-24;
    VectorSet(ps.delta_angles,256,512,1024);
    VectorSet(ps.viewangles,12,yaw,34);
    VectorSet(ps.velocity,7,-8,9);
    ps.leanf=lean;
    move.cmd.forwardmove=80;move.cmd.rightmove=41;move.cmd.upmove=20;
    move.cmd.wbuttons=WBUTTON_COD1_STANCE|(buttons==0x1000?WBUTTON_LEANLEFT:buttons==0x4000?WBUTTON_COD1_PRONE:0);
    VectorSet(move.cmd.angles,8192,15872,0);
    int requested=BG_Cod1LinkRequest(&move.cmd);
    while(ps.commandTime<1100){
        int step=fixed?fixed:66;
        if(step>1100-ps.commandTime)step=1100-ps.commandTime;
        pml.msec=step;pml.frametime=COD1_PP_Mul(step,.001f);
        ps.commandTime+=step;move.cmd.serverTime=ps.commandTime;
        assert(BG_Cod1LinkAngles(pm,&localPose,step,pml.frametime,85,1,COD1_SUPPORT_MASK,1,1));
        assert(BG_Cod1LinkEnterMove(pm,&pml,mode));
        assert(BG_Cod1LinkStance(pm,&pml,&requested,1)>=0);
        PM_DropTimers();
        assert(!phase && callCount==clips);
    }
    printf("S %.9g %.9g %.9g %.9g %d %d %d %.9g %.9g %.9g %d %d\n",ps.viewangles[0],ps.viewangles[1],ps.viewangles[2],
        ps.leanf,ps.delta_angles[0],ps.delta_angles[1],ps.delta_angles[2],localPose.height,localPose.torso,localPose.waist,
        ps.pm_time,ps.pm_flags&(PMF_DUCKED|PMF_COD1_PRONE));
}
static void linked(int mode,float lean,int prior,int buttons,int fixed){
    linkedYaw(mode,lean,prior,buttons,fixed,23);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(client=0;client<2;client++){
        clips=callCount=0;
        linked(1,0,1,0x1000,0);
        linked(1,0,1,0x1000,8);
        linked(1,0,0,0x4000,0);
        linked(5,.8f,0,0,0);
        linked(5,.8f,0,0,8);
        const int yaws[]={-173,-95,-39,0,43,78,139,256};
        for(int s=1;s>=-1;s-=2)for(int k=0;k<8;k++)linkedYaw(5,s*.8f,0,0,0,yaws[k]);
        assert(clips==28);
        printf("PASS %d %d %d\n",client,callCount,clips);
    }
    return 0;
}

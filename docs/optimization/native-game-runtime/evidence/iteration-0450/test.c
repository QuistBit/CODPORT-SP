#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_posture_state.h"
#include "geometry.inc"
#include "bg_cod1_stance_trace.h"
#include "stance.inc"
#include "bg_cod1_speed.h"
#include "pitch.inc"
pmove_t *pm;
pml_t pml;
#include "move.inc"
static cod1ProneOrientation_t localPose;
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
    if(lo[0]==-6){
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
    assert(mask==0x810011 || mask==(playerMask&~0xc000));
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
static void step(int id,int want,int yaw,int pitch,float x,float y,float z){
    int was=!!(ps.pm_flags&PMF_COD1_PRONE);
    indexNow=id;
    VectorSet(normal,x,y,z);
    VectorSet(ps.viewangles,pitch,yaw,0);
    move.cmd.serverTime=1100+50*id;
    move.cmd.wbuttons=WBUTTON_COD1_STANCE|(want==2?WBUTTON_COD1_PRONE:0);
    move.cmd.upmove=want==1?-127:0;
    if(!BG_Cod1PronePitchActive(&ps,&move.cmd))BG_Cod1PronePitchReset(&ps);
    PM_CheckDuck(&localPose,playerMask);
    PM_Cod1PronePitchInitialise(was,playerMask);
    assert(!phase && callCount==clips && move.tracemask==MASK_PLAYERSOLID);
    assert(ps.cod1PronePitchValid==(want==2));
    printf("S %d %d %d %.9g %.9g %.9g %.9g ",series,id,(ps.pm_flags&PMF_COD1_PRONE)?1:(ps.pm_flags&PMF_DUCKED)?2:0,
        ps.origin[2]-24,ps.cod1ProneYaw,ps.cod1ProneBodyPitch,ps.cod1PronePitchCentre);
    pml.groundPlane=id!=4;VectorCopy(normal,pml.groundTrace.plane.normal);
    PM_Cod1PronePitchAdvance();
    printf("%.9g %.9g %.9g\n",ps.cod1ProneYaw,ps.cod1ProneBodyPitch,ps.cod1PronePitchCentre);
    printf("L %.9g %.9g %.9g\n",localPose.height,localPose.torso,localPose.waist);

}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(client=0;client<2;client++){
        clips=callCount=0;
        #include "cases.inc"
        assert(clips==60);
        beginSeries(0,1,1,1,0);
        move.cmd.wbuttons=WBUTTON_COD1_STANCE|WBUTTON_COD1_PRONE;
        ps.stats[STAT_COD1_MODE]=4<<COD1_STANCE_PERMISSION_SHIFT;
        PM_CheckDuck(&localPose,playerMask);
        assert(!(ps.pm_flags&PMF_COD1_PRONE) && !(move.cmd.wbuttons&WBUTTON_COD1_PRONE));
        assert(ps.eventSequence==1 && ps.events[0]==EV_COD1_STANCE_STAND);
        assert(callCount==60 && localPose.height==9 && localPose.torso==10 && localPose.waist==11);
        printf("PASS %d %d %d\n",client,callCount,clips);
    }
    return 0;
}

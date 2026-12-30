#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_posture_state.h"
#include "bg_cod1_stance_move.h"
#include "bg_cod1_speed.h"
#include "bg_cod1_prone_pitch.h"
pmove_t *pm;
pml_t pml;
#include "move.inc"
#include "geometry.inc"
static cod1ProneOrientation_t localPose;
static void box(trace_t *hit,const vec3_t a,const vec3_t lo,const vec3_t hi,const vec3_t b,int owner,int mask) {
    assert(!owner && mask==MASK_DEADSOLID);
    for(int k=0;k<3;k++)assert(lo[k]==-6 && hi[k]==6);
    printf("B %.9g %.9g %.9g %.9g %.9g %.9g\n",a[0],a[1],a[2],b[0],b[1],b[2]);
    memset(hit,0,sizeof(*hit));
    hit->fraction=1;
    VectorCopy(b,hit->endpos);
}
void transfer(playerState_t *ps);
void summary(void);
static int series,indexNow,inside,callCount;
static float lift,back,ground;
static pmove_t move;
static playerState_t ps;
static vec3_t normal;
static void collide(trace_t *hit,const vec3_t a,const vec3_t lo,const vec3_t hi,const vec3_t b,int owner,int mask) {
    float dz=b[2]-a[2];
    float f=dz==10?lift:dz==-.25f?ground:dz<-.25f?back:1;
    assert(!owner && mask==MASK_PLAYERSOLID);
    assert(lo[0]==-15 && lo[1]==-15 && lo[2]==-24 && hi[0]==15 && hi[1]==15);
    assert(a[0]==11 && b[0]==11 && a[1]==22 && b[1]==22);
    printf("T %d %d %.9g %.9g %.9g\n",series,indexNow,a[2]-24,b[2]-24,hi[2]+24);
    memset(hit,0,sizeof(*hit));
    hit->fraction=f;
    hit->startsolid=dz==-.25f && inside;
    for(int k=0;k<3;k++)hit->endpos[k]=a[k]+f*(b[k]-a[k]);
    VectorCopy(normal,hit->plane.normal);
    ++callCount;
}
static void beginSeries(int id,float first,float second,float fraction,int solid){
    localPose.height=9;localPose.torso=10;localPose.waist=11;
    series=id;lift=first;back=second;ground=fraction;inside=solid;
    memset(&ps,0,sizeof(ps));memset(&move,0,sizeof(move));memset(&pml,0,sizeof(pml));
    pm=&move;move.ps=&ps;move.trace=collide;move.tracemask=MASK_PLAYERSOLID;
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
    /* Additional E0450 component, supplied player box callback.
     * The candidate's actual PM_CheckDuck still has only the capsule. */
    if(want==2 && !was){
        pmove_t contact={0};
        contact.ps=&ps;contact.trace=box;
        assert(C1PT_Ground(&contact,&localPose,ps.viewangles[YAW],MASK_DEADSOLID));
    }
    PM_CheckDuck();
    PM_Cod1PronePitchInitialise(was);
    assert(ps.cod1PronePitchValid==(want==2));
    printf("S %d %d %d %.9g %.9g %.9g %.9g ",series,id,(ps.pm_flags&PMF_COD1_PRONE)?1:(ps.pm_flags&PMF_DUCKED)?2:0,
        ps.origin[2]-24,ps.cod1ProneYaw,ps.cod1ProneBodyPitch,ps.cod1PronePitchCentre);
    pml.groundPlane=id!=4;VectorCopy(normal,pml.groundTrace.plane.normal);
    PM_Cod1PronePitchAdvance();
    printf("%.9g %.9g %.9g\n",ps.cod1ProneYaw,ps.cod1ProneBodyPitch,ps.cod1PronePitchCentre);
    printf("L %.9g %.9g %.9g\n",localPose.height,localPose.torso,localPose.waist);
    transfer(&ps);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    #include "cases.inc"
    /* A record predating body angles needs fresh support, not another lift. */
    indexNow=5;
    ps.cod1PronePitchValid=0;
    int before=callCount;
    float z=ps.origin[2];
    PM_Cod1PronePitchInitialise(1);
    assert(callCount==before+1 && ps.origin[2]==z && ps.cod1PronePitchValid);
    summary();
    return 0;
}

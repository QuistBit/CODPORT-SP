#include "fixture.inc"
#include "bg_cod1_link_dispatch.h"

static int id,seen,stop,predicting;
static playerState_t replacement;
static int observer(pmove_t *m,const pml_t *slice,int requested){
    ++seen;
    assert(m==&move && m->ps==&ps && slice==&pml && !pml.walking && !pml.groundPlane);
    assert(ps.groundEntityNum==ENTITYNUM_NONE && ps.commandTime==m->cmd.serverTime);
    assert(m->numtouch==0 && ps.legsTimer==203 && ps.torsoTimer==97);
    if(!predicting)assert(ps.origin[0]==11 && ps.origin[1]==22 && ps.origin[2]==57);
    assert(ps.velocity[0]==7 && ps.velocity[1]==-8 && ps.velocity[2]==9);
    if(predicting){
        printf("M %d %.9g %.9g %d\n",pml.msec,ps.cod1ProneYaw,ps.leanf,callCount);
        return 1;
    }
    if(stop){
        if(stop==2)m->ps=&replacement;
        if(stop==3)ps.commandTime--;
        if(stop==4)ps.cod1LinkMode=C1LINK_FREE;
        if(stop==5)m->pmove_msec=0;
        if(stop==6)m->pmove_fixed=0;
        return stop!=1;
    }
    int flags=((ps.pm_flags&PMF_COD1_PRONE)?1:(ps.pm_flags&PMF_DUCKED)?2:0)|
        ((ps.pm_flags&PMF_JUMP_HELD)?8:0)|((ps.pm_flags&PMF_BACKWARDS_RUN)?64:0)|
        ((ps.pm_flags&PMF_IGNORE_INPUT)?0x4000:0)|((ps.pm_flags&PMF_TIME_LOAD)?0x10000:0)|
        ((ps.pm_flags&PMF_TIME_KNOCKBACK)?0x200:0);
    int evt=0;
    if(ps.eventSequence){
        int current=ps.events[(ps.eventSequence-1)&(MAX_EVENTS-1)];
        assert(current==EV_COD1_STANCE_STAND || current==EV_COD1_STANCE_CROUCH);
        evt=current==EV_COD1_STANCE_STAND?140:141;
    }
    int buttons=(requested==2?0x4000:requested?0x8000:0)|((m->cmd.wbuttons&WBUTTON_LEANLEFT)?0x1000:0);
    printf("R %d %d %d %.9g %d %d %u %u %u %d %d %.9g %d %d %d %.9g %d %d %.9g %.9g %.9g %.9g\n",
        id,ps.commandTime,pml.msec,pml.frametime,flags,ps.pm_time,(unsigned)(byte)m->cmd.forwardmove,(unsigned)(byte)m->cmd.rightmove,
        (unsigned)(byte)m->cmd.upmove,buttons,ps.viewheight+24,ps.cod1EyeHeight,ps.cod1EyeStart,ps.cod1EyeTarget,ps.cod1EyeDown,
        m->maxs[2]+24,ps.eventSequence,evt,ps.leanf,ps.viewangles[0],ps.viewangles[1],ps.viewangles[2]);
    return 1;
}
static cod1LinkProfile_t profile={&localPose,85,1,1,1,1,observer};
static void init(int mode,int flags,int buttons,int span,int fixed,int timer,int forward,int right,int up){
    beginSeries(0,1,1,1,0);
    seen=callCount=clips=phase=0;
    int live=mode==1;
    ps.stats[STAT_HEALTH]=live?100:0;
    ps.pm_type=live?PM_NORMAL:PM_DEAD;
    ps.cod1LinkMode=Cod1LinkInputMode(0,0,ps.stats[STAT_HEALTH],1);
    assert(ps.cod1LinkMode==mode);
    ps.stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
    ps.commandTime=1050;ps.pm_time=timer;
    ps.legsTimer=203;ps.torsoTimer=97;
    ps.pm_flags=(flags&1?PMF_COD1_PRONE|PMF_DUCKED:flags&2?PMF_DUCKED:0)|
        (flags&8?PMF_JUMP_HELD:0)|(flags&0x4000?PMF_IGNORE_INPUT:0)|
        (flags&0x10000?PMF_TIME_LOAD:0)|(flags&0x200?PMF_TIME_KNOCKBACK:0);
    ps.cod1PronePitchValid=flags&1;
    ps.cod1ProneYaw=ps.cod1PronePitchCentre=ps.cod1ProneBodyPitch=0;
    ps.standViewHeight=36;ps.crouchViewHeight=16;ps.deadViewHeight=-16;
    ps.cod1EyeTarget=flags&1?11:flags&2?40:60;
    ps.cod1EyeHeight=live?(float)ps.cod1EyeTarget:51;
    ps.viewheight=(live?ps.cod1EyeTarget:8)-24;
    VectorSet(ps.delta_angles,256,512,1024);
    VectorSet(ps.viewangles,12,23,34);
    VectorSet(ps.velocity,7,-8,9);
    move.numtouch=3;move.pmove_fixed=!!fixed;move.pmove_msec=fixed;
    move.cmd.serverTime=1050+span;
    move.cmd.forwardmove=forward;move.cmd.rightmove=right;
    move.cmd.upmove=buttons&0x8000?-127:buttons&0x4000?0:up;
    move.cmd.wbuttons=WBUTTON_COD1_STANCE|(buttons&0x1000?WBUTTON_LEANLEFT:0)|(buttons&0x4000?WBUTTON_COD1_PRONE:0);
    VectorSet(move.cmd.angles,8192,15872,0);
}
static void sample(int index,int mode,int flags,int buttons,int span,int fixed,int timer,int forward,int right,int up,int eye){
    id=index;
    init(mode,flags,buttons,span,fixed,timer,forward,right,up);
    if(mode==5)ps.cod1EyeHeight=(float)eye;
    assert(PM_Cod1LinkCommand(pm,&profile)==C1LC_OK);
    assert(!phase && callCount==clips);
    printf("F %d %d %d %d\n",id,seen,callCount,ps.commandTime);
}
static void controls(void){
    for(stop=1;stop<=6;stop++){
        init(1,0,0x4000,50,8,20,0,0,0);
        assert(PM_Cod1LinkCommand(pm,&profile)==C1LC_INTERRUPTED && seen==1 && ps.eventSequence==1);
    }
    stop=0;
    init(1,0,0,50,8,20,0,0,0);
    cod1LinkProfile_t invalid=profile;
    invalid.adjacent=NULL;
    assert(PM_Cod1LinkCommand(pm,&invalid)==C1LC_UNAVAILABLE && !seen);
    move.pmove_msec=0;
    assert(PM_Cod1LinkCommand(pm,&profile)==C1LC_UNAVAILABLE && !seen);
    move.pmove_msec=8;
    ps.cod1LinkMode=C1LINK_FREE;
    assert(PM_Cod1LinkCommand(pm,&profile)==C1LC_UNAVAILABLE && !seen && ps.commandTime==1050);
}
static usercmd_t slots[3];
static int reads;
static qboolean trap_GetUserCmd(int n,usercmd_t *out){
    assert(n==++reads && n>=1 && n<=2);
    *out=slots[n];
    return qtrue;
}
#include "read.inc"
static void observedPre(pmove_t *active){
    assert(active->ps==&ps && ps.commandTime==1000 && ps.pm_time==20 && !seen);
    assert(active->numtouch==3 && ps.eventSequence==0);
    printf("A %d %.9g %.9g %d\n",pml.msec,ps.cod1ProneYaw,ps.leanf,callCount);
}
static int replay(int fixed,int priorMsec,int body){
    usercmd_t previousRawCmd={0},latestCmd;
    qboolean previousRawValid=qfalse;
    struct { int integer; } pmove_msec={8};
    float priorSeconds=(float)(priorMsec*.001);
    client=1;predicting=1;reads=0;
    init(1,1,0x1000,20,fixed?8:0,20,80,41,20);
    ps.commandTime=1000;ps.cod1ProneYaw=(float)body;
    VectorSet(ps.origin,15,25,59);
    localPose.height=localPose.torso=localPose.waist=0;
    profile.yawCap=45;profile.softEdge=0;
    pml.msec=priorMsec;pml.frametime=priorSeconds;
    move.cmd.angles[1]=48640;
    slots[1]=slots[2]=move.cmd;
    slots[1].serverTime=1001;slots[2].serverTime=1020;
    latestCmd=slots[2];
    #define cg_pmove move
    for(int cmdNum=1;cmdNum<=2;cmdNum++){
        #include "filter.inc"
        if(cg_pmove.pmove_fixed){
            #include "round.inc"
        }
        assert(cg_pmove.oldcmd.serverTime==1001 && cg_pmove.oldcmd.angles[1]==48640);
        if(PM_Cod1LinkCommand(&cg_pmove,&profile)!=C1LC_OK)return 0;
    }
    #undef cg_pmove
    assert(reads==2 && clips==callCount && !phase);
    printf("Q %d %d %.9g %.9g %.9g %.9g\n",seen,ps.commandTime,ps.viewangles[0],ps.viewangles[1],ps.viewangles[2],ps.leanf);
    return 1;
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(client=0;client<2;client++){
        #include "cases.inc"
        controls();
        printf("PASS %d\n",client);
    }
    assert(replay(0,37,0));
    assert(replay(1,37,0));
    assert(replay(1,0,0));
    assert(replay(1,8,0));
    assert(replay(1,37,25));
    return 0;
}

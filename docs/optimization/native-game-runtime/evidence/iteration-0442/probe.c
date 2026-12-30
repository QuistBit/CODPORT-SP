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
static void one(int id,int health,int linked,int time,int pitch,int keys,int denied,int fixed,int air) {
    int mode=Cod1LinkInputMode(0,0,health,linked),ticks=0;
    init(health);
    if(air)ps.groundEntityNum=ENTITYNUM_NONE;
    VectorSet(move.cmd.angles,pitch,48640,0);
    if(keys&1)move.cmd.wbuttons|=WBUTTON_LEANLEFT;
    if(keys&2)move.cmd.wbuttons|=WBUTTON_LEANRIGHT;
    if(denied&4) {
        ps.pm_flags|=PMF_IGNORE_INPUT;
        move.cmd.forwardmove=move.cmd.rightmove=move.cmd.upmove=0;
    }
    while(ps.commandTime<time) {
        int step=fixed?fixed:66;
        if(time-ps.commandTime<step)step=time-ps.commandTime;
        pml.msec=step;ps.commandTime+=step;++ticks;
        PM_UpdateViewAngles(&ps,&move.cmd,collide);
        if(!BG_Cod1LinkBound(mode)) {
            assert(!BG_Cod1LinkLean(pm,mode,step,1,1));
            assert(!BG_Cod1LinkEnterMove(pm,&pml,mode));
            if(ps.pm_type>=PM_DEAD)move.cmd.forwardmove=move.cmd.rightmove=move.cmd.upmove=0;
            break;
        }
        assert(BG_Cod1LinkLean(pm,mode,step,!(denied&1),!(denied&2)));
        pml.walking=pml.groundPlane=qtrue;
        assert(BG_Cod1LinkEnterMove(pm,&pml,mode));
        assert(!pml.walking && !pml.groundPlane);
        PM_DropTimers();
    }
    assert(ps.origin[0]==11 && ps.origin[1]==22 && ps.origin[2]==33);
    assert(ps.velocity[0]==7 && ps.velocity[1]==-8 && ps.velocity[2]==9);
    printf("%d %d %d %d %d %d %d %d %d %.9g %.9g %.9g %.9g %u %u %u\n",
        id,mode,ticks,ps.commandTime,ps.pm_time,ps.groundEntityNum==ENTITYNUM_NONE?-1:ps.groundEntityNum,
        move.cmd.forwardmove,move.cmd.rightmove,move.cmd.upmove,ps.leanf,
        ps.viewangles[0],ps.viewangles[1],ps.viewangles[2],
        (unsigned)ps.delta_angles[0],(unsigned)ps.delta_angles[1],(unsigned)ps.delta_angles[2]);
}
int main(void) {
    int j;
    assert(Cod1LinkInputMode(1,1,100,1)==2 && Cod1LinkInputMode(1,0,100,1)==2);
    assert(Cod1LinkInputMode(0,1,100,1)==3);
    #include "cases.inc"
    assert(!traces);
    for(j=0;j<2;j++) {
        init(j?0:100);ps.leanf=.5f;move.cmd.wbuttons|=WBUTTON_LEANRIGHT;
        assert(BG_Cod1LinkLean(pm,j?C1LINK_DEAD_BOUND:C1LINK_BOUND,50,1,1));
        printf("edge %d %.9g %d\n",j,ps.leanf,traces);
    }
    assert(traces==1);
    {
        const float samples[]={0,.015625f,.25f,.5f,.75f,1};
        int k;
        for(k=0;k<6;k++)for(j=0;j<2;j++) {
            fraction=samples[k];
            init(0);ps.leanf=j?.5f:-.5f;
            assert(BG_Cod1LinkLean(pm,C1LINK_DEAD_BOUND,50,1,1));
            printf("clip %.9g %.9g %.9g\n",fraction,j?.5:-.5,ps.leanf);
        }
        assert(traces==13);
    }
    {
        int prior[6]={37,37,37,37,0,8};
        for(j=0;j<6;j++) {
            int k,mode=j==1 || j==3?C1LINK_DEAD_BOUND:C1LINK_BOUND;
            init(mode==C1LINK_BOUND?100:0);
            move.cmd.wbuttons|=WBUTTON_LEANLEFT;
            for(k=0;k<(j<2?1:5);k++)
                assert(BG_Cod1LinkLean(pm,mode,j<2?20:k<2?prior[j]:8,1,1));
            printf("timed %d %.9g\n",j,ps.leanf);
        }
    }
    init(100);ps.groundEntityNum=ENTITYNUM_NONE;move.cmd.wbuttons|=WBUTTON_LEANRIGHT;
    pml.msec=50;
    PM_UpdateLean(&ps,&move.cmd,pm);
    assert(!ps.leanf);
    printf("baseline %.9g\n",ps.leanf);
    return 0;
}

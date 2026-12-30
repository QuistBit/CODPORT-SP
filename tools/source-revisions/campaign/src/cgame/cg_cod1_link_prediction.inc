/* The source is the snapshot chosen by CG_PredictPlayerState. GAME
 * validates the entity, generation and tag. None of those are in PS. */
#include <stdint.h>
extern int PM_Cod1BoundMode(int mode);
extern int PM_Cod1PredictBound(pmove_t *,int (*)(void *),void *,int);

typedef struct {
    const snapshot_t *frame;
    int time,command,client,mode;
} cgCod1LinkRead_t;

static int CG_Cod1LinkCurrent(void *context){
    const cgCod1LinkRead_t *r=context;
    const snapshot_t *s=r->frame;
    return s && (s==cg.snap || s==cg.nextSnap) &&
        s->serverTime==r->time && s->ps.commandTime==r->command &&
        s->ps.clientNum==r->client && s->ps.cod1LinkMode==r->mode &&
        cg_pmove.ps==&cg.predictedPlayerState && cg_pmove.ps->clientNum==r->client &&
        cg_pmove.ps->cod1LinkMode==r->mode;
}

/* E0457, already selected A and B. Use one wrap and the native order of
 * operations. Only these values interpolate, the command owner stays B. */
static float CG_Cod1LinkLerp(float a,float b,float fraction){
    return (float)((double)a+((double)b-a)*fraction);
}
static float CG_Cod1LinkTurn(float a,float b,float fraction){
    if((double)b-a>180)b-=360;
    if((double)b-a< -180)b+=360;
    return CG_Cod1LinkLerp(a,b,fraction);
}
static int CG_Cod1LinkBegin(cgCod1LinkRead_t *r,const snapshot_t *frame){
    playerState_t *ps=&cg.predictedPlayerState;
    const playerState_t *a=&cg.snap->ps;
    int i,cycle;
    float f;
    double step;
    if(!cgs.cod1MapEntities || cgs.gametype!=GT_SINGLE_PLAYER || ps->aiChar ||
       !PM_Cod1BoundMode(ps->cod1LinkMode))return 1;
    r->frame=frame;r->time=frame->serverTime;r->command=ps->commandTime;
    r->client=ps->clientNum;r->mode=ps->cod1LinkMode;
    if(!CG_Cod1LinkCurrent(r))return 0;
    /* Parent motion between samples is not prediction drift. */
    VectorClear(cg.predictedError);
    cg.predictedErrorTime=0;
    if(frame==cg.snap || frame->serverTime<=cg.snap->serverTime)return 1;
    f=(float)((int64_t)cg.time-cg.snap->serverTime)/
      (float)((int64_t)frame->serverTime-cg.snap->serverTime);
    cycle=ps->bobCycle;
    if(cycle<a->bobCycle)cycle+=256;
    step=(double)(cycle-a->bobCycle)*f;
    if(!isfinite(step) || step>2147483391.0 || step< -2147483648.0)return 0;
    ps->bobCycle=a->bobCycle+(int)step;
    for(i=0;i<3;i++){
        ps->origin[i]=CG_Cod1LinkLerp(a->origin[i],ps->origin[i],f);
        ps->velocity[i]=CG_Cod1LinkLerp(a->velocity[i],ps->velocity[i],f);
        ps->viewangles[i]=CG_Cod1LinkTurn(a->viewangles[i],ps->viewangles[i],f);
        ps->cod1LinkAngles[i]=CG_Cod1LinkTurn(a->cod1LinkAngles[i],ps->cod1LinkAngles[i],f);
    }
    return 1;
}

static int CG_Cod1LinkStep(cgCod1LinkRead_t *r,int preAngles){
    int result=PM_Cod1PredictBound(&cg_pmove,CG_Cod1LinkCurrent,r,preAngles);
    if(!result)return 1;
    if(cg_showmiss.integer)
        CG_Printf("Bound prediction refused mode=%d pre=%d cmd=%d result=%d\n",
                  r->mode,preAngles,cg_pmove.cmd.serverTime,result);
    /* Never publish a partial command or replay it as free movement. */
    if(CG_Cod1LinkCurrent(r)){
        cg.predictedPlayerState=r->frame->ps;
        CG_Cod1LinkBegin(r,r->frame);
    }else{
        cg.predictedPlayerState=cg.snap->ps;
    }
    return 0;
}

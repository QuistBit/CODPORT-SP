#include <assert.h>
#include "cg_local.h"
#include "cg_cod1_link_view.h"
static cg_t cg455;
#define cg cg455
vmCvar_t cg_showmiss;
void QDECL CG_Printf(const char *msg,...){abort();}
static c1lvHistory_t history;
static int selected;
static unsigned inherited,incoming;
static void consume455(void){
    assert(!selected && cg.physicsTime==cg.nextSnap->serverTime);
    assert(!memcmp(&cg.predictedPlayerState,&cg.nextSnap->ps,sizeof(playerState_t)));
    selected=1;inherited=incoming;
    int code=C1LV_Pair(&cg.predictedPlayerState,&cg.snap->ps,cg.snap->serverTime,cg.physicsTime,cg.time);
    assert(code==(cg.nextSnap->ps.cod1LinkMode==1||cg.nextSnap->ps.cod1LinkMode==5));
}
#include "read.inc"
static pmove_t cg_pmove;
static int moves;
static void boundary455(void){
    assert(!moves && cg_pmove.cmd.serverTime==1020 && cg_pmove.oldcmd.serverTime==1001);
    cg.predictedPlayerState.commandTime=cg_pmove.cmd.serverTime;
    ++moves;
}
static void predict455(void){
    usercmd_t previousRawCmd;
    qboolean previousRawValid=qfalse;
    usercmd_t oldestCmd,latestCmd;
    int current,cmdNum;
    playerState_t oldPlayerState;
#include "predict.inc"
    assert(selected && latestCmd.serverTime==1020);
    assert(CMD_BACKUP==64);
#include "loop.inc"
    assert(oldPlayerState.clientNum==cg.predictedPlayerState.clientNum);
}
void ready455(int latest);
playerState_t *pair455(const playerState_t *a,const playerState_t *b,int ta,int draw,unsigned flags,int latest,int reset){
    if(reset){
        memset(&cg,0,sizeof(cg));memset(&history,0,sizeof(history));inherited=0;
        cg.snap=cg.activeSnapshots;cg.nextSnap=cg.activeSnapshots+1;
    }
    cg.snap->ps=*a;cg.snap->serverTime=ta;
    cg.nextSnap->ps=*b;cg.nextSnap->serverTime=1050;
    cg.time=draw;
    cg.snap->ps.commandTime=1000;cg.nextSnap->ps.commandTime=1000;
    moves=0;incoming=flags;selected=0;
    ready455(latest);
    predict455();
    assert(latest==selected && cg.validPPS && moves==latest);
    return &cg.predictedPlayerState;
}
void send455(void *,const float *);
static int calls;
static float before;
static void feedback455(void *context,const float *a){
    assert(!calls++ && cg.predictedPlayerState.viewangles[2]==before);
    for(int i=0;i<3;i++)assert(a[i]==cg.predictedPlayerState.viewangles[i]-
        (float)cg.predictedPlayerState.delta_angles[i]*(360.0f/65536.0f));
    send455(context,a);
}
int view455(c1lvHistory_t *out,void *engine){
    playerState_t *ps=&cg.predictedPlayerState;
    before=ps->viewangles[2];calls=0;
    int sent=C1LV_View(&history,ps,inherited,feedback455,engine);
    assert(sent==calls && sent==(ps->cod1LinkMode==1 && !(inherited&0x2c000)));
#include "render.inc"
    assert(!memcmp(cg.refdefViewAngles,ps->viewangles,12));
    assert(!memcmp(cg.refdef.vieworg,ps->origin,12));
    *out=history;
    return sent;
}

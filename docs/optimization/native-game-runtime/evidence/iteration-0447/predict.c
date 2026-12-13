#define CGAMEDLL 1
#include <assert.h>
#include "cg_local.h"
cg_t cg;
centity_t cg_entities[MAX_GENTITIES];
vmCvar_t cg_showmiss;
void QDECL CG_Printf(const char *fmt,...){abort();}
int route(int *args);
static int syscall(int kind,...){
    int args[4]={kind};
    va_list ap;
    va_start(ap,kind);
    args[1]=(int)va_arg(ap,const char *);
    if(kind==CG_CVAR_SET)args[2]=(int)va_arg(ap,const char *);
    else {args[2]=(int)va_arg(ap,char *);args[3]=va_arg(ap,int);}
    va_end(ap);
    return route(args);
}
#include "traps.inc"
#define CG_Cod1BrassEvent(a,b,c) ((void)0)
#define CG_Cod1BrassCorrectionEvent(a,b,c,d) ((void)0)
#include "events.inc"
void deliver(playerState_t *ps,playerState_t *ops) {
    CG_CheckPlayerstateEvents(ps,ops);
}
void reconcile(playerState_t *ps) {
    CG_CheckChangedPredictableEvents(ps);
}
void remote(void){
    cg_entities[1].currentState.event=EV_COD1_STANCE_PRONE;
    CG_EntityEvent(&cg_entities[1],cg_entities[1].lerpOrigin);
}

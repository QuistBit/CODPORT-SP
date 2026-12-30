/* Proposed common operations for an already resolved, linked player.
 * The caller owns mode selection and permission decoding. This module
 * neither derives link state from pm_type nor grants a physical frame. */
#ifndef BG_COD1_LINK_COMMAND_H
#define BG_COD1_LINK_COMMAND_H
#include "bg_cod1_lean.h"

static int BG_Cod1LinkBound(int mode) {
    return mode==C1LINK_BOUND || mode==C1LINK_DEAD_BOUND;
}

/* Called at the angle operation with the effective duration of that
 * operation. Ground contact is not a prerequisite for a live link. */
static int BG_Cod1LinkLean(pmove_t *move,int mode,int msec,int allowLeft,int allowRight) {
    playerState_t *ps;
    int direction=0;
    float lean;
    if(!BG_Cod1LinkBound(mode) || !move || !(ps=move->ps) || msec<0)return 0;
    if(mode==C1LINK_BOUND && !(ps->pm_flags&PMF_IGNORE_INPUT)) {
        if(allowLeft && (move->cmd.wbuttons&WBUTTON_LEANLEFT))--direction;
        if(allowRight && (move->cmd.wbuttons&WBUTTON_LEANRIGHT))++direction;
    }
    lean=COD1_LeanStep(ps->leanf,direction,BG_Cod1LeanLimit(ps),msec);
    if(lean && mode==C1LINK_DEAD_BOUND) {
        vec3_t start,end,mins={-8,-8,-8},maxs={8,8,8};
        trace_t trace;
        if(!move->trace)return 0;
        VectorCopy(ps->origin,start);
        start[2]+=BG_Cod1LeanEyeHeight(ps);
        VectorCopy(start,end);
        COD1_LeanOffset(end,ps->viewangles[YAW],lean<0?-1:1,16,20);
        move->trace(&trace,start,mins,maxs,end,ps->clientNum,MASK_PLAYERSOLID);
        /* Both x86 modules keep sqrt in the FPU through the subtraction.
         * Rounding the root to float first changes the result at .25. */
        if(!(trace.fraction>=0 && trace.fraction<=1))return 0;
        {
            double limit=1.0-sqrt(1.0-(double)trace.fraction);
            if(fabs((double)lean)>limit)lean=(float)(lean<0?-limit:limit);
        }
    }
    ps->leanf=lean;
    return 1;
}

/* At movement dispatch, after directional flags. The shared caller still
 * owes posture, bounds, timer and adjacent updates in their original order. */
static int BG_Cod1LinkEnterMove(pmove_t *move,pml_t *local,int mode) {
    if(!BG_Cod1LinkBound(mode) || !move || !move->ps || !local)return 0;
    if(mode==C1LINK_DEAD_BOUND)
        move->cmd.forwardmove=move->cmd.rightmove=move->cmd.upmove=0;
    move->ps->groundEntityNum=ENTITYNUM_NONE;
    local->walking=local->groundPlane=qfalse;
    return 1;
}
#endif

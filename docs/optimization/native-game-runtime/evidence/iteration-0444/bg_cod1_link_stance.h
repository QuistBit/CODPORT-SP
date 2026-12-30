/* Separate shared movement proposal. Consume an authoritative mode in PS.
 * The caller dispatches the returned correction, owns angle and timer order
 * and must handle DROP or unavailable input without ordinary movement. */
#ifndef BG_COD1_LINK_STANCE_H
#define BG_COD1_LINK_STANCE_H
#include "bg_cod1_link_cmd.h"
#include "bg_cod1_posture_state.h"

typedef enum {
    C1LS_UNAVAILABLE=-2, C1LS_DROP=-1, C1LS_OK=0,
    C1LS_STAND, C1LS_CROUCH
} cod1LinkStanceResult_t;

/* The linked branch only considers stand and crouch. No world fit test.
 * Keep event identity distinct from RTCW event numbers. */
static cod1LinkStanceResult_t BG_Cod1LinkChoice(int old,int want,unsigned denied) {
    denied&=3u;
    if(denied==3u)return C1LS_DROP;
    if(want==2) {
        if((old==0 && !(denied&1u)) || (denied&2u))return C1LS_STAND;
        return C1LS_CROUCH;
    }
    if(!want && (denied&1u))return C1LS_CROUCH;
    if(want && (denied&2u))return C1LS_STAND;
    return C1LS_OK;
}

/* Capture once at command entry. RTCW packs crouch into upmove, an axis
 * cleared by ignore-input and death. CoD stores the request separately. */
static int BG_Cod1LinkRequest(const usercmd_t *cmd) {
    return (cmd->wbuttons&WBUTTON_COD1_PRONE)?2:(cmd->upmove<0);
}

/* The collision top is chosen BEFORE advancing the eye state. The exact
 * halfway point is still high. Compare elapsed time, not curve percent. */
static int BG_Cod1LinkProneTop(const cod1PostureState_t *eye,const cod1PostureInput_t *in) {
    if(eye->height==11)return 30;
    if(eye->start && in->now-eye->start>CP_Duration(eye,in)/2)return 30;
    return 50;
}

/* Requires original standing bounds in PS, expressed relative to port
 * origin, and the stock eye-height profile. The RTCW spawn defaults must
 * be reconciled by the producer before this can be enabled. */
static cod1LinkStanceResult_t BG_Cod1LinkStance(pmove_t *m,const pml_t *local,int *requested,int wide) {
    playerState_t *ps;
    cod1LinkStanceResult_t result=C1LS_OK;
    cod1PostureState_t eye;
    cod1PostureInput_t in;
    int live,held,old,next,feet,top=50;
    if(!requested || *requested<0 || *requested>2)return C1LS_UNAVAILABLE;
    if(!m || !local || !(ps=m->ps) || !BG_Cod1LinkBound(ps->cod1LinkMode) ||
       !(m->cmd.wbuttons&WBUTTON_COD1_STANCE))return C1LS_UNAVAILABLE;
    live=ps->cod1LinkMode==C1LINK_BOUND;
    held=(ps->pm_flags&PMF_IGNORE_INPUT)!=0;
    feet=(int)ps->mins[2];
    old=(ps->pm_flags&PMF_COD1_PRONE)?2:((ps->pm_flags&PMF_DUCKED)?1:0);
    next=old;
    if(live && !held) {
        next=*requested;
        result=BG_Cod1LinkChoice(old,next,(unsigned)ps->stats[STAT_COD1_MODE]>>COD1_STANCE_PERMISSION_SHIFT);
        if(result==C1LS_DROP)return result;
        if(result!=C1LS_OK)next=result==C1LS_CROUCH;
    }
    if(live && (ps->standViewHeight!=feet+60 || ps->crouchViewHeight!=feet+40))
        return C1LS_UNAVAILABLE;
    eye.desired=live?(next==2?11:(next?40:60)):((int)ps->deadViewHeight-feet);
    eye.height=ps->cod1EyeHeight;
    eye.start=ps->cod1EyeStart;eye.target=ps->cod1EyeTarget;
    eye.down=ps->cod1EyeDown;eye.offset=0;
    in.now=m->cmd.serverTime;in.flags=0;in.frametime=local->frametime;
    in.prone_time=in.rise_time=400;
    if(live && next==2)top=BG_Cod1LinkProneTop(&eye,&in);
    if(!COD1_PostureTickPrecision(&eye,&in,wide))return C1LS_UNAVAILABLE;
    if(result!=C1LS_OK) {
        *requested=next;
        m->cmd.wbuttons&=~WBUTTON_COD1_PRONE;
        if(next)m->cmd.upmove=-127;
        else if(m->cmd.upmove<0)m->cmd.upmove=0;
    }
    if(live && !held) {
        ps->pm_flags&=~(PMF_COD1_PRONE|PMF_DUCKED);
        if(next)ps->pm_flags|=PMF_DUCKED;
    }
    VectorCopy(ps->mins,m->mins);
    VectorCopy(ps->maxs,m->maxs);
    if(live && next)m->maxs[2]=(float)(feet+top);
    ps->viewheight=feet+eye.desired;
    ps->cod1EyeHeight=eye.height;ps->cod1EyeStart=eye.start;
    ps->cod1EyeTarget=eye.target;ps->cod1EyeDown=eye.down;
    return result;
}
#endif

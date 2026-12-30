/* Isolated composition for resolved player links. The caller must own
 * pm, the module's pml and the pose through the whole synchronous call.
 * No ordinary fallback or replay is valid after a refused slice. */
#ifndef BG_COD1_LINK_DISPATCH_H
#define BG_COD1_LINK_DISPATCH_H
enum { C1LC_OK=0, C1LC_UNAVAILABLE=-1, C1LC_DROP=-2, C1LC_INTERRUPTED=-3 };
typedef struct {
    cod1ProneOrientation_t *pose;
    int yawCap,softEdge,wide,allowLeft,allowRight;
    int (*adjacent)(pmove_t *,const pml_t *,int requested);
} cod1LinkProfile_t;

/* Prediction may inspect a command before its predecessor or time
 * checks. The module supplies both saved durations from the last slice.
 * Do not reset pml or start a new movement interval here. */
static int PM_Cod1LinkPreAngles(pmove_t *m,const cod1LinkProfile_t *profile,
                                int priorMsec,float priorSeconds){
    if(!profile || !profile->pose || !m || !m->trace)return 0;
    return BG_Cod1LinkAngles(m,profile->pose,priorMsec,priorSeconds,
        profile->yawCap,profile->softEdge,COD1_SUPPORT_MASK,profile->allowLeft,profile->allowRight);
}

#include "timer.inc"
static int PM_Cod1LinkSlice(pmove_t *pmove,const cod1LinkProfile_t *profile,int mode,int *request){
    playerState_t *owner=pmove->ps;
    const int end=pmove->cmd.serverTime;
    const int fixed=pmove->pmove_fixed;
    const int quantum=fixed?pmove->pmove_msec:0;
    const int isDummy=0;
    cod1LinkStanceResult_t status;
    /* A negative port upmove carries crouch. Only a physical vertical
     * command participates in jump and directional processing. */
    if(pmove->cmd.upmove<0)pmove->cmd.upmove=0;
    #include "held.inc"
    #include "motion.inc"
    if(!BG_Cod1LinkAngles(pmove,profile->pose,pml.msec,pml.frametime,
        profile->yawCap,profile->softEdge,COD1_SUPPORT_MASK,profile->allowLeft,profile->allowRight))
        return C1LC_INTERRUPTED;
    if(pm!=pmove || pmove->ps!=owner || owner->cod1LinkMode!=mode ||
       owner->commandTime!=end || pmove->cmd.serverTime!=end)return C1LC_INTERRUPTED;
    #include "direction.inc"
    if(!BG_Cod1LinkEnterMove(pmove,&pml,mode))return C1LC_INTERRUPTED;
    status=BG_Cod1LinkStance(pmove,&pml,request,profile->wide);
    if(status==C1LS_DROP)return C1LC_DROP;
    if(status<0)return C1LC_INTERRUPTED;
    if(pmove->cmd.upmove<0)pmove->cmd.upmove=0;
    if(!(owner->pm_flags&PMF_COD1_PRONE))BG_Cod1PronePitchReset(owner);
    PM_Cod1LinkTimer();
    if(!profile->adjacent(pmove,&pml,*request) || pm!=pmove || pmove->ps!=owner ||
       owner->cod1LinkMode!=mode || owner->commandTime!=end || pmove->cmd.serverTime!=end ||
       pmove->pmove_fixed!=fixed || (fixed && pmove->pmove_msec!=quantum))
        return C1LC_INTERRUPTED;
    return C1LC_OK;
}

/* Mode and the lifetime of the parent come from the link owner. These
 * local consistency checks neither resolve a parent nor grant a link. */
static int PM_Cod1LinkCommand(pmove_t *pmove,const cod1LinkProfile_t *profile){
    int mode,request,finalTime;
    playerState_t *owner;
    if(!pmove || pm!=pmove || !(owner=pmove->ps) || !profile || !profile->pose || !profile->adjacent ||
       !pmove->trace || !BG_Cod1LinkBound(owner->cod1LinkMode) ||
       !(pmove->cmd.wbuttons&WBUTTON_COD1_STANCE) || owner->aiChar ||
       !BG_Cod1LeanActive(owner) || (owner->pm_flags&PMF_LIMBO) ||
       (owner->eFlags&(EF_DUMMY_PMOVE|EF_MG42_ACTIVE)) || owner->persistant[PERS_HWEAPON_USE] ||
       (pmove->pmove_fixed && (pmove->pmove_msec<=0 || pmove->pmove_msec>200)))
        return C1LC_UNAVAILABLE;
    mode=owner->cod1LinkMode;
    if(mode==C1LINK_BOUND ? (owner->pm_type!=PM_NORMAL || owner->stats[STAT_HEALTH]<=0) :
       (owner->pm_type!=PM_DEAD || owner->stats[STAT_HEALTH]>0))return C1LC_UNAVAILABLE;
    request=BG_Cod1LinkRequest(&pmove->cmd);
    #include "held.inc"
    #include "clock.inc"
    pmove->numtouch=0;
    #include "split.inc"
    return C1LC_OK;
}
#endif

enum { C1LINK_FREE=0, C1LINK_BOUND=1, C1LINK_NOCLIP=2, C1LINK_UFO=3,
       C1LINK_DEAD=4, C1LINK_DEAD_BOUND=5 };

/* Player prone orientation from a single view update. A previous prone
 * posture remains the owner until movement selects the next stance. */
#ifndef BG_COD1_PRONE_TURN_H
#define BG_COD1_PRONE_TURN_H
#include "bg_cod1_prone_pitch_math.h"

typedef struct {
    float height,torso,waist;
} cod1ProneOrientation_t;

static float C1PT_Pitch(const float a[3],const float b[3]) {
    double x=COD1_PP_Sub(a[0],b[0]),y=COD1_PP_Sub(a[1],b[1]);
    float z=COD1_PP_Sub(a[2],b[2]),pitch;
    if(!x && !y)return z>0?-90.f:90.f;
    pitch=(float)(atan2((double)z,(double)(float)sqrt(x*x+y*y))*-180.0/3.141592653589793);
    if(pitch<0)pitch=COD1_PP_Add(pitch,360.f);
    return COD1_PP_Normalise(pitch);
}

static int C1PT_Support(pmove_t *m,const vec3_t origin,const vec3_t axis,
                        int mask,int distance,float previous,vec3_t contact) {
    trace_t hit;
    vec3_t a,b,lo={-6,-6,-6},hi={6,6,6};
    int i;
    for(i=0;i<2;i++)a[i]=b[i]=(float)((double)origin[i]+(double)distance*axis[i]);
    a[2]=COD1_PP_Add(origin[2],30);
    b[2]=COD1_PP_Sub(previous,30);
    m->trace(&hit,a,lo,hi,b,m->ps->clientNum,mask);
    if(!(hit.fraction>=0 && hit.fraction<=1))return 0;
    if(hit.fraction<1)VectorCopy(hit.endpos,contact);
    else VectorCopy(b,contact);
    contact[2]=hit.startsolid || hit.allsolid?origin[2]:COD1_PP_Sub(contact[2],6);
    for(i=0;i<3;i++)if(!isfinite(contact[i]))return 0;
    return 1;
}

static int C1PT_Ground(pmove_t *m,cod1ProneOrientation_t *pose,float yaw,int mask) {
    float r=COD1_PP_Mul(COD1_PP_Sub(yaw,180.f),.01745329238474369f);
    vec3_t origin,axis,nearPoint,farPoint;
    float torso,waist,d;
    VectorCopy(m->ps->origin,origin);
    origin[2]=COD1_PP_Add(origin[2],m->ps->mins[2]);
    VectorSet(axis,(float)cos((double)r),(float)sin((double)r),0);
    if(!m->trace || !C1PT_Support(m,origin,axis,mask,24,origin[2],nearPoint) ||
       !C1PT_Support(m,origin,axis,mask,54,nearPoint[2],farPoint))return 0;
    torso=C1PT_Pitch(origin,nearPoint);
    waist=C1PT_Pitch(nearPoint,farPoint);
    d=COD1_PP_Sub(torso,waist);
    if(d>180)d-=360;
    if(d< -180)d+=360;
    if(d< -50)waist=COD1_PP_Normalise(COD1_PP_Add(torso,50));
    else if(d>70)waist=COD1_PP_Normalise(COD1_PP_Sub(torso,70));
    pose->height=0;
    pose->torso=torso;
    pose->waist=waist;
    return 1;
}


#endif
/* Only for resolved native v59 player profiles. Preserve non-stock owner
 * bits. Legacy MASK_PLAYERSOLID and MASK_DEADSOLID are not this domain. */
#ifndef BG_COD1_STANCE_TRACE_H
#define BG_COD1_STANCE_TRACE_H
#define COD1_SUPPORT_MASK 0x00810011
#define COD1_PLAYER_MASK 0x0281c011
static int BG_Cod1HullMask(int playerMask) {
    return playerMask & ~0xc000;
}
#endif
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
        move->trace(&trace,start,mins,maxs,end,ps->clientNum,COD1_PLAYER_MASK);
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
/* Separate shared movement proposal. Consume an authoritative mode in PS.
 * The caller dispatches the returned correction, owns angle and timer order
 * and must handle DROP or unavailable input without ordinary movement. */
#ifndef BG_COD1_LINK_STANCE_H
#define BG_COD1_LINK_STANCE_H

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
    if(live && next==2)top=BG_Cod1ProneTop(ps,m->cmd.serverTime);
    if(!COD1_PostureTickPrecision(&eye,&in,wide))return C1LS_UNAVAILABLE;
    if(result!=C1LS_OK) {
        *requested=next;
        BG_Cod1StanceCorrection(m,next);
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
/* Called after command angle decoding and before lean. Keep the angular
 * difference from entry for the delta even after turning the body. */
static int BG_Cod1ProneTurn(pmove_t *m,cod1ProneOrientation_t *pose,
                            float seconds,int limit,int automatic,int mask) {
    playerState_t *ps=m->ps;
    float yaw=ps->viewangles[YAW],diff;
    int moving;
    if(!pose || !(seconds>=0 && seconds<=.2f) || limit<5 || limit>180 ||
       !isfinite(ps->cod1ProneYaw) || fabs(ps->cod1ProneYaw)>3600 || !isfinite(yaw) || fabs(yaw)>3600)return 0;
    diff=COD1_PP_Normalise(COD1_PP_Sub(ps->cod1ProneYaw,yaw));
    moving=m->cmd.forwardmove || m->cmd.rightmove;
    if((automatic && fabs(COD1_PP_Normalise(diff))>limit-5) || (moving && diff!=0)) {
        float step=COD1_PP_Mul(seconds,55);
        float next=step>fabs(diff)?yaw:COD1_PP_Add(ps->cod1ProneYaw,diff>0?-step:step);
        if(!C1PT_Ground(m,pose,next,mask))return 0;
        ps->cod1ProneYaw=next;
    }
    if(fabs(diff)>limit) {
        float correction=COD1_PP_Add(diff,diff>0?-limit:limit);
        double boundary=(double)ps->cod1ProneYaw+(correction>0?-limit:limit);
        unsigned packed=(unsigned)(int)((double)correction*182.04444885253906f);
        ps->delta_angles[YAW]=(int)((unsigned)ps->delta_angles[YAW]+(packed&65535u));
        ps->viewangles[YAW]=(float)((unsigned)(int)(boundary*182.04444885253906f)&65535u)*.0054931640625f;
    }
    return 1;
}
/* Single entry for linked command angles, including pre-movement calls
 * from prediction. The caller supplies the previously sampled durations
 * when no new movement interval has begun. No movement timers run here.
 * Only for a resolved player link in the ordinary live/dead profile.
 * Failure invalidates this movement step. Never retry as ordinary input. */
static int BG_Cod1LinkAngles(pmove_t *m,cod1ProneOrientation_t *pose,
                             int msec,float seconds,int limit,int automatic,
                             int mask,int allowLeft,int allowRight) {
    playerState_t *ps;
    if(!m || !(ps=m->ps) || !BG_Cod1LinkBound(ps->cod1LinkMode) ||
       !(m->cmd.wbuttons&WBUTTON_COD1_STANCE) || ps->aiChar ||
       !BG_Cod1LeanActive(ps) || msec<0 || msec>200 ||
       (ps->pm_flags&PMF_LIMBO) || (ps->eFlags&(EF_DUMMY_PMOVE|EF_MG42_ACTIVE)) ||
       ps->persistant[PERS_HWEAPON_USE])return 0;
    if(ps->cod1LinkMode==C1LINK_BOUND) {
        if(ps->pm_type!=PM_NORMAL || ps->stats[STAT_HEALTH]<=0)return 0;
        if((ps->pm_flags&PMF_COD1_PRONE) && (!pose || !ps->cod1PronePitchValid || !m->trace))return 0;
        PM_UpdateViewAngles(ps,&m->cmd,m->trace);
        if((ps->pm_flags&PMF_COD1_PRONE) &&
            !BG_Cod1ProneTurn(m,pose,seconds,limit,automatic,mask))return 0;
    } else if(ps->pm_type!=PM_DEAD || ps->stats[STAT_HEALTH]>0)return 0;
    return BG_Cod1LinkLean(m,ps->cod1LinkMode,msec,allowLeft,allowRight);
}
/* Isolated composition for resolved player links. The caller must own
 * pm, the module's pml and the pose through the whole synchronous call.
 * No ordinary fallback or replay is valid after a refused slice. */
#ifndef BG_COD1_LINK_DISPATCH_H
#define BG_COD1_LINK_DISPATCH_H
enum { C1LC_OK=0, C1LC_UNAVAILABLE=-1, C1LC_DROP=-2, C1LC_INTERRUPTED=-3 };
/* The vehicle still owns the transform while a camera or mission fade
 * freezes input. Advance only the command clock and return the existing
 * hull to ClientThink. Prediction must not apply a look in its prepass. */
static int PM_Cod1LinkFreeze(pmove_t *m,int preAngles){
    playerState_t *ps=m->ps;
    if(ps->pm_type!=PM_FREEZE || ps->aiChar || (ps->pm_flags&PMF_LIMBO) ||
       (ps->eFlags&(EF_DUMMY_PMOVE|EF_MG42_ACTIVE)) || ps->persistant[PERS_HWEAPON_USE] ||
       ps->cod1LinkMode!=(ps->stats[STAT_HEALTH]>0?C1LINK_BOUND:C1LINK_DEAD_BOUND))
        return C1LC_UNAVAILABLE;
    if(preAngles)return C1LC_OK;
    if(m->cmd.serverTime>ps->commandTime)ps->commandTime=m->cmd.serverTime;
    m->numtouch=0;
    VectorCopy(ps->mins,m->mins);
    VectorCopy(ps->maxs,m->maxs);
    if(ps->cod1LinkMode==C1LINK_BOUND && (ps->pm_flags&PMF_DUCKED))
        m->maxs[2]=ps->mins[2]+50;
    return C1LC_OK;
}

typedef struct {
    cod1ProneOrientation_t *pose;
    int yawCap,softEdge,wide,allowLeft,allowRight;
    int (*adjacent)(pmove_t *,const pml_t *,int requested);
    int (*current)(void *);
    void *owner;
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

static void PM_Cod1LinkTimer( void ) {
	// drop misc timing counter
	if ( pm->ps->pm_time ) {
		if ( pml.msec >= pm->ps->pm_time ) {
			pm->ps->pm_flags &= ~PMF_ALL_TIMES;
			pm->ps->pm_time = 0;
        pm->ps->stats[STAT_COD1_EDGES]&=~COD1_LAND_SLOW;
		} else {
			pm->ps->pm_time -= pml.msec;
		}
	}
}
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
    if ( pmove->ps->pm_flags & PMF_IGNORE_INPUT ) {
		pmove->cmd.forwardmove = 0;
		pmove->cmd.rightmove = 0;
		pmove->cmd.upmove = 0;
		pmove->cmd.buttons = 0;
		pmove->cmd.wbuttons &= (WBUTTON_COD1_STANCE|WBUTTON_COD1_PRONE);
		pmove->cmd.wolfkick = 0;
	}
    // clear all pmove local vars
	memset( &pml, 0, sizeof( pml ) );

	// determine the time
	pml.msec = pmove->cmd.serverTime - pm->ps->commandTime;
	if ( !isDummy ) {
		if ( pml.msec < 1 ) {
			pml.msec = 1;
		} else if ( pml.msec > 200 ) {
			pml.msec = 200;
		}
	}
	pm->ps->commandTime = pmove->cmd.serverTime;

	// save old org in case we get stuck
	VectorCopy( pm->ps->origin, pml.previous_origin );

	// save old velocity for crashlanding
	VectorCopy( pm->ps->velocity, pml.previous_velocity );

	pml.frametime = pml.msec * 0.001f;
    if(!BG_Cod1LinkAngles(pmove,profile->pose,pml.msec,pml.frametime,
        profile->yawCap,profile->softEdge,COD1_SUPPORT_MASK,profile->allowLeft,profile->allowRight))
        return C1LC_INTERRUPTED;
    if(pm!=pmove || pmove->ps!=owner || owner->cod1LinkMode!=mode ||
       owner->commandTime!=end || pmove->cmd.serverTime!=end)return C1LC_INTERRUPTED;
    AngleVectors( pm->ps->viewangles, pml.forward, pml.right, pml.up );

	if ( pm->cmd.upmove < 10 ) {
		// not holding jump
		pm->ps->pm_flags &= ~PMF_JUMP_HELD;
	}

	// decide if backpedaling animations should be used
	if ( pm->cmd.forwardmove < 0 ) {
		pm->ps->pm_flags |= PMF_BACKWARDS_RUN;
	} else if ( pm->cmd.forwardmove > 0 || ( pm->cmd.forwardmove == 0 && pm->cmd.rightmove ) ) {
		pm->ps->pm_flags &= ~PMF_BACKWARDS_RUN;
	}
    if(!BG_Cod1LinkEnterMove(pmove,&pml,mode))return C1LC_INTERRUPTED;
    status=BG_Cod1LinkStance(pmove,&pml,request,profile->wide);
    if(status==C1LS_DROP)return C1LC_DROP;
    if(status<0)return C1LC_INTERRUPTED;
    if(pmove->cmd.upmove<0)pmove->cmd.upmove=0;
    if(!(owner->pm_flags&PMF_COD1_PRONE))BG_Cod1PronePitchReset(owner);
    PM_Cod1LinkTimer();
    if(!profile->current(profile->owner) || cod1BoundNested ||
       !profile->adjacent(pmove,&pml,*request) || cod1BoundNested || !profile->current(profile->owner) || pm!=pmove || pmove->ps!=owner ||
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
    if(!pmove || pm!=pmove || !(owner=pmove->ps) || !profile || !profile->pose || !profile->adjacent || !profile->current ||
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
    if ( pmove->ps->pm_flags & PMF_IGNORE_INPUT ) {
		pmove->cmd.forwardmove = 0;
		pmove->cmd.rightmove = 0;
		pmove->cmd.upmove = 0;
		pmove->cmd.buttons = 0;
		pmove->cmd.wbuttons &= (WBUTTON_COD1_STANCE|WBUTTON_COD1_PRONE);
		pmove->cmd.wolfkick = 0;
	}
    finalTime = pmove->cmd.serverTime;

	if ( finalTime < pmove->ps->commandTime ) {
		return C1LC_OK;
	}

	if ( (int64_t)finalTime - pmove->ps->commandTime > 1000 ) {
		pmove->ps->commandTime = finalTime - 1000;
	}

	// RF, after a loadgame, prevent huge pmove's
	if ( pmove->ps->pm_flags & PMF_TIME_LOAD ) {
		if ( !pmove->ps->aiChar ) {
			if ( finalTime - pmove->ps->commandTime > 50 ) {
				pmove->ps->commandTime = finalTime - 50;
			}
		} else {
			if ( finalTime - pmove->ps->commandTime > 50 ) {
				pmove->ps->commandTime = finalTime - 50;
			}
		}
	}
    pmove->numtouch=0;
    while ( pmove->ps->commandTime != finalTime ) {
		int msec;

		msec = finalTime - pmove->ps->commandTime;

		if ( pmove->pmove_fixed ) {
			if ( msec > pmove->pmove_msec ) {
				msec = pmove->pmove_msec;
			}
		} else {
			if ( msec > 66 ) {
				msec = 66;
			}
		}
		pmove->cmd.serverTime = pmove->ps->commandTime + msec;
		int result=PM_Cod1LinkSlice(pmove,profile,mode,&request);
        if(result!=C1LC_OK)return result;

		if ( pmove->ps->pm_flags & PMF_JUMP_HELD ) {
			pmove->cmd.upmove = 20;
		}
	}
    return C1LC_OK;
}
#endif

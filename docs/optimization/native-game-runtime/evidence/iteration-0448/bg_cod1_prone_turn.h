/* Player prone orientation from a single view update. A previous prone
 * posture remains the owner until movement selects the next stance. */
#ifndef BG_COD1_PRONE_TURN_H
#define BG_COD1_PRONE_TURN_H
#include "bg_cod1_prone_pitch_math.h"
#include "bg_cod1_link_cmd.h"
typedef struct {
    float yaw;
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

/* Both boxes start at feet + 30. Only the second END depends on
 * the first support. Supply a mapped world mask, not a raw CoD bitset. */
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
    pose->yaw=yaw;
    pose->height=0;
    pose->torso=torso;
    pose->waist=waist;
    return 1;
}

/* Called after command angle decoding and before lean. Keep the angular
 * difference from entry for the delta even after turning the body. */
static int BG_Cod1ProneTurn(pmove_t *m,cod1ProneOrientation_t *pose,
                            float seconds,int limit,int automatic,int mask) {
    playerState_t *ps=m->ps;
    float yaw=ps->viewangles[YAW],diff;
    int moving;
    if(!pose || !(seconds>=0 && seconds<=.2f) || limit<5 || limit>180 ||
       !isfinite(pose->yaw) || fabs(pose->yaw)>3600 || !isfinite(yaw) || fabs(yaw)>3600)return 0;
    diff=COD1_PP_Normalise(COD1_PP_Sub(pose->yaw,yaw));
    moving=m->cmd.forwardmove || m->cmd.rightmove;
    if((automatic && fabs(COD1_PP_Normalise(diff))>limit-5) || (moving && diff!=0)) {
        float step=COD1_PP_Mul(seconds,55);
        float next=step>fabs(diff)?yaw:COD1_PP_Add(pose->yaw,diff>0?-step:step);
        if(!C1PT_Ground(m,pose,next,mask))return 0;
    }
    if(fabs(diff)>limit) {
        float correction=COD1_PP_Add(diff,diff>0?-limit:limit);
        double boundary=(double)pose->yaw+(correction>0?-limit:limit);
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
#endif

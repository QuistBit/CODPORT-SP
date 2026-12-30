#ifndef CG_COD1_WEAPON_FLIGHT_H
#define CG_COD1_WEAPON_FLIGHT_H
#include "../game/bg_cod1_drop_motion.h"

/* CG prediction's world + solid snapshot trace. Keep the shot entirely
 * client-side. In particular never run GAME's settle RNG on this path. */
extern void CG_TraceCapsule(trace_t *result,const vec3_t start,const vec3_t mins,
                           const vec3_t maxs,const vec3_t end,int skipNumber,int mask);

/* GAME publishes the swept position in s.origin and the launch segment in
 * s.pos. Extrapolating the latter through the ground for a whole frame is
 * visible at low frame rates. Follow the same gravity and capsule up to
 * first contact. The next snapshot owns bounce, rest angles and removal. */
static int CG_Cod1WeaponFlight(centity_t *cent) {
    const entityState_t *s=&cent->currentState;
    const vec3_t mins={-C1DM_RADIUS,-C1DM_RADIUS,-C1DM_RADIUS};
    const vec3_t maxs={ C1DM_RADIUS, C1DM_RADIUS, C1DM_RADIUS};
    int now,step;
    int64_t span;
    vec3_t point,angle,velocity;
    if (s->eType!=ET_ITEM || s->pos.trType!=TR_GRAVITY || s->otherEntityNum2!=1 || !cgs.cod1MapEntities ||
        cgs.gametype!=GT_SINGLE_PLAYER || !cg.snap || s->modelindex<=0 ||
        s->modelindex>=bg_numItems || bg_itemlist[s->modelindex].giType!=IT_WEAPON ||
        s->modelindex2<=0 || s->modelindex2>=MAX_MODELS ||
        (s->apos.trType!=TR_LINEAR && s->apos.trType!=TR_STATIONARY)) return 0;
    now=cg.snap->serverTime;
    if (now<s->pos.trTime || cg.time<=now || s->pos.trTime<0) return 0;
    if (!isfinite(s->origin[0]) || !isfinite(s->origin[1]) || !isfinite(s->origin[2])) return 0;
    VectorCopy(s->origin,point);
    VectorCopy(s->apos.trBase,angle);
    span=(int64_t)cg.time-now;
    /* Use the 50 ms SP step. Bound the work even on an old snapshot. */
    step=span>400?(int)((span+7)/8):50;
    while (now<cg.time) {
        const int to=cg.time-now>step?now+step:cg.time;
        vec3_t end;
        trace_t trace;
        if (!C1DM_Evaluate(1,s->pos.trTime,to,s->pos.trBase,s->pos.trDelta,end,velocity)) break;
        CG_TraceCapsule(&trace,point,mins,maxs,end,s->number,C1DM_TRACE_MASK);
        if (trace.startsolid || trace.allsolid || !(trace.fraction>=0 && trace.fraction<=1)) break;
        if (trace.fraction<1) {
            if (!isfinite(trace.endpos[0]) || !isfinite(trace.endpos[1]) || !isfinite(trace.endpos[2])) break;
            now+=(int)((double)(to-now)*trace.fraction);
            VectorCopy(trace.endpos,point);
            break;
        }
        VectorCopy(end,point);
        now=to;
    }
    if (s->apos.trType==TR_LINEAR)
        C1DM_Evaluate(0,s->apos.trTime,now,s->apos.trBase,s->apos.trDelta,angle,velocity);
    VectorCopy(point,cent->lerpOrigin);
    VectorCopy(angle,cent->lerpAngles);
    return 1;
}
#endif

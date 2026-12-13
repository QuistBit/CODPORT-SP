/* Ordinary rise tests the standing volume first, then crouch only if
 * rising from prone. A collision rejection reports the old stance but
 * leaves the permission-adjusted command intact for the next substep. */
static qboolean BG_Cod1Fits(pmove_t *m,float top) {
    trace_t tr;
    vec3_t hi;
    VectorCopy(m->maxs,hi);
    hi[2]=top;
    m->trace(&tr,m->ps->origin,m->mins,hi,m->ps->origin,m->ps->clientNum,m->tracemask);
    return !tr.allsolid;
}

/* Same stock profile as PM_CheckDuck. Use the eye state at entry,
 * before the caller advances it. The midpoint still uses the tall box. */
static int BG_Cod1ProneTop(const playerState_t *ps,int now) {
    cod1PostureState_t eye={0};
    cod1PostureInput_t in={0};
    if(ps->cod1EyeHeight==11)return 30;
    if(!ps->cod1EyeStart)return 50;
    eye.target=ps->cod1EyeTarget;
    eye.down=ps->cod1EyeDown;
    in.prone_time=in.rise_time=400;
    return (double)now-ps->cod1EyeStart>CP_Duration(&eye,&in)/2?30:50;
}

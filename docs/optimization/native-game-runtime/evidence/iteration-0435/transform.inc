/* Compact row vectors. Convert the copied model row to world space
 * only when a named attachment actually needs a parent frame. A missing
 * named row never means "attach at the origin". */
static int C1EL_Parent(const float origin[3],const float angles[3],
                       int named,const float (*row)[3],float out[12]) {
    float base[12],model[12];
    if (!origin || !angles || !out || named!=(row!=NULL)) return 0;
    if (!named) return C1EL_Frame(origin,angles,out);
    if (!C1EL_Frame(origin,angles,base)) return 0;
    memcpy(model,row,sizeof(model));
    return C1EL_Multiply(model,base,out);
}

/* Explicit offsets are already local. With implicit offsets or a live
 * scripted record we need the inverse of the parent's frame at attachment.
 * local and reference must be distinct outputs. */
static int C1EL_Bind(const float *parent,int explicitOffsets,
                     const float position[3],const float angles[3],
                     float local[12],float *reference) {
    float source[12],inverse[12];
    if (!local || !position || !angles || reference==local ||
        (explicitOffsets!=0 && explicitOffsets!=1)) return 0;
    if ((!explicitOffsets || reference) && (!parent || !C1EL_Inverse(parent,inverse))) return 0;
    if (!C1EL_Frame(position,angles,source)) return 0;
    if (explicitOffsets) memcpy(local,source,sizeof(source));
    else if (!C1EL_Multiply(source,inverse,local)) return 0;
    if (reference) memcpy(reference,inverse,sizeof(inverse));
    return 1;
}

/* Consume a single sampled world transform. Neither the child angles nor
 * the cursor of the parent animation are owned by the player view update. */
typedef struct {
    float position[3],previous[3],accumulated[3];
} c1elPlayerView_t;

static int C1EL_Player(const float world[12],float height,const float scale[3],
                       const c1elPlayerView_t *prior,c1elPlayerView_t *result) {
    c1elPlayerView_t next;
    int i;
    if (!world || !scale || !prior || !result || !isfinite(height) ||
        !C1EL_Angles(world,next.previous)) return 0;
    for (i=0;i<3;i++) {
        float delta=next.previous[i]-prior->previous[i];
        if (!isfinite(delta)) return 0;
        if (delta>180 || delta< -180) {
            delta=fmodf(delta,360.0f);
            if (delta>180) delta-=360;
            if (delta< -180) delta+=360;
        }
        next.accumulated[i]=prior->accumulated[i]+scale[i]*delta;
        next.position[i]=world[9+i]+height*world[6+i];
    }
    next.position[2]-=height;
    if (!C1EL_Finite(next.accumulated,3) || !C1EL_Finite(next.position,3)) return 0;
    *result=next;
    return 1;
}

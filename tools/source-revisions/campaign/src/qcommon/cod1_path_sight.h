/* Original 44EDB0 -> 41EF80/41E960 -> 41D8F0, capsule/brush lane.
 * Sight clips [0,1] WITHOUT the .125 trace contact bias. This is not a
 * trace.fraction conversion. Caller owns contents, geometry and lifetime.
 * Explicit double intermediates model x87 PC53; stores below are native
 * single-precision stores. Only untranslated-axis capsule orientation here.
 */
#ifndef COD1_PATH_SIGHT_H
#define COD1_PATH_SIGHT_H
typedef struct { float start[3],end[3],radius,offset,extents[3]; } C1PathSight;
static float C1PS_Store(double x){volatile float v=(float)x;return v;}
static void C1PS_Center(C1PathSight *shape, const float *start, const float *end,
    const float *mins, const float *maxs, const float *origin, float *half) {
    int axis;

    for (axis = 0; axis < 3; ++axis) {
        float center = C1PS_Store(((double)mins[axis] + maxs[axis]) * 0.5);
        half[axis] = C1PS_Store((double)maxs[axis] - center);
        shape->start[axis] = C1PS_Store((double)C1PS_Store((double)start[axis] + center) - origin[axis]);
        shape->end[axis] = C1PS_Store((double)C1PS_Store((double)end[axis] + center) - origin[axis]);
    }
}

static void C1PS_Prepare(C1PathSight*t,const float*s,const float*e,
    const float*mins,const float*maxs,const float*origin){
    float half[3];
    C1PS_Center(t,s,e,mins,maxs,origin,half);
    t->radius=half[0]>half[2]?half[2]:half[0];
    t->offset=C1PS_Store((double)half[2]-t->radius);
    t->extents[0]=t->extents[1]=t->radius;
    t->extents[2]=C1PS_Store((double)t->offset+t->radius);
}
static int C1PS_ClipEntry(float d1,double d2,float*enter,float*leave,int compareBeforeStore){
    if(d1>0){
        float delta=C1PS_Store((double)d1-d2);
        if(d2>0)return 0;
        if((double)delta*(*enter)<d1){
            /* 41DC47 / 41DD80 store the entry, but compare the live
             * quotient against the already stored exit. Keep the existing
             * volume policy until its own boundary cases are qualified. */
            double quotient=(double)d1/delta;
            *enter=C1PS_Store(quotient);
            if((compareBeforeStore?quotient:*enter)>=*leave)return 0;
        }
    }else if(d2>0){
        double delta=(double)d1-d2;
        if((double)(*leave)*delta<d1){
            *leave=C1PS_Store((double)d1/delta);
            if(*enter>=*leave)return 0;
        }
    }
    return 1;
}
static int C1PS_Clip(float d1,double d2,float*enter,float*leave){
    return C1PS_ClipEntry(d1,d2,enter,leave,0);
}
static int C1PS_AxesEntry(const C1PathSight*t,const float*mins,const float*maxs,
    float*enter,float*leave,int compareBeforeStore){
    int side,k;*enter=0;*leave=1;
    for(side=0;side<2;side++)for(k=0;k<3;k++){
        double bound=side?maxs[k]:mins[k],sign=side?1.0:-1.0;
        float d1=C1PS_Store(((double)t->start[k]-bound)*sign-t->extents[k]);
        double d2=((double)t->end[k]-bound)*sign-t->extents[k];
        if(!C1PS_ClipEntry(d1,d2,enter,leave,compareBeforeStore))return 0;
    }
    return 1;
}
static int C1PS_Axes(const C1PathSight*t,const float*mins,const float*maxs,
    float*enter,float*leave){
    return C1PS_AxesEntry(t,mins,maxs,enter,leave,0);
}
static int C1PS_Plane(const C1PathSight*t,const float*n,float distance,
    float*enter,float*leave){
    double direction=(double)n[2]*t->offset>0?-1.0:1.0;
    double pz=(double)t->start[2]+direction*t->offset;
    float qz=C1PS_Store((double)t->end[2]+direction*t->offset);
    double dist=(double)distance+t->radius;
    float d1=C1PS_Store(((double)t->start[0]*n[0]+pz*n[2])+(double)t->start[1]*n[1]-dist);
    double d2=((double)t->end[0]*n[0]+(double)qz*n[2])+(double)t->end[1]*n[1]-dist;
    return C1PS_Clip(d1,d2,enter,leave);
}

/* Noncapsule brush sight (41D8F0). The minimum-support box corner
 * expands each brush plane. This shares the unbiased sight interval
 * with the capsule brush path but never changes its support shape. */
static void C1PS_PrepareBox(C1PathSight *shape, const float *start, const float *end,
    const float *mins, const float *maxs, const float *origin) {
    C1PS_Center(shape, start, end, mins, maxs, origin, shape->extents);
    shape->radius = 0.0f;
    shape->offset = 0.0f;
}

/* The minimum support is also used by the noncapsule curve clipper. */
static double C1PS_BoxSupport(const C1PathSight *shape, const float *normal) {
    double x = normal[0] < 0.0f ? shape->extents[0] : -(double)shape->extents[0];
    double y = normal[1] < 0.0f ? shape->extents[1] : -(double)shape->extents[1];
    double z = normal[2] < 0.0f ? shape->extents[2] : -(double)shape->extents[2];
    return (z * normal[2] + y * normal[1]) + x * normal[0];
}

static int C1PS_BoxPlaneEntry(const C1PathSight *shape, const float *normal, float distance,
    float *enter, float *leave, int compareBeforeStore) {
    double expanded = (double)distance - C1PS_BoxSupport(shape, normal);
    float start = C1PS_Store(((double)shape->start[1] * normal[1] +
        (double)shape->start[0] * normal[0]) + (double)shape->start[2] * normal[2] - expanded);
    double end = (((double)shape->end[0] * normal[0] + (double)shape->end[1] * normal[1]) +
        (double)shape->end[2] * normal[2]) - expanded;

    return C1PS_ClipEntry(start, end, enter, leave, compareBeforeStore);
}
static int C1PS_BoxPlane(const C1PathSight *shape, const float *normal, float distance,
    float *enter, float *leave) {
    return C1PS_BoxPlaneEntry(shape, normal, distance, enter, leave, 0);
}

/* Original sight against a temporary entity model. A box target runs the
 * ordinary brush interval. For a capsule target the original exchanges
 * shapes and tests against the centered query box. No global temp model. */
static int C1PS_BoxTarget(const float *start, const float *end, const float *mins,
    const float *maxs, const float *origin, const float *targetMins,
    const float *targetMaxs, int targetCapsule) {
    C1PathSight shape;
    float enter, leave;
    float boxMin[3], boxMax[3];
    int axis;

    C1PS_PrepareBox(&shape, start, end, mins, maxs, origin);
    if (!targetCapsule)
        return C1PS_Axes(&shape, targetMins, targetMaxs, &enter, &leave);

    for (axis = 0; axis < 3; ++axis) {
        float center = C1PS_Store(((double)targetMins[axis] + targetMaxs[axis]) * 0.5);
        boxMax[axis] = shape.extents[axis];
        boxMin[axis] = -boxMax[axis];
        shape.start[axis] = C1PS_Store((double)shape.start[axis] - center);
        shape.end[axis] = C1PS_Store((double)shape.end[axis] - center);
        shape.extents[axis] = C1PS_Store((double)targetMaxs[axis] - center);
    }
    shape.radius = shape.extents[0] < shape.extents[2] ? shape.extents[0] : shape.extents[2];
    shape.extents[0] = shape.extents[1] = shape.radius;
    return C1PS_Axes(&shape, boxMin, boxMax, &enter, &leave);
}
#endif

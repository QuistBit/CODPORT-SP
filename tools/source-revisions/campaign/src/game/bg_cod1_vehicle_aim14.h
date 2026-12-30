#ifndef BG_COD1_VEHICLE_AIM14_H
#define BG_COD1_VEHICLE_AIM14_H
#include "bg_cod1_vehicle_frame14.h"

/* GAME 3CC70. All points are current world positions. Angles on the
 * weapon are local to the hull. The caller owns the identity of the
 * target and the optional point sight query following turret_on_target. */
typedef struct {
    float hull[3],barrel[3],target[3];
    float pitch,yaw;
    int turning,occupied,follow;
    float viewYaw;
} C1VA14Input;
typedef struct {
    float wanted[2],pitch,yaw;
    int turning,onTarget;
} C1VA14Result;
static int C1VA14_Decay(int turning){
    return turning==2?1:0;
}
/* 3A640/3A590: approach along the short arc at a constant rate and
 * pass through the same signed short-angle conversion as the path. */
static int C1VA14_Rotate(float wanted,float old,float rate,float *out){
    double t=wanted,step;
    float delta,next;
    while(t-old>180)t-=360;
    while(t-old< -180)t+=360;
    wanted=(float)t;
    delta=(float)((double)wanted-old);
    step=(double)rate*(delta>0?0.05f:-0.05f);
    next=fabs(delta)>0.001f&&fabs(delta)>=fabs(step)?(float)((double)old+step):wanted;
    return C1VG14_Wrap(next,out);
}
static float C1VA14_Limit(float x,float low,float high){
    return x<low?low:x>high?high:x;
}
static int C1VA14_Solve(const C1V14Definition *d,const C1VA14Input *q,C1VA14Result *v){
    float dir[3],world[3],local[3],hull[3][3],aim[3][3],body[3];
    float delta[2],pitch,yaw,cut[2];
    unsigned i;
    const float limits[5]={d->turretVertSpanUp,d->turretVertSpanDown,
                           d->turretHorizSpanLeft,d->turretHorizSpanRight,d->turretRotRate};
    if(q->turning<0||q->turning>2||!isfinite(q->pitch)||!isfinite(q->yaw)||
       fabs(q->pitch)>3600||fabs(q->yaw)>3600)return 0;
    for(i=0;i<5;i++)if(!isfinite(limits[i])||limits[i]<0)return 0;
    for(i=0;i<3;i++){
        if(!isfinite(q->target[i])||!isfinite(q->barrel[i])||
           !isfinite(q->hull[i])||fabs(q->hull[i])>360000)return 0;
        dir[i]=(float)((double)q->target[i]-q->barrel[i]);
    }
    if(!isfinite(C1VG14_Normalize(dir)))return 0;
    /* The original reconstructs the world axis from its stored angles
     * before multiplying by transpose(hull). Only row zero feeds pitch
     * and yaw of 10B80. The roll output is never read. */
    C1VG14_VectorAngles(dir,world);
    /* 3CD70..3CDF9. With a driver the ray supplies pitch only. On
     * positive upmove even the reference frame follows the view yaw. */
    if((unsigned)q->occupied>1||(unsigned)q->follow>(unsigned)q->occupied)return 0;
    memcpy(body,q->hull,sizeof(body));
    if(q->occupied){
        if(!isfinite(q->viewYaw)||fabs(q->viewYaw)>360000)return 0;
        world[1]=q->viewYaw;world[2]=0;
        if(q->follow)body[1]=q->viewYaw;
    }
    C1VF14_Basis(world,aim[0],aim[1],aim[2]);
    C1VF14_Basis(body,hull[0],hull[1],hull[2]);
    local[0]=(float)((double)aim[0][0]*hull[0][0]+(double)aim[0][1]*hull[0][1]+(double)aim[0][2]*hull[0][2]);
    for(i=1;i<3;i++)
        local[i]=(float)((double)aim[0][1]*hull[i][1]+(double)aim[0][2]*hull[i][2]+(double)aim[0][0]*hull[i][0]);
    C1VG14_VectorAngles(local,world);
    v->wanted[0]=world[0];v->wanted[1]=world[1];
    if(!C1VC14_Difference(world[0],q->pitch,delta)||
       !C1VC14_Difference(world[1],q->yaw,delta+1)||
       !C1VA14_Rotate(world[0],q->pitch,d->turretRotRate,&pitch)||
       !C1VA14_Rotate(world[1],q->yaw,d->turretRotRate,&yaw))return 0;
    v->pitch=C1VA14_Limit(pitch,-d->turretVertSpanUp,d->turretVertSpanDown);
    v->yaw=C1VA14_Limit(yaw,-d->turretHorizSpanRight,d->turretHorizSpanLeft);
    if(!C1VC14_Difference(pitch,v->pitch,cut)||!C1VC14_Difference(yaw,v->yaw,cut+1))return 0;
    /* An axis stalled against its stop cannot start the spin sound.
     * Both thresholds use the error before the step, not the new angles. */
    v->turning=((fabs(delta[0])>=2&&cut[0]==0)||(fabs(delta[1])>=2&&cut[1]==0))?
               2:C1VA14_Decay(q->turning);
    v->onTarget=fabs(delta[0])<1&&fabs(delta[1])<1;
    return 1;
}
static int C1VA14_Aim(const C1V14Definition*d,const C1VA14Input*q,C1VA14Result*out){
    C1VA14Result result;
    unsigned char env[108];uint32_t mx,nearest=0x1f80;unsigned short cw=0x027f;int ok;
    if(!d||!q||!out||C1V14_Overlap(q,sizeof(*q),out,sizeof(*out))||
       C1V14_Overlap(d,sizeof(*d),out,sizeof(*out)))return 0;
    __asm fnsave env
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearest
    ok=C1VA14_Solve(d,q,&result);
    __asm ldmxcsr mx
    __asm frstor env
    if(ok)*out=result;
    return ok;
}
#endif

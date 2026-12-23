/* Driver command arithmetic on the staged native vehicle record. */
#ifndef BG_COD1_VEHICLE_DRIVE14_H
#define BG_COD1_VEHICLE_DRIVE14_H
#include "bg_cod1_vehicle_frame14.h"

typedef struct {
    int forward,right,up;
    float viewYaw;
} C1VD14Input;
typedef struct {
    float axis[3][3];
    int moving,throttle,follow;
} C1VD14Motion;

/* GAME 3B030. +F4 is signed velocity in the body frame. Values of
 * forward and right select a direction, not a fractional throttle. */
static double C1VD14_Limit(double v,float limit){
    return v < -limit ? -limit : v>limit ? limit : v;
}
static float C1VD14_DriveAxis(double requested,float velocity,float speed,float accel){
    return (float)C1VD14_Limit((C1VD14_Limit(requested,speed)-velocity)*20.0,accel);
}
static double C1VD14_Demand(int input,float velocity,float rate){
    double step=(double)rate*0.05f;
    return input>0?velocity+step:input<0?velocity-step:0;
}
static int C1VD14_Accelerate(const C1V14Definition *d,const C1V14Record *v,
                            const C1VD14Input *q,float linear[3],float turn[3]){
    float speed=v->jolt.gain>0?v->jolt.speed:d->maxSpeed;
    float accel=v->jolt.gain>0?v->jolt.decel:d->accel;
    float yaw=v->angularVelocity[1];
    if(!isfinite(speed)||speed<0||!isfinite(accel)||accel<0||
       !isfinite(d->rotAccel)||d->rotAccel<0||!isfinite(d->rotRate)||d->rotRate<0)return 0;
    linear[0]=C1VD14_DriveAxis(C1VD14_Demand(q->forward,v->localVelocity[0],accel),
                              v->localVelocity[0],speed,accel);
    linear[1]=C1VD14_DriveAxis(0,v->localVelocity[1],speed,accel);
    linear[2]=C1VD14_DriveAxis(v->localVelocity[2],v->localVelocity[2],speed,accel);
    turn[0]=(float)C1VD14_Limit((float)(-v->angularVelocity[0]*20.0),d->rotAccel);
    turn[2]=(float)C1VD14_Limit((float)(-v->angularVelocity[2]*20.0),d->rotAccel);
    if(q->up>0){
        float delta;
        /* 3B1EB..3B25F joins AFTER the ordinary acceleration clamp. */
        if(!C1VC14_Difference(q->viewYaw,v->oldAngles[1],&delta))return 0;
        turn[1]=(float)((C1VD14_Limit((double)delta*20.0,d->rotRate)-yaw)*20.0);
    }else{
        double rate=C1VD14_Demand(-q->right,yaw,d->rotAccel);
        float change=(float)((C1VD14_Limit(rate,d->rotRate)-yaw)*20.0);
        turn[1]=(float)C1VD14_Limit(change,d->rotAccel);
    }
    return 1;
}

/* 3D630..3D854. Rotation precedes translation. Suspension restores pitch
 * and roll later. The same heading basis is retained across the sweep. */
__declspec(noinline) static int C1VD14_BeginBody(const C1V14Definition *d,C1V14Record *v,
                                                const C1VD14Input *q,C1VD14Motion *motion){
    float linear[3],turn[3],yaw;
    unsigned i;
    if(!C1VD14_Accelerate(d,v,q,linear,turn))return 0;
    for(i=0;i<3;i++){
        v->angularVelocity[i]=(float)((double)turn[i]*0.05f+v->angularVelocity[i]);
        if(!isfinite(v->angularVelocity[i]))return 0;
    }
    yaw=(float)((double)v->angularVelocity[1]*0.05f+v->oldAngles[1]);
    if(!C1VG14_Wrap(yaw,&v->angles[1]))return 0;
    v->angles[0]=v->angles[2]=0;
    C1VF14_Basis(v->angles,motion->axis[0],motion->axis[1],motion->axis[2]);
    motion->moving=0;motion->throttle=q->forward!=0;motion->follow=q->up>0;
    for(i=0;i<3;i++){
        float force=(float)((double)linear[2]*motion->axis[2][i]+
                            (double)linear[1]*motion->axis[1][i]+(double)linear[0]*motion->axis[0][i]);
        v->velocity[i]=(float)((double)force*0.05f+v->velocity[i]);
        if(!isfinite(v->velocity[i]))return 0;
        if(v->velocity[i]!=0)motion->moving=1;
    }
    return 1;
}
static int C1VD14_Begin(const C1V14Definition *d,C1V14Record *staged,const C1VD14Input *q,
                        C1VD14Motion *out){
    unsigned char env[108];uint32_t mx,nearMx=0x1f80;unsigned short cw=0x027f;
    C1V14Record v;
    C1VD14Motion motion;
    int ok;
    if(!d||!staged||!q||!out||(unsigned)d->type>=4||
       C1V14_Overlap(staged,sizeof(*staged),out,sizeof(*out))||
       C1V14_Overlap(staged,sizeof(*staged),q,sizeof(*q))||
       C1V14_Overlap(staged,sizeof(*staged),d,sizeof(*d))||
       C1V14_Overlap(out,sizeof(*out),q,sizeof(*q))||C1V14_Overlap(out,sizeof(*out),d,sizeof(*d))||
       !isfinite(q->viewYaw)||q->forward< -128||q->forward>127||
       q->right< -128||q->right>127||q->up< -128||q->up>127||
       !C1VF14_JoltValid(&staged->jolt))return 0;
    v=*staged;
    for(unsigned i=0;i<3;i++)
        if(!isfinite(v.oldAngles[i])||!isfinite(v.angularVelocity[i])||
           !isfinite(v.localVelocity[i])||!isfinite(v.velocity[i]))return 0;
    __asm fnsave env
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearMx
    ok=C1VD14_BeginBody(d,&v,q,&motion);
    __asm ldmxcsr mx
    __asm frstor env
    if(!ok)return 0;
    *staged=v;*out=motion;
    return 1;
}

/* GAME 3D8A9..3DA75. Speed and the two sound weights are separate.
 * Idle coasting and a held reverse command have different sound targets. */
static float C1VD14_Blend(float value,float target){
    float error=target-value,step=error*0.2f;
    return fabs(error)>0.001f&&fabs(step)<=fabs(error)?value+step:target;
}
__declspec(noinline) static void C1VD14_FinishBody(const C1VD14Motion *motion,const C1V14Record *v,
                                                   float local[3],float blend[2]){
    for(unsigned i=0;i<3;i++){
        const float *a=motion->axis[i],*w=v->velocity;
        local[i]=(float)((double)w[2]*a[2]+(double)w[1]*a[1]+(double)w[0]*a[0]);
    }
    blend[0]=C1VD14_Blend(v->soundBlend[0],motion->throttle?0.0f:1.0f);
    blend[1]=C1VD14_Blend(v->soundBlend[1],motion->throttle?1.0f:0.0f);
}
static int C1VD14_Finish(const C1VD14Motion *motion,C1V14Record *v,float *speed){
    unsigned char env[108];uint32_t mx,nearMx=0x1f80;unsigned short cw=0x027f;
    float local[3],blend[2];
    if(!motion||!v||!speed||C1V14_Overlap(motion,sizeof(*motion),v,sizeof(*v))||
       C1V14_Overlap(speed,sizeof(*speed),v,sizeof(*v))||
       C1V14_Overlap(speed,sizeof(*speed),motion,sizeof(*motion))||
       (unsigned)motion->throttle>1)return 0;
    for(unsigned i=0;i<2;i++)if(!(v->soundBlend[i]>=0&&v->soundBlend[i]<=1))return 0;
    __asm fnsave env
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearMx
    C1VD14_FinishBody(motion,v,local,blend);
    __asm ldmxcsr mx
    __asm frstor env
    for(unsigned i=0;i<3;i++)if(!isfinite(local[i]))return 0;
    memcpy(v->localVelocity,local,sizeof(local));
    memcpy(v->soundBlend,blend,sizeof(blend));
    *speed=fabsf(local[0]);
    return 1;
}
#endif

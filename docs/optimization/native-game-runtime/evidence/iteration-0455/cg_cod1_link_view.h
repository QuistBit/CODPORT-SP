#ifndef CG_COD1_LINK_VIEW_H
#define CG_COD1_LINK_VIEW_H
#include <stdint.h>
#include "bg_cod1_entity_link_math.h"

/* A and B have already been selected by prediction. B has been copied
 * into the predicted state. The caller retains command and teleport policy. */
static float C1LV_Lerp(float a,float b,float fraction){
    return (float)((double)a+((double)b-a)*fraction);
}
static float C1LV_Turn(float a,float b,float fraction){
    if((double)b-a>180)b-=360;
    if((double)b-a< -180)b+=360;
    return C1LV_Lerp(a,b,fraction);
}
static int C1LV_Pair(playerState_t *ps,const playerState_t *a,int ta,int tb,int now){
    int i,cycle;
    float f;
    if(ps->cod1LinkMode!=1 && ps->cod1LinkMode!=5)return 0;
    if(tb<=ta)return 1;
    f=(float)((int64_t)now-ta)/(float)((int64_t)tb-ta);
    cycle=ps->bobCycle;
    if(cycle<a->bobCycle)cycle+=256;
    double step=(double)(cycle-a->bobCycle)*f;
    if(!isfinite(step) || step>2147483391.0 || step< -2147483648.0)return -1;
    ps->bobCycle=a->bobCycle+(int)step;
    for(i=0;i<3;i++){
        ps->origin[i]=C1LV_Lerp(a->origin[i],ps->origin[i],f);
        ps->velocity[i]=C1LV_Lerp(a->velocity[i],ps->velocity[i],f);
        ps->viewangles[i]=C1LV_Turn(a->viewangles[i],ps->viewangles[i],f);
        ps->cod1LinkAngles[i]=C1LV_Turn(a->cod1LinkAngles[i],ps->cod1LinkAngles[i],f);
    }
    return 1;
}

/* Per CGAME instance. Zero initialization means that no eligible view
 * has yet consumed an orientation. Not part of PS or the GAME graph. */
typedef struct {
    float inverse[9];
    int primed;
} c1lvHistory_t;
typedef void (*c1lvReturn_t)(void *,const float *);
static int C1LV_Axis(const float a[3],float m[9]){
    const float rad=0.01745329238474369f;
    float p,y,r,sp,cp,sy,cy,sr,cr,rs,cs;
    if(!C1EL_Finite(a,3))return 0;
    p=a[0]*rad;y=a[1]*rad;r=a[2]*rad;
    sp=(float)sin(p);cp=(float)cos(p);sy=(float)sin(y);cy=(float)cos(y);
    sr=(float)sin(r);cr=(float)cos(r);
    rs=sr*sp;cs=cr*sp;
    m[0]=cp*cy;m[1]=cp*sy;m[2]=-sp;
    m[3]=(float)((double)rs*cy-(double)cr*sy);
    m[4]=(float)((double)cr*cy+(double)rs*sy);
    m[5]=sr*cp;
    m[6]=(float)((double)cs*cy+(double)sr*sy);
    m[7]=(float)((double)cs*sy-(double)sr*cy);
    m[8]=cr*cp;
    return 1;
}
static void C1LV_Product(const float a[9],const float b[9],float out[9]){
    int i,j;
    for(i=0;i<3;i++)for(j=0;j<3;j++){
        double x=(double)a[3*i]*b[j],y=(double)a[3*i+1]*b[j+3],z=(double)a[3*i+2]*b[j+6];
        out[3*i+j]=(float)(j?(y+z)+x:(i==2?(x+z)+y:(x+y)+z));
    }
}
/* Native flags are separate controlled input until their source has
 * been identified. No numeric reinterpretation of RTCW eFlags here.
 * The return service must synchronously copy three floats. */
static int C1LV_View(c1lvHistory_t *history,playerState_t *ps,unsigned nativeFlags,
                     c1lvReturn_t submit,void *context){
    float current[9],inverse[9],delta[9],camera[9],composed[12]={0};
    float angles[3],cmd[3],local[3];
    int i,j;
    if(!history || !ps || !C1LV_Axis(ps->cod1LinkAngles,current))return -1;
    for(i=0;i<3;i++)for(j=0;j<3;j++)inverse[i*3+j]=current[j*3+i];
    if(ps->cod1LinkMode!=1 || (nativeFlags&0x2c000u)){
        memcpy(history->inverse,inverse,sizeof(inverse));
        return 0;
    }
    if(!submit || !C1LV_Axis(ps->viewangles,camera))return -1;
    C1LV_Product(history->primed?history->inverse:inverse,current,delta);
    C1LV_Product(camera,delta,composed);
    if(!C1EL_Angles(composed,angles))return -1;
    C1LV_Product(camera,inverse,composed);
    if(!C1EL_Angles(composed,local))return -1;
    memcpy(history->inverse,inverse,sizeof(inverse));
    history->primed=1;
    ps->viewangles[0]=angles[0];ps->viewangles[1]=angles[1];
    for(i=0;i<3;i++)cmd[i]=ps->viewangles[i]-(float)ps->delta_angles[i]*(360.0f/65536.0f);
    submit(context,cmd);
    ps->viewangles[2]=-local[2];
    return 1;
}
#endif

#ifndef BG_COD1_VEHICLE_GROUND14_H
#define BG_COD1_VEHICLE_GROUND14_H
#include "bg_cod1_vehicle_controller14.h"

/* GAME 3BF50. Input is a staged controller, never a published owner.
 * The wheel retains its vertical speed on a drop and catches on a rise.
 * The trace supplies the true contact point (or the trace end on a miss). */
static int C1VW14_Contact(C1V14Record *v,int type,unsigned wheel,int falling,
                          const float hit[3],float fraction,uint32_t flags,float point[3]){
    float speed,z;
    if (!v || !hit || !point || wheel>=(unsigned)C1V14_Wheels(type) || !isfinite(hit[0]) ||
        !isfinite(hit[1]) || !isfinite(hit[2]) ||
        !C1V14_WheelContact(type,wheel,fraction,flags,&v->wheelSurface[wheel])) return 0;
    speed=0;
    z=hit[2];
    if (falling) {
        speed=v->wheelA[wheel]-40.0f;
        z=(float)((double)speed*0.050000000745058059692+v->wheelB[wheel]);
        if (!isfinite(z) || !isfinite(speed)) return 0;
        if (z<hit[2]) { z=hit[2];speed=0; }
    }
    v->wheelA[wheel]=speed;
    v->wheelB[wheel]=z;
    point[0]=hit[0];point[1]=hit[1];point[2]=z;
    return 1;
}
static void C1VW14_Cross(const float *a,const float *b,float *c){
    for (unsigned i=0;i<3;i++) {
        unsigned j=(i+1)%3,k=(i+2)%3;
        c[i]=(float)((double)a[j]*b[k]-(double)a[k]*b[j]);
    }
}
static int C1VW14_Unit(float *v){
    float square=(float)((double)v[0]*v[0]+(double)v[1]*v[1]+(double)v[2]*v[2]);
    float len=(float)sqrt((double)square),inverse;
    if (!(len>0) || !isfinite(len)) return 0;
    inverse=1.0f/len;
    for (unsigned i=0;i<3;i++) v[i]*=inverse;
    return 1;
}
/* GAME 3C298 uses FL, FR, BL, BR for both chassis. The two middle
 * contacts of type 1 constrain suspension travel after the corners in
 * 3C528..3C6CB. They do not change the direction of the plane. */
static int C1VW14_Plane(const float p[][3],int type,float travel,const float origin[3],
                        float axis[3][3],float *height){
    float right[3],forward[3],normal[3],distance=0;
    unsigned i,count=(unsigned)C1V14_Wheels(type);
    if (!p || !origin || !axis || !height || !count || !isfinite(travel) || travel<0) return 0;
    for (i=0;i<3;i++) {
        right[i]=(p[3][i]+p[1][i])*0.5f-(p[2][i]+p[0][i])*0.5f;
        forward[i]=(p[0][i]+p[1][i])*0.5f-(p[2][i]+p[3][i])*0.5f;
    }
    if (!C1VW14_Unit(right) || !C1VW14_Unit(forward)) return 0;
    C1VW14_Cross(right,forward,normal);
    if (!isfinite(normal[2]) || normal[2]==0) return 0;
    for (i=0;i<count;i++) {
        float d=(float)((double)normal[0]*p[i][0]+(double)normal[2]*p[i][2]+(double)normal[1]*p[i][1]);
        if(!isfinite(d))return 0;
        /* The first contact stores the two lateral products before
         * summation. The remaining contacts use the full dot product. */
        if (!i) {
            float x=normal[0]*p[i][0],y=normal[1]*p[i][1];
            distance=(float)((double)normal[2]*p[i][2]+x+y);
        }
        else if (d-distance>travel) distance=d-travel;
    }
    C1VW14_Cross(normal,axis[0],axis[1]);
    if (!C1VW14_Unit(axis[1])) return 0;
    C1VW14_Cross(axis[1],normal,axis[0]);
    if (!C1VW14_Unit(axis[0])) return 0;
    *height=(float)((distance-((double)normal[0]*origin[0]+(double)normal[1]*origin[1]))/normal[2]);
    return isfinite(*height);
}
static int C1VW14_Settle(C1V14Record *r,const float angles[3],float height,int initial){
    if (!isfinite(height)) return 0;
    r->origin[2]=height;
    for (unsigned i=0;i<3;i++) {
        float delta;
        if (!isfinite(angles[i]) || !isfinite(r->oldAngles[i])) return 0;
        if (i!=1) {
            float a;
            if (!C1VC14_Smooth(angles[i],r->oldAngles[i],6.0f,&a)) return 0;
            r->angles[i]=a< -60 ? -60 : a>60 ? 60 : a;
        }
        if (!C1VC14_Difference(r->angles[i],r->oldAngles[i],&delta)) return 0;
        r->angularVelocity[i]=delta*20.0f;
    }
    if (initial) {
        memcpy(r->oldOrigin,r->origin,sizeof(r->origin));
        memcpy(r->oldAngles,r->angles,sizeof(r->angles));
    }
    return 1;
}
#endif

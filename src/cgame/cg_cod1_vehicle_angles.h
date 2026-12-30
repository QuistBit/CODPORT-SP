/* Shared by the single-model and assembled vehicle paths. */
#ifndef CG_COD1_VEHICLE_ANGLES_H
#define CG_COD1_VEHICLE_ANGLES_H
#include "../qcommon/cod1_vehicle_bone14.h"
static int CG_VehicleAngles(const centity_t *cent,float *angles,float *gun){
    const entityState_t *a=&cent->currentState,*b=&cent->nextState;
    int k,blend=cent->interpolate&&cg.nextSnap&&cg.nextSnap->serverTime>cg.snap->serverTime&&
        b->number==a->number&&b->modelindex==a->modelindex&&b->eType==a->eType&&
        b->density==a->density&&b->effect1Time==a->effect1Time&&
        b->effect2Time==a->effect2Time&&b->effect3Time==a->effect3Time;
    if(a->origin2[1]!=0||a->cod1TurretAngles[2]!=0||
       (blend&&(b->origin2[1]!=0||b->cod1TurretAngles[2]!=0)))return 0;
    angles[1]=0;gun[2]=0;
    for(k=0;k<4;k++){
        int i=k<2?2*k:k-2;
        float *out=k<2?angles:gun;
        float from=k<2?a->origin2[i]:a->cod1TurretAngles[i],to;
        if(!(from>=-3600&&from<=3600))return 0;
        if(!blend){out[i]=from;continue;}
        to=k<2?b->origin2[i]:b->cod1TurretAngles[i];
        if(!(to>=-3600&&to<=3600))return 0;
        /* 2FF40 stores each wrapped endpoint before interpolation. */
        if((double)to-from>180)to=(float)((double)to-360);
        if((double)to-from< -180)to=(float)((double)to+360);
        out[i]=(float)((double)from+((double)to-from)*cg.frameInterpolation);
    }
    return 1;
}
#endif

#ifndef COD1_VEHICLE_BONE14_H
#define COD1_VEHICLE_BONE14_H
#include "cod1_actor_bone14.h"
#include "cod1_native_turret_control.h"

/* GAME 3F41A/473/4DD and CGAME 15B27/15C2C/15C72 set ordinary local
 * rotations. Each has a zero translation delta. The hierarchy adds the
 * authored pivots and parent rotations, including intermediate bones. */
static int C1VB14_Rotation(const float angles[3],c1ab14Accumulator_t *out){
    float zero[3]={0},value[8];
    c1ab14Accumulator_t a={0};
    if(!angles||!out||!C1NTC_Compute(angles,zero,value))return 0;
    memcpy(a.q,value,sizeof(a.q));
    a.weight=1;
    *out=a;
    return 1;
}
static int C1VB14_Body(const float angles[3],c1ab14Accumulator_t *out){
    return angles&&angles[1]==0&&C1VB14_Rotation(angles,out);
}
static int C1VB14_Turret(const float gun[3],c1ab14Accumulator_t *out){
    float yaw[3]={0};
    if(!gun||gun[2]!=0)return 0;
    yaw[1]=gun[1];
    return C1VB14_Rotation(yaw,out);
}
static int C1VB14_Barrel(const float gun[3],c1ab14Accumulator_t *out){
    float pitch[3]={0};
    if(!gun||gun[2]!=0)return 0;
    pitch[0]=gun[0];
    return C1VB14_Rotation(pitch,out);
}
#endif

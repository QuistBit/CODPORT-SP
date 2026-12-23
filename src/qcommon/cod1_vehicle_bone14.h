#ifndef COD1_VEHICLE_BONE14_H
#define COD1_VEHICLE_BONE14_H
#include "cod1_actor_bone14.h"
#include "cod1_native_turret_control.h"

/* GAME 3F41A and CGAME 15B27 set the ordinary local rotation of tag_body,
 * unlike a placed gun's control rotation. Both use a zero translation
 * delta. The hierarchy adds the authored pivot and parent rotation. */
static int C1VB14_Body(const float angles[3],c1ab14Accumulator_t *out){
    float zero[3]={0},value[8];
    c1ab14Accumulator_t a={0};
    if(!angles||!out||angles[1]!=0||!C1NTC_Compute(angles,zero,value))return 0;
    memcpy(a.q,value,sizeof(a.q));
    a.weight=1;
    *out=a;
    return 1;
}
#endif

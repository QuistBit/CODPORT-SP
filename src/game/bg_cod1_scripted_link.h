/* E0459. Pure numeric operations. GAME supplies an authenticated normal
 * record and row transforms for the same live edge. These functions never
 * fetch a pose, consume a clip, advance a cursor or publish an entity. */
#ifndef C1EL_SCRIPTED_RECORD_H
#define C1EL_SCRIPTED_RECORD_H
#include "bg_cod1_entity_link_math.h"
#include "../qcommon/cod1_actor_scripted_record14.h"

typedef struct {
    c1asr14Pose_t pose;
    float local[12];
} c1elFollow_t;

/* The input pose already includes the corrections for this GAME update.
 * The bind-time reference is immutable. 45280 reads the parent again
 * after the world angles have been written and converted back to axes. */
static int C1EL_FollowRecord(const c1asr14Pose_t *pose,const float reference[12],
        const float parent[12],const float rebind[12],c1elFollow_t *out) {
    c1elFollow_t next;
    float delta[12],base[12],world[12];
    if (!pose || !reference || !parent || !rebind || !out ||
        C1ASR14_Overlap(pose,sizeof(*pose),out,sizeof(*out)) ||
        C1ASR14_Overlap(reference,48,out,sizeof(*out)) ||
        C1ASR14_Overlap(parent,48,out,sizeof(*out)) ||
        C1ASR14_Overlap(rebind,48,out,sizeof(*out)) ||
        !C1EL_Multiply(reference,parent,delta) ||
        !C1EL_Frame(pose->origin,pose->angles,base) ||
        !C1EL_Multiply(base,delta,world) ||
        !C1EL_Angles(world,next.pose.angles)) return 0;
    memcpy(next.pose.origin,world+9,12);
    if (!C1EL_Bind(rebind,0,next.pose.origin,next.pose.angles,next.local,NULL))return 0;
    *out=next;
    return 1;
}

/* Signed correction angles, unlike the absolute angles of a world pose.
 * 10E20 takes pitch/yaw from EA30. Resolve roll on the rotated second axis. */
static int C1EL_SignedCorrection(const float m[12],float a[3]) {
    const double deg=57.29577951308232, rad=0.017453292519943295;
    float h,s,c,x,y,z,alpha;
    if (!C1EL_Finite(m,9))return 0;
    if (m[0]==0 && m[1]==0) {
        a[1]=0;
        a[0]=m[2]>0?-90.f:90.f;
    } else {
        a[1]=(float)(atan2((double)m[1],m[0])*deg);
        h=(float)sqrt((double)m[0]*m[0]+(double)m[1]*m[1]);
        a[0]=(float)(-atan2((double)m[2],h)*deg);
    }
    C1ASM14_SinCos((float)(-a[1]*rad),&s,&c);
    x=(float)((double)c*m[3]-(double)s*m[4]);
    y=(float)((double)s*m[3]+(double)c*m[4]);
    C1ASM14_SinCos((float)(-a[0]*rad),&s,&c);
    z=(float)((double)c*m[5]-(double)s*x);
    x=(float)((double)c*x+(double)s*m[5]);
    h=(float)sqrt((double)x*x+(double)y*y);
    alpha=h==0?(z>0?-90.f:90.f):(float)(-atan2((double)z,h)*deg);
    a[2]=y<0?(alpha<0?alpha+180.f:alpha-180.f):-alpha;
    return C1EL_Finite(a,3);
}

/* 44D70 preserves the remaining lifetime, including a zero clip waiting
 * for retirement. Stage a copy so a bad transform never partly detaches. */
static int C1EL_DetachRecord(c1asr14Record_t *record,const float reference[12],
        const float parent[12]) {
    c1asr14Record_t next;
    float delta[12],base[12],result[12],inverse[12],tmp[12],angles[12];
    const float zero[3]={0};
    int j;
    if (!C1ASR14_Record(record) || !reference || !parent ||
        C1ASR14_Overlap(record,sizeof(*record),reference,48) ||
        C1ASR14_Overlap(record,sizeof(*record),parent,48) ||
        !C1EL_Multiply(reference,parent,delta))return 0;
    memcpy(&next,record,sizeof(next));
    memcpy(base,record->matrix,36);
    memcpy(base+9,record->origin,12);
    if (!C1EL_Multiply(base,delta,result))return 0;
    memcpy(next.matrix,result,36);
    memcpy(next.origin,result+9,12);
    for(j=0;j<3;j++) {
        const float *v=record->positionCorrection;
        next.positionCorrection[j]=(float)((double)v[0]*delta[j]+
                (double)v[1]*delta[3+j]+(double)v[2]*delta[6+j]);
    }
    memcpy(delta+9,zero,12);
    if (!C1EL_Inverse(delta,inverse) ||
        !C1EL_Frame(zero,record->angleCorrection,angles) ||
        !C1EL_Multiply(inverse,angles,tmp) || !C1EL_Multiply(tmp,delta,result) ||
        !C1EL_SignedCorrection(result,next.angleCorrection) ||
        !C1ASR14_Record(&next))return 0;
    memcpy(record,&next,sizeof(next));
    return 1;
}
#endif

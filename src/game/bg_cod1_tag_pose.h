/* Private paired c1t v2. A one-shot effect samples the resolved world tag
 * in GAME at emission. No client lookup of a possibly recycled entity, no
 * viewmodel substitution and no persistent attachment. Keep v1 intact. */
#ifndef BG_COD1_TAG_POSE_H
#define BG_COD1_TAG_POSE_H
#include "bg_cod1_tag_fx.h"
#include <math.h>

#define COD1_TAG_POSE_ARGC (COD1_TAG_FX_ARGC+1)
#define COD1_TAG_POSE_DIGITS (12*8)
#define COD1_TAG_POSE_CAPACITY (COD1_TAG_FX_COMMAND_CAPACITY+1+COD1_TAG_POSE_DIGITS)

typedef struct {
    float basis[3][3];
    float origin[3];
} cod1TagPose_t;

/* Same unit, handedness and orthogonality contract as the EFX consumer.
 * Reject invalid frames before they can consume a replay sequence. */
static int CT_PoseValid(const cod1TagPose_t *pose) {
    double dot,det;
    const float (*a)[3];
    int i,j,k;
    if(!pose)return 0;
    a=pose->basis;
    for(i=0;i<3;i++) {
        if(!CQ_Finite(pose->origin[i]))return 0;
        for(j=0;j<3;j++)if(!CQ_Finite(a[i][j]))return 0;
    }
    for(i=0;i<3;i++)for(j=i;j<3;j++) {
        dot=0;
        for(k=0;k<3;k++)dot+=(double)a[i][k]*a[j][k];
        if(fabs(dot-(i==j?1.0:0.0))>0.001)return 0;
    }
    det=(double)a[0][0]*((double)a[1][1]*a[2][2]-(double)a[1][2]*a[2][1])
       -(double)a[0][1]*((double)a[1][0]*a[2][2]-(double)a[1][2]*a[2][0])
       +(double)a[0][2]*((double)a[1][0]*a[2][1]-(double)a[1][1]*a[2][0]);
    return fabs(det-1.0)<=0.001;
}
static int CT_EncodePose(char *out,size_t capacity,const cod1TagFx_t *event,
    const cod1TagPose_t *pose) {
    char text[COD1_TAG_POSE_CAPACITY];
    size_t n,i;
    float value;
    if(!out || !CT_PoseValid(pose) || !CT_EncodeCommand(text,sizeof(text),event))return 0;
    n=strlen(text);
    if(capacity<n+2+COD1_TAG_POSE_DIGITS)return 0;
    text[4]='2';text[n++]=' ';
    for(i=0;i<12;i++) {
        value=i<9?pose->basis[i/3][i%3]:pose->origin[i-9];
        CQ_WriteHex(text+n,8,CQ_FloatBits(value));n+=8;
    }
    text[n++]=0;
    memcpy(out,text,n);
    return 1;
}
static int CT_DecodePose(int argc,const char *const *argv,
    cod1TagFx_t *out,cod1TagPose_t *pose) {
    const char *args[COD1_TAG_FX_ARGC],*src;
    cod1TagFx_t event;
    cod1TagPose_t sample;
    char field[9];
    uint64_t bits;
    int i;
    if(!out || !pose || !argv || argc!=COD1_TAG_POSE_ARGC ||
       !argv[1] || strcmp(argv[1],"2") || !argv[COD1_TAG_FX_ARGC])return 0;
    src=argv[COD1_TAG_FX_ARGC];
    for(i=0;i<COD1_TAG_POSE_DIGITS;i++)if(!src[i])return 0;
    if(src[i])return 0;
    for(i=0;i<COD1_TAG_FX_ARGC;i++)args[i]=argv[i];
    args[1]="1";
    if(!CT_DecodeCommand(COD1_TAG_FX_ARGC,args,&event))return 0;
    field[8]=0;
    for(i=0;i<12;i++) {
        memcpy(field,src+i*8,8);
        if(!CQ_ParseHex(field,8,&bits))return 0;
        if(i<9)sample.basis[i/3][i%3]=CQ_FloatFromBits((uint32_t)bits);
        else sample.origin[i-9]=CQ_FloatFromBits((uint32_t)bits);
    }
    if(!CT_PoseValid(&sample))return 0;
    *out=event;*pose=sample;
    return 1;
}
#endif

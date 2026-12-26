#ifndef BG_COD1_ACTOR_PATH_STEP14_H
#define BG_COD1_ACTOR_PATH_STEP14_H
#include "bg_cod1_path_delta.h"
#include "bg_cod1_actor_immediate14.h"
#include "bg_cod1_actor_body_turn14.h"
#include "bg_cod1_actor_orientation14.h"

/* A path-following Actor keeps ten direction samples. The saved vectors
 * already carry the weight at the last visit. Age them before adding the
 * next sample, preserving the original circular order and float stores. */
typedef struct {
 unsigned next;
 float direction[10][2];
} C1PathHeading;
typedef struct {
 unsigned char path[C1PF_BYTES];
 C1PathHeading history;
 float delta[3],heading,step;
} C1PathStep;

static int C1PathHeadingYaw(C1PathHeading*h,const unsigned char*p,float length,float*yaw){
 float v[2],sum[2]={0,0},k=(float)(((double)length*20.0-95.0)/95.0);
 unsigned i,d,s;
 if(!h||!p||!yaw||h->next>=10||!isfinite(k))return 0;
 if(k<0)k=0;if(k>1)k=1;
 for(d=0;d<2;d++)v[d]=(float)((1.0-k)*C1PFFloat(p,0x398+d*4)+(double)k*C1PFFloat(p,0x3a4+d*4));
 if(k>0&&k<1)C1PFNormalize2(v);
 s=h->next;memcpy(h->direction[s],v,sizeof(v));h->next=(s+1)%10;
 for(i=0;i<10;i++){
  for(d=0;d<2;d++){
   float*x=&h->direction[s][d];
   if(!isfinite(*x)||fabsf(*x)>1.00001f)return 0;
   if(i)*x=(float)((double)*x*(10-i)/(11-i));
   sum[d]+=*x;
  }
  s=(s+9)%10;
 }
 if(sum[0]==0&&sum[1]==0)return 0;
 {
  float angle=(float)(atan2((double)sum[1],(double)sum[0])*57.2957763671875);
  if(angle<0)angle+=360;
  *yaw=(float)((unsigned)((double)angle*182.0444488525390625)&65535u)*(360.0f/65536.0f);
 }
 return 1;
}
/* 61600 passes the 4FE50 contact decision straight to 629C0 as
 * skipTrace. A live Actor tail uses a target-only probe, a player tail
 * the extended capsule mask. Neither case retires the path budget. */
typedef struct {
 int skipTrace,passedIsActor;
 c1mmp14Query_t query;
 C1PRContact contact;
 void*ctx;
} C1PathStepTrace;
static int C1PathStepInner(C1PathStep*out,const unsigned char*p,const C1PathHeading*h,
 const float*position,const float*root,C1PathStepTrace trace){
 C1PathStep v;
 if(!out||!h||!root||!C1MMP14_Vec(root)||!C1PFData(p,position)||
    C1PSOverlap(out,sizeof(*out),p,C1PF_BYTES)||C1PSOverlap(out,sizeof(*out),h,sizeof(*h))||
    C1PSOverlap(out,sizeof(*out),position,12)||C1PSOverlap(out,sizeof(*out),root,12))return 0;
 v.history=*h;
 v.step=(float)sqrt((double)root[0]*root[0]+(double)root[1]*root[1]);
 if(!isfinite(v.step)||v.step>10000||C1PFUpdate(v.path,p,position,trace.skipTrace,0,trace.passedIsActor,
   trace.query,trace.contact,trace.ctx)!=1)return 0;
 C1PNDeltaRaw(v.delta,v.path,v.step);
 if(!C1MMP14_Vec(v.delta)||!C1PathHeadingYaw(&v.history,v.path,v.step,&v.heading))return 0;
 *out=v;return 1;
}
static int C1PathStepPrepare(C1PathStep*out,const unsigned char*p,const C1PathHeading*h,
 const float*position,const float*root,C1PathStepTrace trace){
#if defined(_MSC_VER) && defined(_M_IX86)
 unsigned char saved[108],discard[108];unsigned mx,nearMx=0x1f80;unsigned short cw=0x027f;int ok;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1PathStepInner(out,p,h,position,root,trace);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
 return ok;
#else
 return 0;
#endif
}
#endif

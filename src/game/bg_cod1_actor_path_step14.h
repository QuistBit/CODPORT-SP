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
 int retainFacing,traverse;
} C1PathStep;

/* 552C0 reads the ten aged samples in physical order. The cursor
 * controls insertion and ageing only. Summing from the newest slot can
 * change even the quadrant when two opposite directions cancel. */
static int C1PathReadHeading(const C1PathHeading*h,const unsigned char*p,int category,
 float previous,float*yaw,int*retain){
 float sum[2]={0,0};
 int count,keep=0;
 unsigned i,d;
 if(!h||!p||!yaw||!retain||h->next>=10)return 0;
 count=C1PFShort(p,0x380);
 if(count<0||count>32||(category!=1&&category!=7))return 0;
 *retain=1;*yaw=0;
 if(!count)return 1;
 if(category==1&&(p[0x3b8]&1)){
  float distance=C1PFFloat(p,0x3ac);
  if(!isfinite(distance)||distance<0)return 0;
  /* The step still reports the route heading when the final-leg
   * flag prevents publishing it as the Actor's new orientation. */
  keep=distance<60;
 }
 for(i=0;i<10;i++)for(d=0;d<2;d++){
  float v=h->direction[i][d];
  if(!isfinite(v)||fabsf(v)>1.00001f)return 0;
  sum[d]+=v;
 }
 if(!sum[0]&&!sum[1])return 1;
 if(category==7){
  float current[2]={0,previous};
  c1ao14Result_t look;
  if(!C1AO14_Apply(current,NULL,0,&look))return 0;
  C1PFNormalize2(sum);
  if((double)sum[0]*look.forward[0]+(double)sum[1]*look.forward[1]>=.9f)return 1;
 }
 /* Divide by the float value of pi before the angle store. Rounding
  * the degrees/radian factor first loses one unit even at 90 degrees. */
 {
  float angle=(float)(atan2((double)sum[1],(double)sum[0])*180.0/3.14159265358979323846f);
  if(angle<0)angle+=360;
  *yaw=(float)((unsigned)((double)angle*182.0444488525390625)&65535u)*(360.0f/65536.0f);
 }
 *retain=keep;return 1;
}

/* Mode 2 with no travel step. Category 7 can turn on the retained
 * history, without advancing it. The other root modes keep all angles. */
static int C1PathHeldHeading(const C1PathHeading*h,const unsigned char*p,int category,float angles[3]){
#if defined(_MSC_VER) && defined(_M_IX86)
 unsigned char saved[108],discard[108];unsigned mx,nearMx=0x1f80;unsigned short cw=0x027f;
 float yaw;
 int ok,retain;
 if(!angles||!C1MMP14_Vec(angles)||category<2||category>8)return 0;
 if(category!=7)return 1;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1PathReadHeading(h,p,category,angles[2],&yaw,&retain);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
 if(ok&&!retain){angles[0]=0;angles[1]=angles[2]=yaw;}
 return ok;
#else
 (void)h;(void)p;(void)category;(void)angles;return 0;
#endif
}
static int C1PathHeadingYaw(C1PathHeading*h,const unsigned char*p,float length,float*yaw,int*retain){
 float v[2],k=(float)(((double)length*20.0-95.0)/95.0);
 unsigned i,d,s;
 if(!h||!p||!yaw||!retain||h->next>=10||!isfinite(k))return 0;
 if(k<0)k=0;if(k>1)k=1;
 for(d=0;d<2;d++)v[d]=(float)((1.0-k)*C1PFFloat(p,0x398+d*4)+(double)k*C1PFFloat(p,0x3a4+d*4));
 if(k>0&&k<1)C1PFNormalize2(v);
 s=h->next;memcpy(h->direction[s],v,sizeof(v));h->next=(s+1)%10;
 for(i=0;i<10;i++){
  for(d=0;d<2;d++){
   float*x=&h->direction[s][d];
   if(!isfinite(*x)||fabsf(*x)>1.00001f)return 0;
   if(i)*x=(float)((double)*x*(10-i)/(11-i));
  }
  s=(s+9)%10;
 }
 return C1PathReadHeading(h,p,1,0,yaw,retain);
}
static void C1PathStepFacing(const C1PathStep*plan,float pitch,float yaw,float body,float*base){
 if(plan->retainFacing){base[0]=pitch;base[1]=yaw;base[2]=body;}
 else{base[0]=0;base[1]=base[2]=plan->heading;}
}
/* 55840 dispatches face motion to the alternate triple at +138.
 * A travel step already computed this frame's 552C0 direction. Reuse
 * it once. Never publish it in the inactive triple at +124. */
static int C1PathMotionFacing(const C1PathStep*plan,int category,float pitch,float yaw,float copy,
 float alternate[3],float base[3],float*desired){
 if(!plan||!alternate||!base||!desired||!isfinite(pitch)||!isfinite(yaw)||!isfinite(copy)||
    !C1MMP14_Vec(alternate))return 0;
 if(category==1){
  if(!isfinite(plan->heading))return 0;
  C1PathStepFacing(plan,alternate[0],alternate[1],alternate[2],alternate);
 }else if(category!=7||!C1PathHeldHeading(&plan->history,plan->path,category,alternate))return 0;
 base[0]=pitch;base[1]=yaw;base[2]=copy;*desired=alternate[2];return 1;
}
/* 61600 passes the 4FE50 contact decision straight to 629C0 as
 * skipTrace. A live Actor tail uses a target-only probe, a player tail
 * the extended capsule mask. Neither case retires the path budget. */
typedef struct {
 int skipTrace,passedIsActor;
 c1mmp14Query_t query;
 C1PRContact contact;
 void*ctx;
 int (*extend)(void*,const unsigned char*,const float*,unsigned char*);
} C1PathStepTrace;
/* 52BE2. 0x40 selects the final approach. The test uses the XY
 * displacement to the indexed path point, independent of stride,
 * elevation, turn direction and the cached distance. Keep the sum at
 * 53 bits when comparing with the single-precision squared threshold.
 * Return the positive index for the GAME script/state transaction. */
static int C1PathTraverseArrival(const unsigned char*p,const float*position,float*delta){
 const int lower=C1PFShort(p,0x386);
 float x,y,z;
 if(lower<=0||lower>=32||lower>=C1PFShort(p,0x380)||!(p[0x3b8]&0x40))return 0;
 x=(float)((double)C1PFFloat(p,28*lower)-position[0]);
 y=(float)((double)C1PFFloat(p,28*lower+4)-position[1]);
 if((double)x*x+(double)y*y>=.000001f)return 0;
 z=(float)((double)C1PFFloat(p,28*lower+8)-position[2]);
 delta[0]=x;delta[1]=y;delta[2]=z;
 return lower;
}
static int C1PathStepInner(C1PathStep*out,const unsigned char*p,const C1PathHeading*h,
 const float*position,const float*root,C1PathStepTrace trace){
 C1PathStep v;
 if(!out||!h||!root||!C1MMP14_Vec(root)||!C1PFData(p,position)||
    C1PSOverlap(out,sizeof(*out),p,C1PF_BYTES)||C1PSOverlap(out,sizeof(*out),h,sizeof(*h))||
    C1PSOverlap(out,sizeof(*out),position,12)||C1PSOverlap(out,sizeof(*out),root,12))return 0;
 v.history=*h;
 v.step=(float)sqrt((double)root[0]*root[0]+(double)root[1]*root[1]);
 if(!isfinite(v.step)||v.step>10000)return 0;
 const int status=C1PFUpdate(v.path,p,position,trace.skipTrace,0,trace.passedIsActor,
                             trace.query,trace.contact,trace.ctx);
 /* 5FA70 asks for another search at the last quarter of a truncated
  * route. Its result already contains the new lookahead. Do not advance
  * the cursor, history or movement budget a second time. */
 if(status==2){
  if(!trace.extend||!trace.extend(trace.ctx,p,position,v.path)||!C1PFData(v.path,position))return 0;
 }else if(status!=1)return 0;
 C1PNDeltaRaw(v.delta,v.path,v.step);
 if(!C1MMP14_Vec(v.delta)||!C1PathHeadingYaw(&v.history,v.path,v.step,&v.heading,&v.retainFacing))return 0;
 v.traverse=C1PathTraverseArrival(v.path,position,v.delta);
 if(v.traverse&&!C1MMP14_Vec(v.delta))return 0;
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

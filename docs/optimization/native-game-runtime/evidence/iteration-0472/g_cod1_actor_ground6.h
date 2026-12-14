/* Actor-only state 6 support. Pure plan over a borrowed owner and synchronous
 * capsule provider. Caller owns dispatch, clocks, commit, contents and Link. */
#ifndef G_COD1_ACTOR_GROUND6_H
#define G_COD1_ACTOR_GROUND6_H
#include "bg_cod1_active_prone14.h"
#include "bg_cod1_actor_prone14.h"

typedef struct {
 c1apr14State_t pose;
 int now,base,entry,slot,mode,attached;
 uint32_t mask;
 float origin[3],yaw;
} Ground6Request;
typedef struct {
 float start[3],mins[3],maxs[3],end[3];
 int slot;
 uint32_t mask;
} Ground6Capsule;
typedef struct {
 void *owner;
 int (*current)(void *,const Ground6Request *);
 int (*trace)(void *,const Ground6Capsule *,c1ap14Trace_t *);
} Ground6Provider;
typedef struct {
 c1apr14State_t pose;
 int setTimers,phase,next,deadline,relink;
} Ground6Plan;
typedef struct {
 const Ground6Request *live;
 Ground6Request in;
 Ground6Provider api;
} Ground6Borrow;

static void Ground6FP(void){
 const unsigned short cw=0x027f;
 uint32_t mx=0x1f80;
 __asm fninit
 __asm fldcw cw
 __asm ldmxcsr mx
}
static int Ground6Current(Ground6Borrow *b){
 int ok=b->api.current(b->api.owner,b->live);
 Ground6FP();
 return ok&&!memcmp(b->live,&b->in,sizeof(b->in));
}
static int Ground6Point(const float *p){
 for(int i=0;i<3;i++)if(!(p[i]>=-1048576&&p[i]<=1048576))return 0;
 return 1;
}
static int Ground6Trace(Ground6Borrow *b,const float start[3],const float end[3],
                        int large,c1ap14Trace_t *hit){
 float radius=large?15.f:4.f;
 Ground6Capsule q={{0},{-radius,-radius,0},{radius,radius,large?72.f:8.f},{0},
                   b->in.slot,b->in.mask&0xfdff3fffu},sent;
 int ok;
 memcpy(q.start,start,12);memcpy(q.end,end,12);sent=q;
 if(!Ground6Current(b))return 0;
 memset(hit,0xff,sizeof(*hit));
 ok=b->api.trace(b->api.owner,&sent,hit);
 Ground6FP();
 return ok&&Ground6Current(b)&&!memcmp(&q,&sent,sizeof(q))&&hit->startsolid<=1&&
        hit->fraction>=0&&hit->fraction<=1&&Ground6Point(hit->end);
}
static __declspec(noinline) float Ground6Pitch(float *v){
 float result;
 if(!v[0]&&!v[1]&&!v[2])return 0;
 __asm {
  mov esi,v
  call C1AP14_Pitch
  sub esp,4
  fstp dword ptr [esp]
  call C1AP14_AngleNormalize
  add esp,4
  fstp result
 }
 return result;
}
static float Ground6Approach(float old,float target,int angle){
 double diff=(double)target-old,step=angle?6.f:.6f;
 if(angle){
  diff=(float)diff;
  while(diff>180)diff=(float)(diff-360);
  while(diff< -180)diff=(float)(diff+360);
 }
 return diff>step?(float)(old+step):diff< -step?(float)(old-step):target;
}
static int Ground6Sample(Ground6Borrow *b,c1apr14State_t *s){
 const float *o=b->in.origin;
 float top[3]={o[0],o[1],o[2]+30},bottom[3]={o[0],o[1],o[2]-30};
 float center[3],axes[2][2],pitch[2],co,sine,radians,factor;
 uint32_t scale=0x3c8efa35;
 c1ap14Trace_t hit;
 double means[2],offset;
 if(!Ground6Trace(b,top,bottom,0,&hit))return 0;
 memcpy(center,hit.fraction<1?hit.end:bottom,12);
 memcpy(&factor,&scale,4);radians=(float)((double)b->in.yaw*factor);
 __asm {
  fld radians
  fsincos
  fstp co
  fstp sine
 }
 axes[0][0]=co;axes[0][1]=sine;axes[1][0]=sine;axes[1][1]=-co;
 for(int k=0;k<2;k++){
  float points[2][3],v[3];
  for(int j=0;j<2;j++){
   float from[3],to[3];
   for(int t=0;t<2;t++)to[t]=(float)(o[t]+(double)axes[k][t]*(j?-10.9f:10.9f));
   to[2]=top[2];
   if(!Ground6Trace(b,top,to,0,&hit))return 0;
   memcpy(from,hit.end,12);memcpy(to,from,8);to[2]=bottom[2];
   if(!Ground6Trace(b,from,to,0,&hit))return 0;
   memcpy(points[j],!hit.startsolid&&hit.fraction<1?hit.end:center,12);
  }
  for(int t=0;t<3;t++)v[t]=points[0][t]-points[1][t];
  pitch[k]=Ground6Pitch(v);
  means[k]=((double)points[1][2]+center[2]+points[0][2])*(1.f/3.f);
 }
 offset=((float)means[0]+means[1])*.5-o[2];
 if(offset<0){
  bottom[2]=o[2]-1;
  if(!Ground6Trace(b,o,bottom,1,&hit))return 0;
  if(hit.fraction==1)offset=0;
 }
 s->height=b->in.entry?(float)offset:Ground6Approach(s->height,(float)offset,0);
 s->bodyPitch=b->in.entry?pitch[0]:Ground6Approach(s->bodyPitch,pitch[0],1);
 s->feetPitch=b->in.entry?pitch[1]:Ground6Approach(s->feetPitch,pitch[1],1);
 return 1;
}
static int Ground6Build(Ground6Borrow *b,Ground6Plan *p){
 const Ground6Request *r=&b->in;
 c1apr14State_t *s=&p->pose;
 *s=r->pose;
 if(r->now<0||r->now>INT32_MAX-550||r->slot<0||r->slot>=1022||
    (unsigned)r->entry>1||s->start<0||s->start>r->now||
    (int64_t)s->start+s->duration>INT32_MAX||(int64_t)s->start-s->duration>INT32_MAX||
    !(r->yaw>=-65536&&r->yaw<=65536)||!Ground6Point(r->origin)||
    !(s->bodyPitch>=-360&&s->bodyPitch<=360&&s->feetPitch>=-360&&s->feetPitch<=360&&
      s->height>=-1048576&&s->height<=1048576)||!Ground6Current(b))return 0;
 if(r->entry){
  if(r->mode!=8&&!r->attached&&!C1APR14_Active(s,r->now)){
   s->disabled=1;s->start=r->now;s->duration=500;
   s->bodyPitch=s->feetPitch=0;
   if(!Ground6Sample(b,s))return 0;
  }
  p->setTimers=1;p->phase=400;p->next=r->now+50;p->deadline=r->now+550;
 }else{
  if(r->base<0||r->base>r->now)return 0;
  if(s->disabled&&!Ground6Sample(b,s))return 0;
  p->relink=r->now-r->base>=500;
 }
 return Ground6Current(b);
}
static __declspec(noinline) int Ground6Prepare(const Ground6Request *r,
 const Ground6Provider *api,Ground6Plan *out){
 unsigned char saved[108];uint32_t mx;
 Ground6Borrow b;Ground6Plan plan={0};int ok;
 if(!r||!api||!api->current||!api->trace||!out)return 0;
 b.live=r;b.in=*r;b.api=*api;
 __asm fnsave saved
 __asm stmxcsr mx
 Ground6FP();
 ok=Ground6Build(&b,&plan);
 __asm ldmxcsr mx
 __asm frstor saved
 if(ok)*out=plan;
 return ok;
}
#endif

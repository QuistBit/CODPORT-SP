#ifndef BG_COD1_TURRET_TARGET_H
#define BG_COD1_TURRET_TARGET_H
/* R232 bounded script_origin target/control dependency, original GAME
 * 20020F80/21940/213A0/20CA0 and IsFiringTurret20032200.
 * Caller owns current real muzzle, native resource/base transform, entity
 * allocation/epoch, target lifetime and 50ms think scheduling. No mount,
 * current DObj acquisition, GSC binding, shot, animation or sound admission.
 * Includes original mounted height-limit pitch flags 0x100/0x200/0x400.
 * Rejections are atomic. A rejected target clears tracking bit only when
 * explicitly requested; native state/IsFiring is NOT permission to shoot. */
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <limits.h>
typedef struct {float minPitch,maxPitch,minYaw,maxYaw,pitchRate,yawRate;} c1ttConfig_t;
typedef struct {
 float pitch,yaw,pitchCorrection,pitchLimit; /* limit = native private+0x98 */
 uint32_t flags; /* native private+8, valid tracking 0x40 */
 int trackingState; /* native private+4: 0,2,1; IsFiring means !=0 */
 int targetChangedMs,lastTickMs;
 uint64_t targetIdentity;int hasTarget;
 float trackedPoint[3],convergencePoint[3];
} c1ttState_t;
typedef struct {int turretStateChange;int previousState,newState;} c1ttTransition_t;
static int C1TT_Finite(float x,float bound){return x>=-bound&&x<=bound;}
static int C1TT_Config(const c1ttConfig_t *c){return c&&C1TT_Finite(c->minPitch,180)&&C1TT_Finite(c->maxPitch,180)&&C1TT_Finite(c->minYaw,180)&&C1TT_Finite(c->maxYaw,180)&&c->minPitch<=c->maxPitch&&c->minYaw<=c->maxYaw&&c->pitchRate>=0&&c->pitchRate<=360&&c->yawRate>=0&&c->yawRate<=360;}
/* Original wraps only values >180 or <-180; both boundary signs survive. */
static float C1TT_AngleSubtract(float a,float b){float d=a-b;while(d>180)d-=360;while(d< -180)d+=360;return d;}
static int C1TT_State(const c1ttState_t *s){return s&&C1TT_Finite(s->pitch,3600)&&C1TT_Finite(s->yaw,3600)&&C1TT_Finite(s->pitchCorrection,3600)&&s->trackingState>=0&&s->trackingState<=2&&s->targetChangedMs>=0&&s->lastTickMs>=-50&&(!(s->flags&0x200u)||C1TT_Finite(s->pitchLimit,3600));}
static int C1TT_Aim(const c1ttConfig_t *c,const float muzzleWorld[3],const float targetWorld[3],const float baseAngles[3],float desiredPitchYaw[2]){
 float delta[3],horizontal,angles[2];int i;const double radiansToDegrees=57.2957795130823208768;
 if(!C1TT_Config(c)||!muzzleWorld||!targetWorld||!baseAngles||!desiredPitchYaw)return 0;
 for(i=0;i<3;i++){if(!C1TT_Finite(muzzleWorld[i],1000000)||!C1TT_Finite(targetWorld[i],1000000)||!C1TT_Finite(baseAngles[i],3600))return 0;delta[i]=targetWorld[i]-muzzleWorld[i];}
 if(delta[0]==0&&delta[1]==0){angles[0]=delta[2]>0?-90.f:90.f;angles[1]=0;}
 else {horizontal=(float)sqrt((double)delta[0]*delta[0]+(double)delta[1]*delta[1]);angles[0]=(float)(-atan2((double)delta[2],(double)horizontal)*radiansToDegrees);angles[1]=(float)(atan2((double)delta[1],(double)delta[0])*radiansToDegrees);}
 angles[0]=C1TT_AngleSubtract(angles[0],baseAngles[0]);angles[1]=C1TT_AngleSubtract(angles[1],baseAngles[1]);
 if(angles[0]<c->minPitch||angles[0]>c->maxPitch||angles[1]<c->minYaw||angles[1]>c->maxYaw)return 0;
 memcpy(desiredPitchYaw,angles,sizeof(angles));return 1;
}
/* GAME 21080. Yaw always comes from the eye. For state 1 try
 * the eye pitch first, otherwise try the point two units above the
 * base first. If the vertical span straddles both stops the target
 * is selected at the muzzle's height. A miss publishes no coordinates. */
static int C1TT_SentientAim(const c1ttConfig_t*c,int state,const float muzzle[3],
 const float origin[3],const float eye[3],const float angles[3],float point[3],float pitchYaw[2]){
 c1ttConfig_t full={-180,180,-180,180,0,0};
 float buf[3],root[3],aim[2],feet[2],selected[2];
 int i,side[2],first=state==1;
 if(!C1TT_Config(c)||state<0||state>2||!origin||!point||!pitchYaw||
    !C1TT_Aim(&full,muzzle,eye,angles,aim))return -1;
 if(aim[1]<c->minYaw||aim[1]>c->maxYaw)return 0;
 for(i=0;i<3;i++){
  if(!C1TT_Finite(origin[i],1000000))return -1;
  root[i]=origin[i];
 }
 root[2]+=2;
 if(!C1TT_Aim(&full,muzzle,root,angles,feet))return -1;
 side[0]=(feet[0]>c->maxPitch)-(feet[0]<c->minPitch);
 side[1]=(aim[0]>c->maxPitch)-(aim[0]<c->minPitch);
 if(side[first])first=1-first;
 selected[1]=aim[1];
 if(!side[first]){
  memcpy(buf,first?eye:root,sizeof(buf));
  selected[0]=first?aim[0]:feet[0];
 }else{
  if(side[0]==side[1])return 0;
  memcpy(buf,eye,sizeof(buf));buf[2]=muzzle[2];selected[0]=0;
 }
 memcpy(point,buf,sizeof(buf));memcpy(pitchYaw,selected,sizeof(selected));return 1;
}

/* GAME 0DFB0 and 0EB00 are shared by the use decision and the
 * gunner. Test memory in the horizontal plane, facing in full 3D. */
static int C1TT_MemoryNear(const float enemy[3],const float last[2]){
 float dx,dy;
 if(!enemy||!last||!C1TT_Finite(enemy[0],1000000)||!C1TT_Finite(enemy[1],1000000)||
    !C1TT_Finite(last[0],1000000)||!C1TT_Finite(last[1],1000000))return -1;
 dx=(float)((double)last[0]-enemy[0]);dy=(float)((double)last[1]-enemy[1]);
 return (double)dy*dy+(double)dx*dx<4096.0;
}
static int C1TT_Facing(const float angles[3],const float v[3]){
 float pitch,yaw,x,y,z,cp;
 if(!angles||!v||!C1TT_Finite(v[0],2000000)||!C1TT_Finite(v[1],2000000)||
    !C1TT_Finite(v[2],2000000))return -1;
 if(!C1TT_Finite(angles[0],3600)||!C1TT_Finite(angles[1],3600))return -1;
 pitch=angles[0]*0.01745329238474369f;yaw=angles[1]*0.01745329238474369f;
 cp=(float)cos((double)pitch);
 x=cp*(float)cos((double)yaw);y=cp*(float)sin((double)yaw);z=-(float)sin((double)pitch);
 return ((double)z*v[2]+(double)y*v[1])+(double)x*v[0]>=0;
}

/* 22CD0, 22A60. The manual mode tests the Actor's distance first.
 * The automatic test uses the gun's position and an XY memory radius.
 * A positive decision records a request only. It never grants ownership. */
enum { C1TT_USE_INVALID=-1,C1TT_USE_ACCEPT=1,C1TT_USE_EYE=2,C1TT_USE_TRACE=3 };
static int C1TT_UseProbe(unsigned flags,int now,int observed,int visible,float limit,
 const float actor[3],const float gun[3],const float angles[3],const float enemy[3],const float last[2]){
 float a[3],v[3];
 int test;
 unsigned i;
 if(now<0||!actor||!gun||!angles||!enemy||!last||visible<0||visible>1)return C1TT_USE_INVALID;
 for(i=0;i<3;i++){
  if(!C1TT_Finite(actor[i],1000000)||!C1TT_Finite(enemy[i],1000000))return C1TT_USE_INVALID;
  a[i]=(float)((double)actor[i]-enemy[i]);
 }
 if(!(flags&2u)&&((double)a[2]*a[2]+(double)a[1]*a[1])+(double)a[0]*a[0]>=65536.0)return C1TT_USE_ACCEPT;
 if((int32_t)((uint32_t)now-(uint32_t)observed)>=5000)return C1TT_USE_ACCEPT;
 if(!isfinite(limit)||limit<0)return C1TT_USE_INVALID;
 for(i=0;i<3;i++){
  if(!C1TT_Finite(gun[i],1000000))return C1TT_USE_INVALID;
  v[i]=(float)((double)enemy[i]-gun[i]);
 }
 if(((double)v[2]*v[2]+(double)v[1]*v[1])+(double)v[0]*v[0]>=limit)return C1TT_USE_ACCEPT;
 test=C1TT_MemoryNear(enemy,last);
 if(test<=0)return test<0?C1TT_USE_INVALID:C1TT_USE_ACCEPT;
 if(visible)return C1TT_USE_EYE;
 test=C1TT_Facing(angles,v);
 return test<0?C1TT_USE_INVALID:test?C1TT_USE_ACCEPT:C1TT_USE_TRACE;
}

/* 22BCE..22C70. Use tag_aim Z even for a vertical rig with no XY delta. */
static int C1TT_UseStart(const float weapon[3],const float aim[3],float out[3]){
 float dx,dy,sq,root,scale,next[3];
 if(!weapon||!aim||!out)return 0;
 dx=(float)((double)weapon[0]-aim[0]);dy=(float)((double)weapon[1]-aim[1]);
 sq=(float)((double)dx*dx+(double)dy*dy);
 if(!isfinite(sq))return 0;
 root=(float)sqrt((double)sq);
 if(root){scale=(float)(1.0/root);dx*=scale;dy*=scale;}
 next[0]=(float)((double)dx*30+weapon[0]);next[1]=(float)((double)dy*30+weapon[1]);next[2]=aim[2];
 for(int i=0;i<3;i++)if(!C1TT_Finite(next[i],1000000))return 0;
 memcpy(out,next,sizeof(next));return 1;
}

/* Call for the actual allocation-fenced target, even when unchanged. Identity
 * is caller-provided and must change for slot reuse; zero is never a target. */
static int C1TT_BeginTarget(c1ttState_t *state,uint64_t identity,int now){c1ttState_t s;
 if(!C1TT_State(state)||!identity||now<0||now>INT_MAX-250||now<state->lastTickMs)return 0;s=*state;
 if(!s.hasTarget||s.targetIdentity!=identity){s.targetIdentity=identity;s.hasTarget=1;s.targetChangedMs=now;s.flags&=~8u;}
 *state=s;return 1;
}
static float C1TT_Approach(float current,float desired,float maxStep){float d=C1TT_AngleSubtract(desired,current);if(d>maxStep)d=maxStep;else if(d< -maxStep)d=-maxStep;return current+d;}
/* Exactly one native think update. Late callers get one 50ms step, never a
 * catch-up loop. Native state gate is evaluated BEFORE current-angle step.
 * Explicit 1500ms convergence is NOT used on this script_origin route. */
static int C1TT_Tick(const c1ttConfig_t *c,c1ttState_t *state,const float desiredPitchYaw[2],const float targetWorld[3],int firingRequested,int now,c1ttTransition_t *transition){
 c1ttState_t s;c1ttTransition_t t;float effective,pitchStep,yawStep,pitchRate,bounded;int i,eligible;
 if(!C1TT_Config(c)||!C1TT_State(state)||!state->hasTarget||!state->targetIdentity||!desiredPitchYaw||!targetWorld||!transition||(firingRequested!=0&&firingRequested!=1)||now<0||now>INT_MAX-250||now<state->targetChangedMs||now-state->lastTickMs<50)return 0;
 if(!C1TT_Finite(desiredPitchYaw[0],180)||!C1TT_Finite(desiredPitchYaw[1],180)||desiredPitchYaw[0]<c->minPitch||desiredPitchYaw[0]>c->maxPitch||desiredPitchYaw[1]<c->minYaw||desiredPitchYaw[1]>c->maxYaw)return 0;
 for(i=0;i<3;i++)if(!C1TT_Finite(targetWorld[i],1000000))return 0;s=*state;t.previousState=s.trackingState;t.turretStateChange=0;
 effective=s.pitch+s.pitchCorrection;
 if(!firingRequested)s.trackingState=0;
 else {
  eligible=1;
  if(s.trackingState==0){if(now-s.targetChangedMs<250&&(fabsf(C1TT_AngleSubtract(effective,desiredPitchYaw[0]))>=5||fabsf(C1TT_AngleSubtract(s.yaw,desiredPitchYaw[1]))>=5))eligible=0;else s.trackingState=2;}
  if(eligible&&s.trackingState==2&&(double)fabsf(C1TT_AngleSubtract(effective,desiredPitchYaw[0]))<(double)c->pitchRate*(double).2f&&(double)fabsf(C1TT_AngleSubtract(s.yaw,desiredPitchYaw[1]))<(double)c->yawRate*(double).2f)s.trackingState=1;
 }
 s.flags|=0x40u;memcpy(s.trackedPoint,targetWorld,12);
 pitchRate=c->pitchRate;
 /* Native20D00: mounted height correction raises slow pitch rate to360. */
 if((s.flags&0x300u)==0x300u&&pitchRate<360)pitchRate=360;
 pitchStep=pitchRate*.05f;yawStep=c->yawRate*.05f;
 effective=C1TT_Approach(effective,desiredPitchYaw[0],pitchStep);bounded=effective;
 if(s.flags&0x200u){
  if(s.flags&0x400u){if(effective<s.pitchLimit)bounded=s.pitchLimit;else s.flags&=~0x100u;}
  else {if(effective>s.pitchLimit)bounded=s.pitchLimit;else s.flags&=~0x100u;}
 }
 s.pitch=C1TT_Approach(s.pitch,bounded,pitchStep);s.pitchCorrection=effective-s.pitch;
 s.yaw=C1TT_Approach(s.yaw,desiredPitchYaw[1],yawStep);s.lastTickMs=now;
 t.newState=s.trackingState;t.turretStateChange=(t.previousState==0)!=(t.newState==0);*state=s;*transition=t;return 1;
}
/* GAME215A0 and 217B0. The convergence point is constructed once
 * per active allocation, on the side favoured by tag_aim's forward
 * vector. It remains a world point even if the target then moves. */
static int C1TT_Convergence(const c1ttConfig_t*c,c1ttState_t*s,const float muzzle[3],
 const float origin[3],const float angles[3],const float pivot[3],const float forward[3],
 float point[3],float aim[2]){
 c1ttConfig_t full={-180,180,-180,180,0,0};
 float trial[3],w[2],x,y,length,scale,dx,dy;
 int i,first=!(s->flags&8u);
 if(first){
  if(!pivot||!forward)return 0;
  for(i=0;i<2;i++)if(!C1TT_Finite(pivot[i],1000000)||!C1TT_Finite(forward[i],2))return 0;
  x=point[1]-pivot[1];y=pivot[0]-point[0];
  length=(float)sqrt((float)((double)x*x+(double)y*y));
  scale=length!=0?(float)(1./length):0.f;
  dx=(float)((double)x*scale)*32.f;dy=(float)((double)y*scale)*32.f;
  if((double)forward[0]*dx+(double)forward[1]*dy<0){dx=-dx;dy=-dy;}
  trial[0]=point[0]+dx;trial[1]=point[1]+dy;trial[2]=origin[2];
  s->flags|=8u;
 }else memcpy(trial,s->convergencePoint,sizeof(trial));
 for(i=0;i<(first?2:1);i++){
  if(i)trial[2]=point[2];
  if(!C1TT_Aim(&full,muzzle,trial,angles,w))return 0;
  /* 20F80 writes pitch before testing it. It only reaches the yaw
   * output for an accepted pitch. 21530 keeps those writes on failure. */
  aim[0]=w[0];
  if(w[0]<c->minPitch||w[0]>c->maxPitch)continue;
  aim[1]=w[1];
  if(w[1]<c->minYaw||w[1]>c->maxYaw)continue;
  if(first)memcpy(s->convergencePoint,trial,sizeof(trial));
  memcpy(point,trial,sizeof(trial));return 1;
 }
 if(first)memcpy(s->convergencePoint,point,sizeof(s->convergencePoint));
 return 1;
}
static int C1TT_Correct(c1ttState_t*s,const float muzzle[3],const float origin[3],const float eye[3]){
 c1ttConfig_t full={-180,180,-180,180,0,0};
 float base[3]={origin[0],origin[1],origin[2]+2},zero[3]={0},a[2],b[2],range[2];
 double gap;
 if(!s->pitchCorrection)return 1;
 if(!C1TT_Aim(&full,muzzle,base,zero,a)||!C1TT_Aim(&full,muzzle,eye,zero,b))return 0;
 range[0]=a[0]<b[0]?a[0]:b[0];range[1]=a[0]>b[0]?a[0]:b[0];
 if(s->pitch<range[0]){
  gap=(double)range[0]-s->pitch;
  if(gap<s->pitchCorrection)s->pitchCorrection=(float)gap;
 }else if(s->pitch>range[1]){
  gap=(double)range[1]-s->pitch;
  if(gap>s->pitchCorrection)s->pitchCorrection=(float)gap;
 }else s->pitchCorrection=0;
 return 1;
}
/* Return -1 on invalid input, 0 when 21080 rejected the span, 1
 * on a successful tick. 215C2 records identity before the span check. */
static int C1TT_TrackSentient(const c1ttConfig_t*c,c1ttState_t*state,uint64_t identity,int now,
 int fire,int convergence,const float muzzle[3],const float origin[3],const float eye[3],
 const float angles[3],const float pivot[3],const float forward[3]){
 float point[3],aim[2];
 c1ttState_t s;
 c1ttConfig_t limits;
 c1ttTransition_t edge;
 int ok;
 if(!state||!C1TT_Config(c)||(unsigned)fire>1||convergence<0||
    now<state->targetChangedMs||now<0||now>INT_MAX-250||state->lastTickMs< -50||
    now-state->lastTickMs<50)return -1;
 s=*state;
 if(!C1TT_BeginTarget(&s,identity,now))return -1;
 ok=C1TT_SentientAim(c,s.trackingState,muzzle,origin,eye,angles,point,aim);
 if(ok<0)return -1;
 if(!ok){*state=s;return 0;}
 limits=*c;
 if(convergence&&now-s.targetChangedMs<convergence){
  if(!C1TT_Convergence(c,&s,muzzle,origin,angles,pivot,forward,point,aim))return -1;
  /* The original span was accepted. The last trial may have
   * overwritten one or both output angles before failing. */
  limits.minPitch=limits.minYaw=-180;
  limits.maxPitch=limits.maxYaw=180;
 }
 if(!C1TT_Tick(&limits,&s,aim,point,fire,now,&edge)||
    !C1TT_Correct(&s,muzzle,origin,eye))return -1;
 *state=s;return 1;
}
static int C1TT_IsFiring(const c1ttState_t *state){return C1TT_State(state)&&state->trackingState!=0;}
/* Exact native aim refusal side effect; caller still owns stop/death cleanup. */
static int C1TT_RejectTarget(c1ttState_t *state){if(!C1TT_State(state))return 0;state->flags&=~0x40u;return 1;}
#endif

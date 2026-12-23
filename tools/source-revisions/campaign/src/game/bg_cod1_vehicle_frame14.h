#ifndef BG_COD1_VEHICLE_FRAME14_H
#define BG_COD1_VEHICLE_FRAME14_H
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_controller14.h"
/* GAME 40170, 3AEE0. The impact is projected into the vehicle's current
 * forward/right plane. The second normalization removes the vertical part.
 * Keep the binary32 stores of EB00, E030 and E0C0, including the zero case. */
static void C1VF14_SinCos(float degrees,float*s,float*c){
 float a=(float)((double)degrees*0.01745329238474369f),sine,cosine;
 __asm fld a
 __asm fsincos
 __asm fstp cosine
 __asm fstp sine
 *s=sine;*c=cosine;
}
/* EB00 followed by 10AE0. Rounding the intermediate pitch/roll product
 * precedes the final yaw products on both the impact and aim paths. */
static void C1VF14_Basis(const float angles[3],float f[3],float left[3],float up[3]){
 float sy,cy,sp,cp,sr,cr,t;
 C1VF14_SinCos(angles[1],&sy,&cy);
 C1VF14_SinCos(angles[0],&sp,&cp);
 C1VF14_SinCos(angles[2],&sr,&cr);
 f[0]=(float)((double)cp*cy);f[1]=(float)((double)cp*sy);f[2]=-sp;
 t=(float)((double)sr*sp);
 left[0]=0.f-(float)((double)cr*sy-(double)t*cy);
 left[1]=0.f-(float)(-(double)cr*cy-(double)t*sy);
 left[2]=0.f-(float)(-(double)sr*cp);
 t=(float)((double)cr*sp);
 up[0]=(float)((double)t*cy+(double)sr*sy);
 up[1]=(float)((double)t*sy-(double)sr*cy);
 up[2]=(float)((double)cr*cp);
}
static int C1VF14_ProjectImpulse(const C1V14Definition*d,const C1V14Record*r,float speed,
 const float*v,float intensity,float fraction,float decel,C1V14Jolt*j){
 float f[3],left[3],up[3],x,y,length,inv;
 unsigned i;
 if(!isfinite(intensity)||!isfinite(speed)||!isfinite(fraction)||fraction<0||fraction>1||
    !isfinite(decel)||decel<0||!isfinite(d->maxBodyPitch)||!isfinite(d->maxBodyRoll))return 0;
 for(i=0;i<3;i++){
  if(!isfinite(v[i])||!isfinite(r->angles[i])||
     fabs((float)((double)r->angles[i]*0.01745329238474369f))>=9223372036854775808.0)return 0;
 }
 if(intensity<0)intensity=0;
 if(intensity>1)intensity=1;
 C1VF14_Basis(r->angles,f,left,up);
 x=(float)((double)f[0]*v[0]+(double)f[2]*v[2]+(double)f[1]*v[1]);
 y=(float)(-((double)left[0]*v[0]+(double)left[2]*v[2]+(double)left[1]*v[1]));
 length=(float)sqrt((double)(float)((double)x*x+(double)y*y));
 if(length!=0){
  inv=(float)(1./length);x=(float)((double)x*inv);y=(float)((double)y*inv);
 }
 j->pitch=(float)((double)d->maxBodyPitch*x*intensity);
 j->roll=(float)((double)d->maxBodyRoll*y*intensity);
 j->gain=1;j->phase=0;
 /* These two values are read by 3B030 for driver control, never by the
  * path speed controller (3DAB0). The entity speed is already in units/s. */
 j->speed=(float)((double)fraction*speed);
 j->decel=(float)((double)decel*17.600000381469727f);
 return isfinite(j->pitch)&&isfinite(j->roll)&&isfinite(j->speed)&&isfinite(j->decel);
}
static int C1VF14_Impact(const C1V14Definition*d,const C1V14Record*r,float speed,
 const float*point,float intensity,float fraction,float decel,C1V14Jolt*j){
 float v[3];unsigned i;
 for(i=0;i<3;i++){
  if(!isfinite(r->origin[i])||!isfinite(point[i]))return 0;
  v[i]=(float)((double)r->origin[i]-point[i]);
 }
 return isfinite(C1VG14_Normalize(v))&&C1VF14_ProjectImpulse(d,r,speed,v,intensity,fraction,decel,j);
}
static int C1VF14_Jolt(const C1V14Definition*d,const C1V14Record*r,float speed,
 const float*point,float intensity,float fraction,float decel,C1V14Jolt*out){
 unsigned char env[108];uint32_t mx,nearMx=0x1f80;unsigned short cw=0x027f;
 C1V14Jolt j;int ok;
 if(!d||!r||!point||!out||C1V14_Overlap(d,sizeof(*d),out,sizeof(*out))||
    C1V14_Overlap(r,sizeof(*r),out,sizeof(*out))||C1V14_Overlap(point,12,out,sizeof(*out)))return 0;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1VF14_Impact(d,r,speed,point,intensity,fraction,decel,&j);
 __asm ldmxcsr mx
 __asm frstor env
 if(ok)*out=j;
 return ok;
}
static int C1VF14_JoltValid(const C1V14Jolt*j){
 return isfinite(j->pitch)&&isfinite(j->roll)&&isfinite(j->speed)&&isfinite(j->decel)&&j->decel>=0&&
        isfinite(j->phase)&&j->phase>=0&&j->phase<=720&&isfinite(j->gain)&&j->gain>=-0.05f&&j->gain<=1;
}
/* GAME 3D140 runs after contacts, never on firstthink. When the pulse
 * expires both the two output angles and the residual gain are retained. */
static int C1VF14_BodyStep(C1V14Jolt*j,float*body){
 unsigned char env[108];uint32_t mx,nearMx=0x1f80;unsigned short cw=0x027f;
 float pitch,roll,gain,phase,pi=3.141592741012573242f,scale=0.005555555690079927f;
 if(!j||!body||C1V14_Overlap(j,sizeof(*j),body,12)||!C1VF14_JoltValid(j))return 0;
 if(j->gain<=0)return 1;
 if(j->phase>684)return 0;
 gain=j->gain;phase=j->phase;pitch=j->pitch;roll=j->roll;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 __asm fld phase
 __asm fmul pi
 __asm fmul scale
 __asm fsin
 __asm fmul gain
 __asm fld st(0)
 __asm fmul pitch
 __asm fstp pitch
 __asm fmul roll
 __asm fstp roll
 gain=(float)((double)gain-0.05000000074505806f);
 phase=(float)((double)phase+36.);
 __asm ldmxcsr mx
 __asm frstor env
 if(!isfinite(pitch)||!isfinite(roll))return 0;
 body[0]=pitch;body[2]=roll;j->gain=gain;j->phase=phase;
 return 1;
}
/* GAME 3F530/3F700. World contacts, including 3BF50 after path stepping
 * and before publishing the transform, belong to the GAME caller.
 * Firstthink does not advance the path. The current flash and barrel
 * matrices, if present, must be sampled by the owner at that time. */
static int C1VF14_Frame(const C1V14PathNode*nodes,unsigned count,const C1V14Definition*d,
 const C1V14Record*input,unsigned mode,int first,float speed,C1V14Record*out,C1VC14Result*result){
 C1V14Record r,advanced;C1VC14Result v;unsigned i;
 if(!input||!out||!result||!d||(d->type<0||d->type>4)||mode>2||(first!=0&&first!=1)||!isfinite(speed)||speed<0||
 C1V14_Overlap(input,sizeof(*input),out,sizeof(*out))||C1V14_Overlap(input,sizeof(*input),result,sizeof(*result))||
 C1V14_Overlap(d,sizeof(*d),out,sizeof(*out))||C1V14_Overlap(d,sizeof(*d),result,sizeof(*result))||
 C1V14_Overlap(nodes,count*sizeof(*nodes),out,sizeof(*out))||C1V14_Overlap(nodes,count*sizeof(*nodes),result,sizeof(*result))||C1V14_Overlap(out,sizeof(*out),result,sizeof(*result)))return 0;
 r=*input;memset(&v,0,sizeof(v));v.speed=speed;
 if((d->type>=2&&(d->steerWheels||d->textureScroll))||
    r.targetActive<0||r.targetActive>1||r.targetEntity<0||r.targetEntity>2047||
    (!r.targetActive&&r.targetEntity!=2047)||r.turretTurning<0||r.turretTurning>2)return 0;
 /* Only an active target can carry an entity offset. Retirement can
  * leave the active flag and offset even after the slot became NONE. */
 for(i=0;i<6;i++)if(!isfinite(r.values190[i])||
    (!r.targetActive&&i>=3&&r.values190[i]!=0))return 0;
 if(!C1VF14_JoltValid(&r.jolt))return 0;
 if(r.turretSight< -1||!isfinite(r.barrelLength)||r.barrelLength<0)return 0;
 for(i=0;i<C1VT14_COUNT;i++)if(r.tags[i]< -1||r.tags[i]>=127)return 0;
 for(i=0;i<3;i++)if(!isfinite(r.origin[i])||!isfinite(r.angles[i]))return 0;
 memcpy(r.oldOrigin,r.origin,12);memcpy(r.oldAngles,r.angles,12);
 if(!first){
  if(d->type!=4&&mode==1){if(!C1VC14_PathFrame(nodes,count,d,&r,speed,&advanced,&v))return 0;r=advanced;}
  r.aimCorrection=0;
 }
 *out=r;*result=v;return 1;
}
#endif

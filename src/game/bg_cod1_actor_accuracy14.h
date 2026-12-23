#ifndef BG_COD1_ACTOR_ACCURACY14_H
#define BG_COD1_ACTOR_ACCURACY14_H
#include <stdint.h>
#include "bg_cod1_turret_bullet.h"
#include <math.h>

/* GAME 55C20. Only the component of player movement across the line of
 * sight changes accuracy. Samples are eye positions, not command speeds. */
typedef struct {
 float origin[3],target[3],eye[3],previousEye[3];
 float accuracy,stationary,effective,miss,scale;
 int speed,elapsed,stance,skill,exposure;
 float proneMod,crouchMod;
} c1ash14Aim_t;

static float C1ASH14_Unit(float v[3]){
 float len=(float)sqrt((float)(((double)v[0]*v[0]+(double)v[1]*v[1])+(double)v[2]*v[2]));
 if(len!=0){
  float inv=(float)(1./len);
  for(unsigned i=0;i<3;i++)v[i]=(float)((double)v[i]*inv);
 }
 return len;
}

static double C1ASH14_Moving(const c1ash14Aim_t*q){
 float delta[3],ray[3],len;
 double dot;
 for(unsigned i=0;i<3;i++){
  delta[i]=(float)((double)q->previousEye[i]-q->eye[i]);
  ray[i]=(float)((double)q->eye[i]-q->origin[i]);
 }
 len=C1ASH14_Unit(delta);
 if(len<.01)return 0;
 C1ASH14_Unit(ray);
 dot=((double)ray[2]*delta[2]+(double)ray[1]*delta[1])+(double)ray[0]*delta[0];
 return (1.-fabs(dot))*(len/((double)(q->speed*q->elapsed)*.001f));
}

/* Both sentient branches use this range calculation, including
 * distance / miss once the target reaches the outer range. */
static int C1ASH14_Range(const c1ash14Aim_t*q,float*distance,float*fraction){
 float x,d,ratio;
 double y,z;
 if(q->effective<0||!(q->miss>0)||!isfinite(q->effective)||!isfinite(q->miss))return 0;
 for(unsigned i=0;i<3;i++)if(!isfinite(q->origin[i])||!isfinite(q->target[i]))return 0;
 x=(float)((double)q->origin[0]-q->target[0]);
 y=(double)q->origin[1]-q->target[1];
 z=(double)q->origin[2]-q->target[2];
 d=(float)sqrt((z*z+y*y)+(double)x*x);
 if(d<q->effective)ratio=0;
 else if(d<q->miss)ratio=(float)(((double)d-q->effective)/((double)q->miss-q->effective));
 else ratio=(float)((double)d/q->miss);
 if(!isfinite(d)||!isfinite(ratio))return 0;
 *distance=d;*fraction=ratio;return 1;
}

/* 56040 with an Actor target. The adjustment for stance, movement,
 * skill and three visibility samples belongs to the player branch. */
static int C1ASH14_ActorChance(const c1ash14Aim_t*q,float*chance,float*missFraction){
 float distance,ratio,result;
 double falloff;
 if(!q||!chance||!missFraction||chance==missFraction||
    !isfinite(q->scale)||!isfinite(q->accuracy)||!C1ASH14_Range(q,&distance,&ratio))return 0;
 falloff=(1.-ratio)*q->accuracy;
 result=(float)((float)(falloff<0?0:falloff)*q->scale);
 if(!isfinite(result))return 0;
 *chance=result;*missFraction=ratio;return 1;
}

/* 55D80 / 56040. Keep the two binary32 stores before the stance and
 * skill factors. The miss offset and final chance need not be limited
 * to [0,1]. GSC can request a multiplier greater than one. */
static int C1ASH14_Chance(const c1ash14Aim_t*q,float*chance,float*missFraction){
 float d,ratio,stationary,blended;
 double falloff,moving,weight,mod;
 if(!q||!chance||!missFraction||chance==missFraction||q->speed<=0||q->elapsed<=0||
    q->elapsed>INT32_MAX/q->speed||
    !isfinite(q->scale)||!isfinite(q->accuracy)||!isfinite(q->stationary)||
    !isfinite(q->proneMod)||!isfinite(q->crouchMod)||
    q->stance<0||q->stance>3||
    q->exposure<0||q->exposure>3)return 0;
 if(!C1ASH14_Range(q,&d,&ratio))return 0;
 for(unsigned i=0;i<3;i++)if(!isfinite(q->eye[i])||!isfinite(q->previousEye[i]))return 0;
 weight=ratio>0?1.-(double)d/((double)q->miss*3.):1.;
 stationary=(float)((weight<0?0:weight)*q->stationary);
 moving=1.-C1ASH14_Moving(q);
 falloff=(1.-ratio)*q->accuracy;
 if(falloff<0)falloff=0;
 blended=(float)((1.-moving)*falloff+moving*stationary);
 mod=(q->stance&1)?q->proneMod:(q->stance&2)?q->crouchMod:1.f;
 if(q->exposure==2)mod*=.8f;
 else if(q->exposure==1)mod*=.5f;
 else if(!q->exposure)mod=.1f;
 mod*=blended;
 if(q->skill==0||q->skill==1)mod*=.5;
 d=(float)(mod*q->scale);
 if(!isfinite(d)||!isfinite(ratio))return 0;
 *chance=d;
 *missFraction=ratio;
 return 1;
}

static int C1ASH14_Hit(float chance,unsigned draw){
 return (double)draw*(1./32768.)<chance;
}

/* Shot basis uses the look up vector. The muzzle direction is applied
 * separately by 56C10 after the hit or miss point has been chosen. */
static void C1ASH14_Cross(float out[3],const float a[3],const float b[3]){
 for(unsigned i=0;i<3;i++){
  unsigned j=(i+1)%3,k=(i+2)%3;
  out[i]=(float)((double)a[j]*b[k]-(double)a[k]*b[j]);
 }
}

static void C1ASH14_ScaleAdd(float point[3],float scale,const float v[3]){
 for(unsigned i=0;i<3;i++)point[i]=(float)((double)scale*v[i]+point[i]);
}

static int C1ASH14_PlayerDirection(const float muzzle[3],const float up[3],const float eye[3],
                                   int standing,int hit,uint32_t*crt,uint32_t*qr,float dir[3]){
 float ray[3],side[3],point[3],horizontal,vertical;
 for(unsigned i=0;i<3;i++){
  point[i]=eye[i];
  ray[i]=(float)((double)eye[i]-muzzle[i]);
 }
 if(!C1ASH14_Unit(ray))return 0;
 C1ASH14_Cross(side,ray,up);
 C1ASH14_Unit(side);
 if(hit){
  horizontal=(float)(((double)C1TB_Draw(crt)/32768.*2.-1.)*8.);
 }else{
  int sign;
  *qr=*qr*69069u+1u;
  sign=(*qr&65535u)>32768u?1:-1;
  *qr=*qr*69069u+1u;
  horizontal=(float)((1.+(double)(*qr&65535u)/65536.)*8.*sign);
  C1ASH14_ScaleAdd(point,-16.f,ray);
 }
 C1ASH14_ScaleAdd(point,horizontal,side);
 vertical=(float)((double)C1TB_Draw(crt)/32768.*-44.+(72.-standing));
 C1ASH14_ScaleAdd(point,vertical,up);
 for(unsigned i=0;i<3;i++)dir[i]=(float)((double)point[i]-muzzle[i]);
 return C1ASH14_Unit(dir)>0;
}

/* 561D0 / 56610. For an Actor the three side components consume
 * separate draws, even on a horizontal shot. The miss offset uses one
 * side draw from the independent stream, then one vertical CRT draw. */
static int C1ASH14_ActorDirection(const float muzzle[3],const float up[3],const float eye[3],
                                  int hit,uint32_t*crt,uint32_t*qr,float dir[3]){
 float ray[3],side[3],point[3],horizontal,vertical;
 for(unsigned i=0;i<3;i++){
  point[i]=eye[i];
  ray[i]=(float)((double)eye[i]-muzzle[i]);
 }
 if(!C1ASH14_Unit(ray))return 0;
 C1ASH14_Cross(side,ray,up);
 C1ASH14_Unit(side);
 if(hit){
  for(unsigned i=0;i<3;i++){
   horizontal=(float)(((double)C1TB_Draw(crt)/32768.*2.-1.)*15.);
   point[i]=(float)((double)horizontal*side[i]+point[i]);
  }
  vertical=(float)((double)C1TB_Draw(crt)/32768.*-44.+8.);
 }else{
  *qr=*qr*69069u+1u;
  horizontal=36.7423477f*((*qr&65535u)>32768u?1:-1);
  C1ASH14_ScaleAdd(point,-16.f,ray);
  vertical=(float)(((double)C1TB_Draw(crt)/32768.*2.-1.)*12.);
  C1ASH14_ScaleAdd(point,horizontal,side);
 }
 C1ASH14_ScaleAdd(point,vertical,up);
 for(unsigned i=0;i<3;i++)dir[i]=(float)((double)point[i]-muzzle[i]);
 return C1ASH14_Unit(dir)>0;
}

/* 56C10 / E3D0, fixed 15 degree cone. Match the binary32 projection,
 * two matrix products and final point multiply of the x86 rotation. */
static int C1ASH14_Clamp(const float muzzleDir[3],float dir[3]){
 float axis[3],right[3],up[3],m[3][3],r[3][3],rot[3][3],d,inv;
 const float cosine=.9659258262890683f,sine=.2588190451025207f;
 unsigned least=0;
 d=(float)(((double)muzzleDir[2]*dir[2]+(double)muzzleDir[1]*dir[1])+(double)muzzleDir[0]*dir[0]);
 if(!isfinite(d))return 0;
 if(fabs(d)>=.9659199714660645)return 1;
 C1ASH14_Cross(axis,muzzleDir,dir);
 if(!C1ASH14_Unit(axis))return 0;
 for(unsigned i=1;i<3;i++)if(fabs(axis[i])<fabs(axis[least]))least=i;
 inv=(float)(1./(float)(((double)axis[0]*axis[0]+(double)axis[1]*axis[1])+(double)axis[2]*axis[2]));
 d=(float)((double)axis[least]*inv);
 for(unsigned i=0;i<3;i++)right[i]=(float)((i==least?1.:0.)-(double)(float)((double)axis[i]*inv)*d);
 C1ASH14_Unit(right);
 C1ASH14_Cross(up,right,axis);
 for(unsigned i=0;i<3;i++){
  m[i][0]=right[i];m[i][1]=up[i];m[i][2]=axis[i];
  r[i][0]=(float)((double)right[i]*cosine-(double)up[i]*sine);
  r[i][1]=(float)((double)right[i]*sine+(double)up[i]*cosine);
  r[i][2]=axis[i];
 }
 for(unsigned i=0;i<3;i++)for(unsigned j=0;j<3;j++){
  double x=(double)r[i][0]*m[j][0],y=(double)r[i][1]*m[j][1],z=(double)r[i][2]*m[j][2];
  rot[i][j]=(float)(!j?(x+y)+z:(y+z)+x);
 }
 for(unsigned i=0;i<3;i++){
  double x=(double)rot[i][0]*muzzleDir[0],y=(double)rot[i][1]*muzzleDir[1],z=(double)rot[i][2]*muzzleDir[2];
  dir[i]=(float)(!i?(z+y)+x:(y+x)+z);
 }
 return 1;
}

#endif

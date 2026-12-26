/* Immediate native command branches, no physics/event.
 * actor+134..144 are numeric cells, not an original allocation overlay. */
#ifndef BG_COD1_ACTOR_IMMEDIATE14_H
#define BG_COD1_ACTOR_IMMEDIATE14_H
#include <math.h>
#include <stdint.h>
#include <string.h>
static int C1AI14_OrientDefault(const uint32_t before[5],uint32_t after[5]) {
    uint32_t copy[5];if(!before||!after)return 0;memcpy(copy,before,sizeof(copy));
    copy[4]=0;copy[0]=0;memcpy(after,copy,sizeof(copy));return 1;
}
/* GAME68DAD: preserve look angles, copy the stored desired body yaw. */
static int C1AI14_OrientCurrent(const uint32_t before[5],uint32_t desired,uint32_t after[5]) {
 uint32_t copy[5];if(!before||!after)return 0;memcpy(copy,before,sizeof(copy));
 copy[0]=1;copy[3]=desired;copy[4]=0;memcpy(after,copy,sizeof(copy));return 1;
}
/* GAME68D30 face-angle ->54AA0. Selected finite normal/zero input,
 * magnitude <=1e6; exact binary product/truncate/16-bit wrap at native53-bit
 * precision. Integer-only implementation preserves the caller's FP state. */
static int C1AI14_OrientAngle(uint32_t angle,uint32_t after[5]) {
 uint32_t a=angle&0x7fffffffu,e=a>>23,m=a&0x7fffffu,n,word=0;uint64_t product,whole;int shift,top;
 if(!after||a>0x49742400u||(a&&!e))return 0;
 m=a?(m|0x800000u):0;product=(uint64_t)m*UINT64_C(11930465);
 shift=166-(int)e;whole=shift>=64?0:product>>shift;
 n=(uint32_t)whole;if(angle>>31)n=0u-n;n=(n&65535u)*45u;
 if(n){for(top=31;!(n&(1u<<top));top--){}word=((uint32_t)(127+top-13)<<23)|((n<<(23-top))&0x7fffffu);}
 after[0]=1;after[1]=0;after[2]=after[3]=word;after[4]=0;return 1;
}
/* GAME 68DD3 -> 0E910 -> 54AA0. A direction is a vector, not
 * a world point. The vertical case has an explicit pitch even for
 * zero length. Keep the rounded horizontal length and wrapped floats
 * before the separate pitch and yaw angle conversions. */
static int C1AI14_OrientDirection(const uint32_t bits[3],uint32_t after[5]) {
 const double pi=3.1415927410125732421875;
 uint32_t p[5],y[5],raw;
 float v[3],pitch,yaw,horizontal;
 unsigned i;
 if(!bits||!after)return 0;
 for(i=0;i<3;i++)if((bits[i]&0x7f800000u)==0x7f800000u)return 0;
 memcpy(v,bits,sizeof(v));
 if(v[0]==0&&v[1]==0){
  pitch=v[2]>0?270.f:90.f;
  yaw=0;
 }else{
  horizontal=(float)sqrt((double)v[0]*v[0]+(double)v[1]*v[1]);
  if(!isfinite(horizontal))return 0;
  yaw=(float)(atan2((double)v[1],v[0])*180./pi);
  pitch=(float)(atan2((double)v[2],horizontal)*-180./pi);
  if(yaw<0)yaw+=360.f;
  if(pitch<0)pitch+=360.f;
 }
 memcpy(&raw,&pitch,sizeof(raw));
 if(!C1AI14_OrientAngle(raw,p))return 0;
 memcpy(&raw,&yaw,sizeof(raw));
 if(!C1AI14_OrientAngle(raw,y))return 0;
 y[1]=p[2];memcpy(after,y,sizeof(y));return 1;
}
/* Original6D580 returns before reading/changing any other prone cell whenever
 * +190 ==0. No claim that an active transition can use this branch. */
static int C1AI14_ExitFresh(const uint32_t cells[9]) {return cells&&cells[4]==0;}
#endif

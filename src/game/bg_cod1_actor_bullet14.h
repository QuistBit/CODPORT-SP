#ifndef BG_COD1_ACTOR_BULLET14_H
#define BG_COD1_ACTOR_BULLET14_H
#include "bg_cod1_actor_accuracy14.h"
#include <limits.h>

/* GAME 4919C. Refine the broad player hit along the horizontal normal
 * to the bullet. The boundary at eight units belongs to the player. */
static int C1AB14_PlayerWidth(const float dir[3],const float delta[3],float*width){
 float side[3]={dir[1],-dir[0],0};
 if(!isfinite(C1ASH14_Unit(side)))return -1;
 *width=fabsf((float)(((double)side[2]*delta[2]+(double)side[1]*delta[1])+
                       (double)side[0]*delta[0]));
 if(!isfinite(*width))return -1;
 return *width<=8.0f;
}

typedef struct {
 float velocity[3],direction[3];
 int time,start,feedback,remaining;
} c1ab14Player_t;

/* GAME 18800. The stance multiplier affects the impulse, not the amount
 * reported to script. Retain any timer already owned by player movement. */
static int C1AB14_Player(const float dir[3],const float velocity[3],
 float knockback,int time,int stance,int noImpulse,int blood,int damage,
 int health,c1ab14Player_t*out){
 c1ab14Player_t r={0};
 int impulse;
 float factor;
 if(!out||!isfinite(knockback)||stance<0||stance>2||time<0||
    blood<0||damage<0||health<1||blood>INT_MAX-(damage?damage:1))return 0;
 for(unsigned i=0;i<3;i++)r.direction[i]=dir[i];
 if(!noImpulse||dir[0]||dir[1]||dir[2]){
  if(!(C1ASH14_Unit(r.direction)>0))return 0;
 }
 factor=stance==1?.01f:stance==2?.025f:.05f;
 impulse=noImpulse?0:(int)((double)damage*factor);
 if(impulse>60)impulse=60;
 r.time=time;
 if(impulse&&!time){
  r.start=1;
  r.time=impulse<25?50:impulse*2;
 }
 for(unsigned i=0;i<3;i++){
  double scale=((double)impulse*knockback)*.004f;
  double value=(double)r.direction[i]*scale;
  if(i)value=(float)value;
  r.velocity[i]=(float)(value+velocity[i]);
  if(!isfinite(r.velocity[i])||!isfinite(r.direction[i]))return 0;
 }
 if(damage<1)damage=1;
 r.feedback=blood+damage;
 r.remaining=health-damage;
 *out=r;
 return 1;
}
#endif

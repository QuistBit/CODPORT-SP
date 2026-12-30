#ifndef BG_COD1_ACTOR_PATH_WALL_H
#define BG_COD1_ACTOR_PATH_WALL_H
#include "bg_cod1_path_follow.h"
#include "bg_cod1_actor_physics.h"
/* The caller binds each physical plane to a current allocation.
 * 4FE50 uses the Actor retry time for a Sentient. For a solid
 * object compare its last disconnect with the path stamp, even if
 * the intervening disconnectpaths call removed no links. */
typedef struct {
 unsigned hit,flags;
 int disconnected,sentient;
} C1PWPlane;
static int C1PWRetry(const C1PWPlane*plane,int stamp,int now,int retry){
 return plane->sentient?now<retry:!(plane->flags&0x4000u)&&stamp>plane->disconnected;
}
/* 5035E..50489. The contact that blocks travel is distinct from
 * the first plane used by GSC and from the physical ground slot.
 * With a Sentient, keep the first such owner at +6FE and mark a
 * zero cursor with -1. Only a solid can request a new graph path. */
typedef struct {unsigned hit;int rebuild;} C1PWDecision;
static C1PWDecision C1PWResolve(unsigned char*p,const C1PWPlane*first,const C1PWPlane*last,int blocked){
 C1PWDecision out={first->hit,0};
 if(last->hit==2047)return out;
 if(!first->sentient&&!last->sentient){
  out.rebuild=blocked;
  return out;
 }
 C1PFSetShort(p,0x38a,(int)(first->sentient?first->hit:last->hit));
 if(!C1PFShort(p,0x384))C1PFSetShort(p,0x384,-1);
 out.hit=blocked?(first->sentient?first->hit:last->hit):2047;
 return out;
}
/* When a rebuild preserves the point count, 50428 returns zero
 * before the first plane is restored. The fallback keeps the last. */
static unsigned C1PWPublishedHit(C1PWDecision choice,unsigned last,int sameCount){
 return choice.rebuild&&sameCount?last:choice.hit;
}
/* On a validated retained path,
 * GAME 4FEB0 runs the same movement operation again after restoring
 * position, velocity, ground and the three ground fields. */
typedef struct {
 unsigned side;
 float length;
} C1PWTurn;
/* 61FB0 requires two physical nodes in the current segment and a
 * nonzero lookahead. A complete path still at its start cannot turn. */
static int C1PWActive(const unsigned char*p){
 const int count=C1PFShort(p,0x380),total=C1PFShort(p,0x382);
 if(count<2||count>total||total>32||C1PFShort(p,0x386)<0||count-1<=C1PFShort(p,0x386)||
    (int32_t)C1PFWord(p,count*28-4)<0||(int32_t)C1PFWord(p,count*28-32)<0||
    (C1PFWord(p,0x3b8)&32)||!(C1PFFloat(p,0x3b0)>.001f))return 0;
 if(count!=total)return 1;
 for(unsigned d=0;d<3;d++)
  if(C1PFFloat(p,(count-1)*28+4*d)!=C1PFFloat(p,0x3c8+4*d))return 1;
 return 0;
}
static int C1PWAdjust(const unsigned char*p,unsigned flags,const float hit[2],float normal[2],
 float delta[3],C1PWTurn*turn){
 const int count=C1PFShort(p,0x380);
 const float dx=(float)((double)C1PFFloat(p,0x3c8)-hit[0]);
 const float dy=(float)((double)C1PFFloat(p,0x3cc)-hit[1]);
 double scale,x,y;
 unsigned side;
 if(count<2||count>32)return 0;
 side=(double)dy*C1PFFloat(p,28*count-44)>(double)dx*C1PFFloat(p,28*count-40)?4:8;
 C1PFNormalize2(normal);
 if(!turn->side){
  scale=sqrt((double)delta[0]*delta[0]+(double)delta[1]*delta[1]);
  turn->length=(float)(scale*.75);
  scale=turn->length;
 }else scale=(double)turn->length*.75;
 if(side==8)scale=-scale;
 x=scale*normal[1];y=-scale*normal[0];
 /* Switching sides between frames adds a partial tangent to this
  * request. Both attempts use the original entity flags. */
 if(flags&(side^12)){
  x=x*(float).33+delta[0];
  y=y*(float).33+delta[1];
 }
 if(!isfinite(x)||!isfinite(y)||!isfinite(turn->length))return 0;
 delta[0]=(float)x;delta[1]=(float)y;turn->side=side;
 return 1;
}
/* 502AB. Evaluate progress before dispatching the contact owner.
 * Compare squared horizontal progress with 1/16 of the last request. */
static int C1PWRebuild(const unsigned char*p,unsigned prior,unsigned side,
 const float*from,const float*to,const float*delta){
 double x=(double)to[0]-from[0],y=(double)to[1]-from[1];
 double move=(double)delta[0]*delta[0]+(double)delta[1]*delta[1];
 prior&=12;
 if(prior&&side&&prior!=side)return 1;
 /* 61AC0 returns one when the lookahead budget is exhausted. This
  * result is consumed directly, including at the equality boundary. */
 return C1PFFloat(p,0x3b0)<=.001f||x*x+y*y<move*.0625;
}
/* 51290 uses the requested displacement if traversal failed or the
 * nearest node is a fallback. During an upward step the same adjustment
 * applies only when the solved position did not gain height. */
static void C1PWFinish(unsigned char*p,unsigned char*body,const float*from,int valid,int fallback){
 if(!valid||fallback||
    (C1PFFloat(p,0x3a0)>4.0f&&C1APF(body,0x34)>0&&C1APF(body,8)<=from[2])){
  for(unsigned j=0;j<3;j++)
   C1APSetF(body,j*4,(float)((double)from[j]+C1APF(body,0x2c+j*4)));
  C1APSetF(body,0x14,0);
  C1PFSetShort(p,0x38a,2047);
  if(C1PFFloat(p,0x3b0)<=64.0f)C1PFSetFloat(p,0x3b0,64.0f);
 }
}
#endif

/* GAME 4E5A0..4E62D after the final dispatch. Use original trajectory
 * bases, not the last link or last actor position. No ownership transfer.
 * Caller publishes the angular trajectory before active prone work and
 * the independent outer link, then checks the owner before continuing. */
#ifndef G_COD1_ACTOR_OUTER_TRANSFORM_H
#define G_COD1_ACTOR_OUTER_TRANSFORM_H
#include <stdint.h>
#include <string.h>
typedef struct {
 float position[3],angles[3];
} C1ActorTransform;
typedef struct {
 int angularType;
 float angularBase[3];
 int link;
} C1ActorOuterTransform;
static int C1ActorTransformCompare(const float *a,const float *b,int *changed){
 for(int i=0;i<3;i++){
  uint32_t x,y;
  memcpy(&x,a+i,4);memcpy(&y,b+i,4);
  if((x&0x7fffffffu)>=0x7f800000u||(y&0x7fffffffu)>=0x7f800000u)return 0;
  /* Finite x87 inputs compare numerically. The two zeros are equal. */
  if(x!=y&&((x|y)&0x7fffffffu))*changed=1;
 }
 return 1;
}
static int C1ActorOuterTransformPrepare(const C1ActorTransform *trajectory,
 const C1ActorTransform *current,C1ActorOuterTransform *out){
 C1ActorOuterTransform next={0};
 if(!trajectory||!current||!out||
    !C1ActorTransformCompare(trajectory->position,current->position,&next.link)||
    !C1ActorTransformCompare(trajectory->angles,current->angles,&next.link))return 0;
 next.angularType=1;
 memcpy(next.angularBase,current->angles,sizeof(next.angularBase));
 *out=next;
 return 1;
}
#endif

/* Normal unattached Actor with retained Sentient and no client or +110.
 * GAME 11E10 and 11C10. Plan exactly one enumeration at its call site.
 * The caller resolves the current Actor, Sentient and origin again after
 * processing each pass. No query ownership, contacts or touch dispatch here. */
#ifndef G_COD1_ACTOR_MOTION_AREA_H
#define G_COD1_ACTOR_MOTION_AREA_H
#include <stdint.h>
typedef enum { C1AreaTeam, C1AreaSecondary } C1ActorAreaPass;
typedef struct {
 float lo[3],hi[3];
 unsigned capacity,mask;
} C1ActorAreaQuery;
typedef enum { C1AreaInvalid=-1,C1AreaSkip=0,C1AreaReady=1 } C1ActorAreaResult;
static __declspec(noinline) C1ActorAreaResult C1ActorAreaPrepare(
 C1ActorAreaPass pass,unsigned team,const float origin[3],C1ActorAreaQuery *out){
 C1ActorAreaQuery stage;
 unsigned mx,nearMx=0x1f80;
 unsigned char fp[108];
 unsigned short cw=0x027f;
 if(!origin||!out)return C1AreaInvalid;
 if(pass==C1AreaTeam){
  if(team==4)return C1AreaSkip;
  if(!team||team>3)return C1AreaInvalid;
  stage.mask=0x20000u<<team;
 }else if(pass==C1AreaSecondary)stage.mask=0x800000;
 else return C1AreaInvalid;
 for(int i=0;i<3;i++)if(!(origin[i]>=-1048576&&origin[i]<=1048576))return C1AreaInvalid;
 stage.capacity=2048;
 __asm fnsave fp
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 for(int i=0;i<3;i++){
  float extent=i==2?52.f:40.f;
  stage.lo[i]=origin[i]-extent;
  stage.hi[i]=origin[i]+extent;
 }
 __asm ldmxcsr mx
 __asm frstor fp
 *out=stage;
 return C1AreaReady;
}
#endif

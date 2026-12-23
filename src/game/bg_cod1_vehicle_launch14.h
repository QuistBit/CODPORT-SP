#ifndef BG_COD1_VEHICLE_LAUNCH14_H
#define BG_COD1_VEHICLE_LAUNCH14_H
#include <limits.h>
#include "bg_cod1_vehicle_graph14.h"
#include "bg_cod1_turret_bullet.h"
#include "bg_cod1_vehicle_ordnance.h"
typedef struct {float axis[3][3],origin[3];} C1VFire14Muzzle;
/* 40C6D -> 493B0 -> 254B0. The spread passed by this method is zero.
 * DB80 still advances the shared CRT state twice. E030 is called on
 * both sides of the launch boundary. Keep the 50 ms prestep. */
static int C1VFire14_Launch(const C1VFire14Muzzle*m,int now,int speed,
                           uint32_t *seed,C1VFire14Rocket*out){
 unsigned char env[108];uint32_t mx,nearest=0x1f80;unsigned short cw=0x027f;
 C1VFire14Rocket v;float dir[3];unsigned k;int ok=1;
 if(!m||!out||!seed||now<0||now>INT_MAX-30000||speed<=0||
    C1V14_Overlap(m,sizeof(*m),out,sizeof(*out))||C1V14_Overlap(m,sizeof(*m),seed,4)||
    C1V14_Overlap(seed,4,out,sizeof(*out)))return 0;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 for(k=0;k<3;k++){
  dir[k]=(float)((double)m->axis[0][k]*16);
  v.origin[k]=m->origin[k];
  if(!isfinite(dir[k])||!isfinite(v.origin[k]))ok=0;
 }
 if(ok){
  C1TB_Normalize(dir);C1TB_Normalize(dir);
  ok=isfinite(dir[0])&&isfinite(dir[1])&&isfinite(dir[2])&&(dir[0]||dir[1]||dir[2]);
 }
 if(ok){
  v.baseTime=now-50;v.due=now+30000;
  for(k=0;k<3;k++)v.velocity[k]=(float)((double)speed*dir[k]);
  C1VG14_VectorAngles(dir,v.angles);
 }
 __asm ldmxcsr mx
 __asm frstor env
 if(ok){C1TB_Draw(seed);C1TB_Draw(seed);*out=v;}
 return ok;
}
#endif

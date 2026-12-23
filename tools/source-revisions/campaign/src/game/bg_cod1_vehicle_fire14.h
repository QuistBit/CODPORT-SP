#ifndef BG_COD1_VEHICLE_FIRE14_H
#define BG_COD1_VEHICLE_FIRE14_H
#include <limits.h>
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_turret_bullet.h"
#include "../qcommon/cod1_native_start_origin.h"

typedef struct {int count,first,event;} C1VFire14Plan;
typedef struct {float axis[3][3],origin[3];} C1VFire14Muzzle;
typedef struct {float origin[3],velocity[3],angles[3];int baseTime,due;} C1VFire14Rocket;
/* 4085B. Query each flash at the time of its shot. In particular a
 * later missing tag cannot undo an already delivered first bullet. */
static int C1VFire14_Plan(const C1V14Definition*d,const C1V14Record*r,C1VFire14Plan*out){
 C1VFire14Plan p={1,C1VT14_FLASH,0x9f};
 if(!d||!r||!out||(unsigned)d->quadBarrel>1||(unsigned)r->barrelPair>1||
    r->tags[C1VT14_BARREL]<0||C1V14_Overlap(d,sizeof(*d),out,sizeof(*out))||
    C1V14_Overlap(r,sizeof(*r),out,sizeof(*out)))return 0;
 if(d->quadBarrel){
  p.count=2;p.event=0xa9+r->barrelPair;p.first+=2*r->barrelPair;
 }
 *out=p;return 1;
}
/* 45B40 -> F440. Local rows in the DObj result omit the fourth
 * column. Preserve each order of multiplication before the f32 stores. */
static int C1VFire14_World(const C1V14Record*r,const float local[4][3],C1VFire14Muzzle*m){
 float basis[3][3];unsigned i,k;
 if(!C1NSO_Transform(r->origin,r->angles,local[3],m->origin))return 0;
 C1VF14_Basis(r->angles,basis[0],basis[1],basis[2]);
 for(i=0;i<3;i++){
  double length=0;
  for(k=0;k<3;k++){
   double x=(double)local[i][0]*basis[0][k],y=(double)local[i][1]*basis[1][k];
   double z=(double)local[i][2]*basis[2][k];
   m->axis[i][k]=(float)((k==1||(i&&k==2))?y+z+x:x+y+z);
   length+=(double)m->axis[i][k]*m->axis[i][k];
  }
  if(!(length>0&&isfinite(length)))return 0;
 }
 return 1;
}
/* 40918..40C17. The optional ten-degree correction follows the
 * driver's aim on a single barrel only. A short sightline moves the
 * origin back along the physical flash direction by the barrel length. */
static int C1VFire14_Correct(const C1V14Record*r,int occupied,int count,C1VFire14Muzzle*m){
 unsigned i;
 if((unsigned)r->aimCorrection>1||(unsigned)occupied>1||count<1||count>2)return 0;
 if(r->aimCorrection){
  if(!(r->barrelLength>=0&&isfinite(r->barrelLength)))return 0;
  for(i=0;i<3;i++){
   m->origin[i]=(float)((double)m->origin[i]-(double)r->barrelLength*m->axis[0][i]);
   if(!isfinite(m->origin[i]))return 0;
  }
 }else if(occupied&&count==1){
  float dir[3],want[3],actual[3],side[3],up[3];
  for(i=0;i<3;i++)dir[i]=(float)((double)r->values190[i]-m->origin[i]);
  if(!isfinite(C1VG14_Normalize(dir)))return 0;
  C1VG14_VectorAngles(m->axis[0],actual);C1VG14_VectorAngles(dir,want);
  for(i=0;i<2;i++){
   float offset;
   if(!C1VC14_Difference(actual[i],want[i],&offset))return 0;
   if(offset>10)offset=10;
   if(offset< -10)offset=-10;
   if(!C1VC14_Difference(actual[i],offset,actual+i))return 0;
  }
  C1VF14_Basis(actual,m->axis[0],side,up);
 }
 return 1;
}
static int C1VFire14_Muzzle(const C1V14Record*r,const float local[4][3],int occupied,
                           int count,C1VFire14Muzzle*out){
 unsigned char env[108];uint32_t mx,nearest=0x1f80;unsigned short cw=0x027f;int ok;
 C1VFire14Muzzle m;
 if(!r||!local||!out||C1V14_Overlap(r,sizeof(*r),out,sizeof(*out))||
    C1V14_Overlap(local,48,out,sizeof(*out)))return 0;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 ok=C1VFire14_World(r,local,&m)&&C1VFire14_Correct(r,occupied,count,&m);
 __asm ldmxcsr mx
 __asm frstor env
 if(ok)*out=m;
 return ok;
}
/* 40C9F projects the negated barrel direction, not a world point.
 * Neither a second flash nor a driver correction changes that axis. */
static int C1VFire14_Recoil(const C1V14Definition*d,const C1V14Record*r,
                           const float local[4][3],C1V14Jolt*out){
 unsigned char env[108];uint32_t mx,nearest=0x1f80;unsigned short cw=0x027f;int ok;
 C1VFire14Muzzle m;C1V14Jolt j;
 if(!r||!d||!local||!out||C1V14_Overlap(r,sizeof(*r),out,sizeof(*out))||
    C1V14_Overlap(d,sizeof(*d),out,sizeof(*out))||C1V14_Overlap(local,48,out,sizeof(*out)))return 0;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 ok=C1VFire14_World(r,local,&m);
 if(ok){
  float v[3]={-m.axis[0][0],-m.axis[0][1],-m.axis[0][2]};
  ok=C1VF14_ProjectImpulse(d,r,0,v,1,0,0,&j);
 }
 __asm ldmxcsr mx
 __asm frstor env
 if(ok)*out=j;
 return ok;
}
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

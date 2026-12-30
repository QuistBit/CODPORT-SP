#ifndef BG_COD1_TURRET_BIPOD_H
#define BG_COD1_TURRET_BIPOD_H
/* GAME 23A20 / 233D0. Decode once per WeaponDef, then merge the current
 * entity's spawn vars into a private copy. No borrowed text survives spawn. */
#include "bg_cod1_turret_resources.h"
#include <stdlib.h>
#include <limits.h>
#include <float.h>
#include <errno.h>
typedef struct {
 C1TRWeapon weapon;
 int index,rifle,stance,convergenceMs;
 float rangeSquared;
} C1TRPlaced;
enum { C1TR_OVERRIDE_COUNT=8 };
static const char *const c1trOverride[C1TR_OVERRIDE_COUNT]={
 "leftarc","rightarc","toparc","bottomarc","convergencetime","maxrange","damage","accuracy"
};

static int C1TR_BipodDefinition(const cwDef_t *d,int index,C1TRPlaced *out){
 C1TRPlaced v;double rifle;
 if(!d||!out)return 0;
 memset(&v,0,sizeof(v));
 if(!C1TR_ReadBipod(d,index,&v.weapon))return 0;
 rifle=CW_Number(d,"rifleBullet");
 if(rifle!=1)return 0;
 v.index=index;v.rifle=(int)rifle;v.stance=c1trBipod[index].stanceId;
 *out=v;return 1;
}
static int C1TR_Placement(const C1TRPlaced *defaults,
                         const char *const fields[C1TR_OVERRIDE_COUNT],C1TRPlaced *out){
 C1TRPlaced v;int i,ok=1;char *end;long damage;
 double values[C1TR_OVERRIDE_COUNT],seconds,range;
 unsigned char env[108];unsigned mx,nearest=0x1f80;const unsigned short cw=0x027f;
 if(!defaults||!fields||!out||defaults->index<0||defaults->index>=C1TR_BIPOD_COUNT||
    defaults->stance!=c1trBipod[defaults->index].stanceId||defaults->rifle!=1||
    !memchr(defaults->weapon.script,0,sizeof(defaults->weapon.script))||
    strcmp(c1trBipod[defaults->index].script,defaults->weapon.script))return 0;
 v=*defaults;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 for(i=0;i<4;i++)values[i]=defaults->weapon.arc[i];
 values[4]=defaults->weapon.convergenceSeconds;values[5]=defaults->weapon.maxRange;
 damage=defaults->weapon.damage;values[7]=defaults->weapon.accuracy;
 for(i=0;i<C1TR_OVERRIDE_COUNT;i++)if(fields[i]){
  const char *s=fields[i];
  errno=0;
  if(i==6){
   damage=strtol(s,&end,10);
   if(errno||s==end||*end||damage<INT_MIN||damage>INT_MAX){ok=0;break;}
  }else{
   values[i]=strtod(s,&end);
   if(errno||s==end||*end||!isfinite(values[i])||fabs(values[i])>1000000.0){ok=0;break;}
  }
 }
 if(ok){
  for(i=0;i<4;i++){
   if(values[i]>180){ok=0;break;}
   v.weapon.arc[i]=values[i]<0?0:(float)values[i];
  }
  /* Seconds and range overrides are still doubles at the native scale
   * and square. Only the results are stored as an integer and a float. */
  seconds=values[4]<0?0:values[4];range=values[5];
  v.weapon.convergenceSeconds=(float)seconds;v.convergenceMs=(int)(seconds*1000.0+0.5);
  v.weapon.maxRange=(float)range;v.rangeSquared=range>0?(float)(range*range):FLT_MAX;
  v.weapon.damage=damage<0?0:(int)damage;
  v.weapon.accuracy=values[7]<0?0:values[7]>1?1:(float)values[7];
 }
 __asm ldmxcsr mx
 __asm frstor env
 if(!ok)return 0;
 *out=v;return 1;
}
#endif

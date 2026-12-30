/* Release x86. No allocation wrappers in this translation unit. */
#include <stdio.h>
#include "cod1_actor_aim_weight14.h"
__declspec(dllexport) __declspec(noinline) int Game48(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,unsigned t,float w){
 return C1AAW14_SetWeight(d,n,count,t,w,.05f,1);
}
#undef GAMEDLL
#undef COD1_ACTOR_AIM_WEIGHT14_H
#define C1AAW14_SetWeight OracleWeight
#define C1AAW14_SetWeightInner OracleInner
#include "cod1_actor_aim_weight14.h"
__declspec(dllexport) __declspec(noinline) int Oracle48(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,unsigned t,float w){
 return OracleWeight(d,n,count,t,w,.05f,1);
}
static c1agt14Definition_t d[2078];
static c1atl14Node_t n[2078],m[2078];
int main(void){
 unsigned i,mx,now;unsigned short cw,prior;
 for(i=0;i<2078;i++){
  if(i){d[i].parent=(i-1)/2;d[d[i].parent].children++;}
  n[i].rate=1;
 }
 d[1].flags=4;memcpy(m,n,sizeof n);
 __asm fnstcw prior
 __asm stmxcsr mx
 cw=(prior&~0xc00)|0x800;
 now=(mx&~0x6000)|0x4000;
 __asm fldcw cw
 __asm ldmxcsr now
 for(i=0;i<6;i++){
  unsigned observed,t=i==4?2078:283-i;
  float w=i==3?-1.f:.35f;
  int ok=Game48(d,n,2078,t,w);
  unsigned short after;
  __asm fnstcw after
  __asm stmxcsr observed
  if(after!=cw||observed!=now)return 2;
  if(ok!=(i!=3&&i!=4)||Oracle48(d,m,2078,t,w)!=ok||memcmp(n,m,sizeof n))return 3;
 }
 __asm fldcw prior
 __asm ldmxcsr mx
 puts("x86 release: outputs and FP controls agree");
 return 0;
}

#undef COD1_ACTOR_AIM_WEIGHT14_H
#define C1AAW14_SetWeightInner OracleInner
#define C1AAW14_SetWeight Oracle
#include "src/qcommon/reference.h"
#undef C1AAW14_SetWeight
#undef C1AAW14_SetWeightInner
static int writes;
static int CountWrite(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,unsigned target,float weight,float time,float rate){
 CHECK(n!=cod1GenericActors[0].nodes);
 ++writes;
 return C1AAW14_SetWeight(d,n,count,target,weight,time,rate);
}
#define C1AAW14_SetWeight CountWrite

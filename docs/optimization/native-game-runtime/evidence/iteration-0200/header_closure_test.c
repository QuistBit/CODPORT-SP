#include <assert.h>
#include <fenv.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef PINNED_CONTEXT
#include "pinned/cod1_actor_knob_all14.h"
#else
#include "cod1_actor_knob_all14.h"
#endif
static c1agt14Definition_t d[4]={{0,3,0},{0,0,0},{0,0,0},{0,0,0}};
int main(void){c1atl14Node_t n[4],saved[4];int rounds[]={FE_TONEAREST,FE_DOWNWARD,FE_UPWARD,FE_TOWARDZERO};unsigned i,j;int(*helper)(const c1agt14Definition_t*,const c1atl14Node_t*,unsigned,unsigned,unsigned,unsigned char*)=C1AGT49_SiblingPaths;
 for(i=0;i<4;i++){unsigned char mask[4];memset(n,0,sizeof(n));for(j=0;j<4;j++){n[j].rate=1;n[j].currentWeight=1;n[j].goalWeight=1;}assert(!fesetround(rounds[i]));assert(helper(d,n,4,1,0,mask)==1&&mask[0]&&mask[1]&&mask[2]&&mask[3]);assert(C1AKA14_Select(d,n,4,1,0,1,.25f,1,0)&&fegetround()==rounds[i]&&n[1].goalWeight==1&&!n[2].goalWeight&&!n[3].goalWeight);memcpy(saved,n,sizeof(n));assert(!C1AKA14_Select(d,n,4,1,0,1,.25f,1,2)&&!memcmp(saved,n,sizeof(n)));}
 printf("PASS HEADER_CLOSURE modes=4 typed_actual_helper_and_knob=PASS\n");return 0;}

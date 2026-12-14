#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include "g_cod1_actor_read_phase.h"
#include <stddef.h>
#include <stdio.h>
#include <assert.h>
#include "registry.inc"
#include "../qcommon/cod1_actor_source_pose14.h"
#include "g_cod1_actor_prone_pose.inc"
#include "controller.h"
static cod1ActorRecord_t owner;
static void words(void*out,int n){
 unsigned v;
 for(int k=0;k<n;k++){assert(scanf("%u",&v)==1);memcpy((char*)out+4*k,&v,4);}
}
int main(void){
 int j,now,requested,claimed,n=0,writes=0,skips=0,declined=0,miss=0,match=0,blocked=0,changed=0;
 while(scanf("%d%d%d%d",&j,&now,&requested,&claimed)==4){
  c1apr14State_t copy={0};
  uint32_t src[6],expected[6],bone[8];float dst[8],wire[6],test[6]={1};
  assert(j==n++);words(src,6);words(expected,6);words(bone,8);
  memcpy(&copy.disabled,src,24);memset(dst,0xa5,sizeof dst);
  int result=EvaluateClientPose(&copy,now,claimed,dst);
  assert(result==requested+claimed);
  if(memcmp(dst,bone,32)){
    for(int k=0;k<8;k++)printf("diff %d %d %08x %08x\n",j,k,C1ASP14_Bits(dst[k]),bone[k]);
    return 2;
  }
  assert(!memcmp(&copy.disabled,expected,24));
  changed+=memcmp(src,expected,24)!=0;
  memcpy(owner.nativeData.actor.zeroCells+3,src,24);
  assert(ActorPronePosePacket(&owner,now,wire)&&C1ASP14_ControllerValid(wire));
  assert(!memcmp(owner.nativeData.actor.zeroCells+3,src,24));
  if(!requested){skips++;assert(!wire[0]);continue;}
  if(!claimed){declined++;continue;}
  ++writes;
  memcpy(test+1,bone,16);memcpy(test+5,bone+7,4);
  int fits=C1ASP14_ControllerValid(test);
  if(!fits)++blocked;
  if(src[0]){assert(!wire[0]);++miss;}
  else{assert(fits&&!memcmp(test,wire,sizeof wire));++match;}
  printf("row %d %d %d %d\n",j,!!src[0],fits,wire[0]!=0);
 }
 assert(n==81);
 printf("PASS %d writes=%d skips=%d refused=%d changed=%d ordinary=%d support=%d incompatible=%d\n",n,writes,skips,declined,changed,match,miss,blocked);
 return 0;
}

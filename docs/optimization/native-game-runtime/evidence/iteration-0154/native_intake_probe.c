/* SPDX-License-Identifier: GPL-3.0-or-later
 * Integration-readiness diagnostic: complete actual CG transition/event TUs.
 * Authored outer centity storage, full32 states and bounded effect callback.
 * Original cursor expectations reuse the qualified E0151 contract, not a
 * substitute implementation of GAME or a fresh original binary execution. */
#define C1EventProbe C1UnusedArgumentRegression
#include "event_dispatch_probe.c"
#undef C1EventProbe
#include <setjmp.h>
#include <stdint.h>
void C1SnapshotTransitionFixture(centity_t *cent);
static void cursorBegin(int ignored){(void)ignored;begin();strictSource=0;before();}
static jmp_buf intakeAbort;
static int intakeCalls,intakeBound;
static intptr_t QDECL C1IntakeTrap(intptr_t code,...) {
 va_list ap;intptr_t r;va_start(ap,code);
 if(code==CG_S_STARTSOUND){
  const void*o=va_arg(ap,const void*);int e=va_arg(ap,int),c=va_arg(ap,int),h=va_arg(ap,int);
  if(intakeCalls==8){intakeBound=1;va_end(ap);longjmp(intakeAbort,1);}
  ++intakeCalls;r=probeTrap(code,o,e,c,h);
 }else if(code==CG_ERROR||code==CG_PRINT){const char*t=va_arg(ap,const char*);r=probeTrap(code,t);}
 else r=probeTrap(code);
 va_end(ap);return r;
}
static int32_t signed_bits(uint32_t x){int32_t y;memcpy(&y,&x,4);return y;}
static unsigned native_count(uint32_t end,uint32_t previous){
 uint32_t start=previous;
 if(!end)start=0;
 else{if(signed_bits(end-start)<0)start=0;if(signed_bits(end-start)>4)start=end-4;if(signed_bits(start)<signed_bits(end))return end-start;}
 return 0;
}
__declspec(dllexport) int C1EventProbe(void){
 static const uint32_t values[]={0,1,255,256,257,0x7fffffff,0x80000000,0xffffffff};
 int i,j,n,mismatches=0,bounded=0,unchanged=0;uint64_t digest=1469598103934665603ull;
 for(i=0;i<8;i++)for(j=0;j<8;j++){
  uint32_t end=values[i],previous=values[j];unsigned want=native_count(end,previous);entityState_t expectedState;
  cursorBegin(0);strictSource=0;intakeCalls=intakeBound=0;
  probeCent->nextState=probeCent->currentState;probeCent->nextState.eventSequence=signed_bits(end);
  for(n=0;n<MAX_EVENTS;n++){probeCent->nextState.events[n]=EV_GENERAL_SOUND;probeCent->nextState.eventParms[n]=n+1;}
  probeCent->previousEventSequence=signed_bits(previous);expectedState=probeCent->nextState;dllEntry(C1IntakeTrap);
  if(!setjmp(intakeAbort))C1SnapshotTransitionFixture(probeCent);
  if(memcmp(&expectedState,&probeCent->currentState,sizeof(expectedState)))return 90;
  ++unchanged;
  if(intakeBound)++bounded;
  if(intakeBound||(unsigned)intakeCalls!=want||(uint32_t)probeCent->previousEventSequence!=end){
   ++mismatches;printf("DIFF previous=%08x end=%08x native=%u port=%d cursor=%08x bounded=%d\n",previous,end,want,intakeCalls,(uint32_t)probeCent->previousEventSequence,intakeBound);
  }
  digest^=previous;digest*=1099511628211ull;digest^=end;digest*=1099511628211ull;digest^=(unsigned)intakeCalls+((uint64_t)intakeBound<<32);digest*=1099511628211ull;
 }
 printf("INTAKE cases=64 mismatches=%d bounded=%d unchanged=%d digest=%016llx\n",mismatches,bounded,unchanged,(unsigned long long)digest);
 /* Diagnostic PASS means the unsafe integration premise was reproduced.
  * It is explicitly not native cursor/source integration acceptance. */
 return mismatches>0&&bounded>0&&unchanged==64&&!trapFailures?0:91;
}

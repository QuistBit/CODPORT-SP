/* SPDX-License-Identifier: GPL-3.0-or-later
 * Complete actual CG event/snapshot/effect TUs and actual CG typed CNC helper.
 * Outer CG storage and ENGINE CNC-current trap are authored fixtures. */
#define C1EventProbe C1UnusedArgumentRegression
#include "event_dispatch_probe.c"
#undef C1EventProbe
#include <stdint.h>
void C1SnapshotResetFixture(centity_t*cent);
static c1nfQuery_t nativeQuery;
static c1nfSource_t nativeValue;
static entityState_t authorityState;
static c1neReceipt_t authorityOwner;
static int nativeAllow,nativeAction,nativeDone,nativeCalls,positionCalls,nativeCases;
static int nativeRead(void){return CG_CheckNativeEvents(probeCent,&nativeQuery,&nativeValue);}
static intptr_t QDECL C1NativeTrap(intptr_t code,...){
 va_list ap;intptr_t r=0;va_start(ap,code);
 if(code==C1NC_SYSCALL){const c1ncRequest_t*q=va_arg(ap,const c1ncRequest_t*);++nativeCalls;
  r=nativeAllow&&C1NC_Valid(q)&&q->source_kind==C1NC_NATIVE_SOURCE&&q->source_message==5&&!memcmp(&q->state,&authorityState,sizeof(authorityState))&&!memcmp(&q->source_owner,&authorityOwner,sizeof(authorityOwner));
 }else if(code==CG_S_STARTSOUND||code==CG_COD1_STARTALIASESOUND){
  const void*o=va_arg(ap,const void*);int e=va_arg(ap,int),c=va_arg(ap,int),h=va_arg(ap,int);r=probeTrap(code,o,e,c,h);
  if(nativeAction&&!nativeDone){int action=nativeAction;nativeDone=1;
   if(action==1)check(nativeRead(),"same-source native reentry succeeds");
   if(action==2)C1SnapshotResetFixture(probeCent);
   if(action==3){centity_t copy=*probeCent;C1SnapshotResetFixture(probeCent);*probeCent=copy;}
   if(action==4)nativeAllow=0;
   if(action==5)nativeQuery.message++;
   if(action==6)nativeValue.owner.serial++;
   if(action==7)probeCent->currentState.time++;
  }
 }else if(code==CG_S_UPDATEENTITYPOSITION){++positionCalls;r=probeTrap(code);if(nativeAction==8&&!nativeDone){nativeDone=1;C1SnapshotResetFixture(probeCent);}}
 else if(code==CG_ERROR||code==CG_PRINT){const char*t=va_arg(ap,const char*);r=probeTrap(code,t);}
 else r=probeTrap(code);
 va_end(ap);return r;
}
static int32_t signed_bits(uint32_t x){int32_t y;memcpy(&y,&x,4);return y;}
static unsigned original_prefix(uint32_t end,uint32_t previous,uint32_t*first){uint32_t start=previous;
 if(!end)start=0;else{if(signed_bits(end-start)<0)start=0;if(signed_bits(end-start)>4)start=end-4;}*first=start;
 return signed_bits(start)<signed_bits(end)?end-start:0;
}
static void native_sync(void){nativeValue.state=probeCent->currentState;authorityState=nativeValue.state;authorityOwner=nativeValue.owner;probeSnapshot.entities[0]=authorityState;before();}
static void native_begin(uint32_t end,uint32_t previous,int action){int i,at;
 begin();{centity_t initial=*probeCent;probeCent=cg_entities+MAX_CLIENTS;*probeCent=initial;probeCent->currentState.number=MAX_CLIENTS;}++nativeCases;CG_EventSnapshotChanged();strictSource=1;nativeAllow=1;nativeDone=0;nativeAction=action;nativeCalls=positionCalls=0;
 probeSnapshot.serverCommandSequence=7;probeSnapshot.numEntities=1;
 probeCent->currentState.eventSequence=signed_bits(end);probeCent->previousEventSequence=signed_bits(previous);
 for(i=0;i<MAX_EVENTS;i++){probeCent->currentState.events[i]=EV_GENERAL_SOUND;probeCent->currentState.eventParms[i]=i+1;}
 memset(&nativeQuery,0,sizeof(nativeQuery));memset(&nativeValue,0,sizeof(nativeValue));nativeQuery.version=C1NF_VERSION;nativeQuery.bytes=sizeof(nativeQuery);nativeQuery.message=5;nativeQuery.server_time=probeSnapshot.serverTime;nativeQuery.server_command=7;nativeQuery.entity=MAX_CLIENTS;strcpy(nativeQuery.marker,"c1n 1 0000000000000001 00000001 0000000000000001");
 nativeValue.owner.module_revision=1;nativeValue.owner.epoch=1;nativeValue.owner.serial=1;nativeValue.owner.entity=MAX_CLIENTS;nativeValue.owner.generation=1;nativeValue.owner.time=probeSnapshot.serverTime;
 at=cgs.gameState.dataCount;cgs.gameState.stringOffsets[CS_SOUNDS]=at;strcpy(cgs.gameState.stringData+at,nativeQuery.marker);cgs.gameState.dataCount+=49;
 native_sync();dllEntry(C1NativeTrap);
}
__declspec(dllexport) int C1EventProbe(void){
 static const uint32_t values[]={0,1,255,256,257,0x7fffffff,0x80000000,0xffffffff};
 int i,j,n,r;unsigned want;uint32_t first;uint64_t digest=1469598103934665603ull;
 for(i=0;i<8;i++)for(j=0;j<8;j++){
  native_begin(values[i],values[j],0);want=original_prefix(values[i],values[j],&first);r=nativeRead();
  check(r&&soundCount==(int)want,"native full32 prefix agrees with qualified original contract");check((uint32_t)probeCent->previousEventSequence==values[i],"native full32 cursor completes exactly");check(positionCalls==(want?1:0),"native preparation only for observable prefix");
  for(n=0;n<soundCount;n++)check(handles[n]==1001+(int)((first+(unsigned)n)&3u),"native ring slot/parameter order");
  check(!memcmp(&probeBefore,&probeCent->currentState,sizeof(probeBefore))&&!sourceChanges,"native packet unchanged through actual effects");
  soundCount=positionCalls=0;check(nativeRead()&&!soundCount&&!positionCalls,"stable native source does not replay or prepare");
  digest^=values[j];digest*=1099511628211ull;digest^=values[i];digest*=1099511628211ull;digest^=want;digest*=1099511628211ull;
 }
 for(i=1;i<=8;i++){
  native_begin(2,0,i);r=nativeRead();
  if(i==1){check(r&&soundCount==2&&probeCent->previousEventSequence==2,"native reentry consumes prefix once");continue;}
  check(!r&&soundCount==(i==8?0:1)&&probeCent->previousEventSequence==(i==8?0:1),"native callback/reset/revocation aborts without completion store");
  if(i==4)nativeAllow=1;if(i==5)--nativeQuery.message;if(i==6)--nativeValue.owner.serial;if(i==7)probeCent->currentState=authorityState;
  check(nativeRead()&&soundCount==2&&probeCent->previousEventSequence==2,"native retry resumes consumed prefix");
 }
 native_begin(17,0,0);probeCent->currentState.eType=ET_EVENTS+EV_GLOBAL_SOUND;probeCent->currentState.eventParm=3;native_sync();
 check(nativeRead()&&soundCount==1&&probeCent->previousEventSequence==1,"native event-only cursor once");soundCount=positionCalls=0;check(nativeRead()&&!soundCount&&!positionCalls,"native event-only never falls through to ring");
 native_begin(2,0,0);nativeAllow=0;check(!nativeRead()&&!soundCount&&!positionCalls&&probeCent->previousEventSequence==0,"revoked native source refuses before prefix/preparation");
 native_begin(2,0,0);nativeValue.owner.generation++;check(!nativeRead()&&!soundCount&&probeCent->previousEventSequence==0,"forged owner cannot select native domain");
 native_begin(2,0,0);check(!CG_CheckNativeEvents(probeCent,NULL,&nativeValue)&&!CG_CheckNativeEvents(probeCent,&nativeQuery,NULL)&&!soundCount,"missing typed source refuses");
 printf("NATIVE cases=%d checks=%d failures=%d digest=%016llx\n",nativeCases,checks,trapFailures,(unsigned long long)digest);return trapFailures?1:0;
}

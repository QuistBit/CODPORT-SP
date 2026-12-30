/* Actual VM_Call/native metadata and server reader, authored DLL/module/map
 * leaves. No GAME behavior, original module loader, renderer or QVM execution
 * is replaced or accepted by this component. */
#include "server.h"
#include "../qcommon/vm_local.h"
#include <stdio.h>
#include <setjmp.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"evaluation:%d %s\n",__LINE__,#x);exit(1);}}while(0)
server_t sv;serverStatic_t svs;vm_t *gvm,*currentVM,*lastVM;
qboolean com_errorEntered;int vm_debugLevel;
cvar_t *sv_gametype,*sv_reloading;
static cvar_t single;static vm_t module,other;static int hasWorld=1,mode,depth,calls,cleanupCalls,groups;
static jmp_buf escaped;
static int expectedTarget=1000;
static struct { void *memory; uint64_t ticket; } pending;
static int abortCleanups,explicitReleases;
qboolean CM_HasV59(void){return hasWorld;}
void QDECL Com_Printf(const char *format,...){(void)format;}
void QDECL Com_Error(int code,const char *format,...){(void)code;(void)format;CHECK(0);}
int VM_CallCompiled(vm_t *vm,int *args){(void)vm;(void)args;CHECK(0);return 0;}
int VM_CallInterpreted(vm_t *vm,int *args){(void)vm;(void)args;CHECK(0);return 0;}
#include "vm_invocation.inc"
#include "vm_call_production.inc"
#include "vm_before_free_production.inc"
#include "sv_cod1_dobj_evaluation.inc"
static int refused(void){cod1DObjEvaluation_t value,before;memset(&value,0xa5,sizeof(value));before=value;CHECK(!SV_Cod1DObjEvaluationRead(&value));CHECK(!memcmp(&value,&before,sizeof(value)));return 1;}
static void release(vm_t*vm){CHECK(vm->invocationIdentity==0);CHECK(refused());cleanupCalls++;}
static void abort_release(void *context){
 vmInvocation_t raw;void *memory;
 CHECK(context==&pending&&pending.memory&&pending.ticket);
 CHECK(!VM_Cod1InvocationRead(currentVM,&raw));
 CHECK(!vmInvocationAbort.cookie&&!VM_Cod1InvocationClearAbort(pending.ticket));
 memory=pending.memory;pending.memory=NULL;pending.ticket=0;free(memory);abortCleanups++;
 VM_Cod1InvocationAbort(); /* callback recursion cannot release twice */
 CHECK(!VM_Cod1InvocationArmAbort(abort_release,&pending));
 CHECK(VM_Call(&other,GAME_CLIENT_THINK,29)==17);
 CHECK(!VM_Cod1InvocationRead(currentVM,&raw));
}
static void hold(void){
 CHECK(!pending.memory&&!pending.ticket);
 pending.memory=malloc(64);CHECK(pending.memory);memset(pending.memory,0x71,64);
 pending.ticket=VM_Cod1InvocationArmAbort(abort_release,&pending);CHECK(pending.ticket);
 CHECK(!VM_Cod1InvocationArmAbort(abort_release,&pending));
 CHECK(!VM_Cod1InvocationClearAbort(0));
 CHECK(!VM_Cod1InvocationClearAbort(pending.ticket==UINT64_MAX?1:pending.ticket+1));
}
static void complete(void){
 CHECK(pending.memory&&pending.ticket&&VM_Cod1InvocationClearAbort(pending.ticket));
 CHECK(!VM_Cod1InvocationClearAbort(pending.ticket));
 free(pending.memory);pending.memory=NULL;pending.ticket=0;explicitReleases++;
}
static int QDECL entry(int command,...){va_list a;int target=0,budget=0;cod1DObjEvaluation_t before,after;vmInvocation_t raw;
 calls++;depth++;va_start(a,command);target=va_arg(a,int);if(command==GAME_RUN_FRAME_SLICE)budget=va_arg(a,int);va_end(a);
 CHECK(VM_Cod1InvocationRead(currentVM,&raw)||vmInvocationSerial==UINT64_MAX);
 if(currentVM!=gvm||command!=GAME_RUN_FRAME&&command!=GAME_RUN_FRAME_SLICE||vmInvocationSerial==UINT64_MAX){CHECK(refused());depth--;return 17;}
 CHECK(SV_Cod1DObjEvaluationRead(&before)&&before.target==target&&before.command==command&&before.vm==(uintptr_t)gvm);
 CHECK(before.context==gvm->invocationIdentity&&before.serial&&before.invocation);
 CHECK(!SV_Cod1DObjEvaluationRead(NULL));
 if(depth>1){CHECK(command==GAME_RUN_FRAME_SLICE&&budget==7);if(mode==21)hold();depth--;return 31;}
 CHECK(target==expectedTarget);
 switch(mode){
 case 1:CHECK(VM_Call(gvm,GAME_CLIENT_THINK,29)==17);goto resumed;
 case 2:CHECK(VM_Call(&other,GAME_RUN_FRAME,55)==17);goto resumed;
 case 3:CHECK(VM_Call(gvm,GAME_RUN_FRAME_SLICE,target+50,7)==31);goto resumed;
 resumed:CHECK(SV_Cod1DObjEvaluationRead(&after)&&after.serial!=before.serial&&after.invocation==before.invocation&&after.context==before.context&&after.target==target);break;
 case 4:module.beforeFree=release;VM_BeforeFree(gvm);CHECK(refused());break;
 case 5:module.beforeFree=release;VM_BeforeFree(gvm);VM_Cod1InvocationAssign(gvm);CHECK(gvm->invocationIdentity!=before.context&&refused());break;
 case 6:com_errorEntered=qtrue;CHECK(refused());com_errorEntered=qfalse;CHECK(SV_Cod1DObjEvaluationRead(&after));break;
 case 7:hasWorld=0;CHECK(refused());hasWorld=1;sv.state=SS_DEAD;CHECK(refused());sv.state=SS_GAME;single.integer=GT_FFA;CHECK(refused());single.integer=GT_SINGLE_PLAYER;break;
 case 8:VM_Cod1InvocationForget(&other);CHECK(SV_Cod1DObjEvaluationRead(&after)&&after.serial!=before.serial&&after.invocation==before.invocation);break;
 case 9:module.beforeFree=release;VM_BeforeFree(gvm);longjmp(escaped,1);break;
 case 10:sv.state=SS_LOADING;sv.restarting=qtrue;CHECK(SV_Cod1DObjEvaluationRead(&after)&&after.target==target);sv.state=SS_GAME;sv.restarting=qfalse;break;
 case 11:{void *dll=gvm->dllHandle;gvm->dllHandle=NULL;CHECK(refused());gvm->dllHandle=dll;break;}
 case 12:VM_Cod1InvocationAbort();CHECK(gvm->invocationIdentity==before.context&&refused());longjmp(escaped,1);break;
 case 13:hold();CHECK(VM_Call(gvm,GAME_CLIENT_THINK,29)==17);CHECK(pending.memory&&vmInvocationAbort.cookie==pending.ticket);CHECK(VM_Call(&other,GAME_RUN_FRAME,55)==17);CHECK(pending.memory);CHECK(VM_Call(gvm,GAME_RUN_FRAME_SLICE,target+50,7)==31);CHECK(SV_Cod1DObjEvaluationRead(&after)&&after.serial!=before.serial&&after.invocation==before.invocation);complete();break;
 case 14:hold();break; /* actual owner Leave must release */
 case 15:hold();VM_Cod1InvocationAbort();CHECK(!pending.memory&&!pending.ticket&&refused());longjmp(escaped,1);break;
 case 16:hold();module.beforeFree=release;VM_BeforeFree(gvm);CHECK(pending.memory&&refused());break;
 case 17:hold();VM_Cod1InvocationForget(gvm);CHECK(pending.memory&&refused());complete();break;
 case 18:{uint64_t stale;hold();stale=pending.ticket;complete();hold();CHECK(pending.ticket!=stale&&!VM_Cod1InvocationClearAbort(stale));break;}
 case 19:hold();VM_Cod1InvocationAbort();CHECK(!pending.memory&&refused());CHECK(VM_Call(&other,GAME_CLIENT_THINK,29)==17);CHECK(refused());break;
 case 20:CHECK(!VM_Cod1InvocationArmAbort(NULL,&pending)&&!vmInvocationAbort.cookie);break;
 case 21:CHECK(VM_Call(gvm,GAME_RUN_FRAME_SLICE,target+50,7)==31);CHECK(!pending.memory&&refused());break;
 case 22:hold();VM_Cod1InvocationForget(&other);CHECK(pending.memory&&SV_Cod1DObjEvaluationRead(&after));complete();break;
 case 23:vmInvocationAbortSerial=UINT64_MAX-1;hold();CHECK(pending.ticket==UINT64_MAX);complete();CHECK(!VM_Cod1InvocationArmAbort(abort_release,&pending));CHECK(SV_Cod1DObjEvaluationRead(&after));break;

 }
 depth--;return 31;
}
static void setup(void){memset(&module,0,sizeof(module));memset(&other,0,sizeof(other));memset(&sv,0,sizeof(sv));memset(&single,0,sizeof(single));sv.serverId=97;sv.state=SS_GAME;single.integer=GT_SINGLE_PLAYER;sv_gametype=&single;gvm=&module;module.dllHandle=(void*)100;module.entryPoint=entry;other.dllHandle=(void*)200;other.entryPoint=entry;VM_Cod1InvocationAssign(&module);VM_Cod1InvocationAssign(&other);depth=0;com_errorEntered=qfalse;hasWorld=1;}
int main(void){int i;cod1DObjEvaluation_t receipt;uint64_t prior=0;
 setup();CHECK(refused());groups++;
 for(i=0;i<9;i++){mode=i;CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==31);CHECK(refused());CHECK(vmInvocationSerial>prior);prior=vmInvocationSerial;VM_Cod1InvocationAssign(&module);VM_Cod1InvocationAssign(&other);groups++;}
 mode=0;CHECK(VM_Call(gvm,GAME_OPEN_FRAME,expectedTarget)==17&&refused());groups++;
 mode=10;CHECK(VM_Call(gvm,GAME_RUN_FRAME_SLICE,expectedTarget,9)==31&&refused());groups++;
 mode=11;CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==31&&refused());groups++;
 mode=9;if(!setjmp(escaped)){VM_Call(gvm,GAME_RUN_FRAME,expectedTarget);CHECK(0);}depth=0;CHECK(refused());VM_Cod1InvocationAssign(&module);groups++;
 mode=0;expectedTarget=1050;CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==31&&refused());groups++;
 mode=12;if(!setjmp(escaped)){VM_Call(gvm,GAME_RUN_FRAME,expectedTarget);CHECK(0);}depth=0;CHECK(refused());mode=0;CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==31&&refused());groups++;
 CHECK(!VM_Cod1InvocationArmAbort(abort_release,&pending)&&!VM_Cod1InvocationClearAbort(1));groups++;
 for(i=13;i<=23;i++){
  setup();mode=i;
  if(i==15){if(!setjmp(escaped)){VM_Call(gvm,GAME_RUN_FRAME,expectedTarget);CHECK(0);}depth=0;}
  else CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==31);
  CHECK(refused()&&!pending.memory&&!pending.ticket&&!vmInvocationAbort.cookie);groups++;
 }
 memset(&receipt,0,sizeof(receipt));vmInvocationSerial=UINT64_MAX;CHECK(VM_Call(gvm,GAME_RUN_FRAME,expectedTarget)==17&&refused());groups++;
 CHECK(cleanupCalls==4&&abortCleanups==6&&explicitReleases==5);printf("VM_EVALUATION_RESULT groups=%d calls=%d cleanup=%d abort_cleanups=%d explicit_releases=%d passed actual_vm_call=1 authored_module_map=1\n",groups,calls,cleanupCalls,abortCleanups,explicitReleases);return 0;
}

/* Actual clock producer and actual S_Update body. Authored timer, critical
 * section and legacy mixer leaves; no driver/renderer/gameplay imitation. */
#include "snd_local.h"
#include "snd_cod1_native_clock.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
snd_t snd;channel_t s_channels[MAX_CHANNELS];int s_paintedtime;void*crit=(void*)1;
qboolean com_errorEntered;static cvar_t scaleCvar,pauseCvar,otherScale,showCvar;
cvar_t*com_timescale=&scaleCvar,*cl_paused=&pauseCvar;static cvar_t*s_show=&showCvar;
static uint32_t tick;static int depth,calls,fault,nested,addCalls,threadCalls,leaveFault;
void QDECL Com_Printf(const char*f,...){(void)f;}
void Sys_EnterCriticalSection(void*lock){assert(lock);++depth;}
void Sys_LeaveCriticalSection(void*lock){assert(lock&&depth);if(leaveFault){leaveFault=0;S_Cod1NativeClockRetire();}--depth;}
#include "snd_cod1_native_clock.inc"
int Sys_Milliseconds(void){int f=fault;assert(depth);++calls;fault=0;
 if(f==1)pauseCvar.integer++;
 if(f==2)scaleCvar.value=2;
 if(f==3)com_timescale=NULL;
 if(f==4)crit=(void*)2;
 if(f==5)snd.s_soundStarted=0;
 if(f==6)com_errorEntered=qtrue;
 if(f==7)S_Cod1NativeClockRetire();
 if(f==8)nested=S_Cod1NativeClockFrame();
 if(f==9){SNCReceipt r;memset(&r,0xa5,sizeof(r));nested=S_Cod1NativeClockRead(&r);assert(!nested&&r.serial==0xa5a5a5a5a5a5a5a5ull);}
 if(f==10){S_Cod1NativeClockRetire();nested=S_Cod1NativeClockBegin();}
 return (int)tick;
}
void S_AddLoopSounds(void){SNCReceipt r;++addCalls;Sys_EnterCriticalSection(crit);assert(S_Cod1NativeClockRead(&r)&&r.now==tick);Sys_LeaveCriticalSection(crit);}
void S_UpdateThread(void){++threadCalls;}
#include "native_clock_update_actual.inc"
static SNCReceipt readClock(void){SNCReceipt r;Sys_EnterCriticalSection(crit);assert(S_Cod1NativeClockRead(&r)&&S_Cod1NativeClockCurrent(&r));Sys_LeaveCriticalSection(crit);return r;}
static void world(void){assert(!depth);crit=(void*)1;snd.s_soundStarted=1;snd.s_soundMute=1;com_errorEntered=qfalse;com_timescale=&scaleCvar;cl_paused=&pauseCvar;memset(&scaleCvar,0,sizeof(scaleCvar));memset(&pauseCvar,0,sizeof(pauseCvar));memset(&otherScale,0,sizeof(otherScale));scaleCvar.value=1;tick=100;calls=fault=nested=addCalls=threadCalls=leaveFault=0;Sys_EnterCriticalSection(crit);S_Cod1NativeClockRetire();Sys_LeaveCriticalSection(crit);}
int main(void){unsigned groups=0,k;SNCReceipt first,r,before,poison;int n;uint64_t incarnation;
 world();memset(&poison,0xa5,sizeof(poison));r=poison;assert(!S_Cod1NativeClockRead(&r)&&!memcmp(&r,&poison,sizeof(r)));++groups;
 assert(S_Cod1NativeClockBegin());first=readClock();assert(first.now==100&&first.previous==100&&!first.frame&&!first.paused&&first.scale==1&&calls==1);incarnation=first.audio_instance;++groups;
 tick=150;scaleCvar.value=.5f;S_Update();r=readClock();assert(r.frame==1&&r.now==150&&r.delta==50&&r.scale==.5f&&r.previous_scale==1&&!addCalls&&!threadCalls&&!S_Cod1NativeClockCurrent(&first));++groups;
 tick=200;pauseCvar.integer=1;scaleCvar.value=2;S_Update();r=readClock();assert(r.paused&&r.pause_at==200&&r.scale==.5f&&!r.resume_delta);++groups;
 tick=300;scaleCvar.value=3;S_Update();r=readClock();assert(r.now==300&&r.paused&&r.pause_at==200&&r.scale==.5f&&!r.resume_delta);++groups;
 tick=500;pauseCvar.integer=0;S_Update();r=readClock();assert(!r.paused&&!r.pause_at&&r.resume_delta==300&&r.previous_scale==.5f&&r.scale==3);++groups;
 tick=550;S_Update();r=readClock();assert(!r.resume_delta&&r.previous_scale==3&&r.scale==3&&r.delta==50);++groups;
 for(k=0;k<2;k++){tick+=50;scaleCvar.value=k?-1:0;S_Update();r=readClock();assert(r.scale==1);++groups;}
 before=r;n=calls;scaleCvar.value=4;tick=999;assert(S_Cod1NativeClockCurrent(&before));r=readClock();assert(!memcmp(&r,&before,sizeof(r))&&calls==n);++groups;
 r.now++;assert(!S_Cod1NativeClockCurrent(&r));r=before;r.scale=.5f;assert(!S_Cod1NativeClockCurrent(&r));++groups;
 snd.s_soundMute=0;S_Update();assert(addCalls==1&&threadCalls==1&&readClock().now==999);++groups;
 Sys_EnterCriticalSection(crit);S_Cod1NativeClockRetire();Sys_LeaveCriticalSection(crit);assert(!S_Cod1NativeClockCurrent(&before)&&S_Cod1NativeClockBegin());assert(readClock().audio_instance!=incarnation);++groups;
 world();tick=0xfffffff0u;assert(S_Cod1NativeClockBegin());tick=0x20;assert(S_Cod1NativeClockFrame());r=readClock();assert(r.delta==48&&r.now==0x20);++groups;
 for(k=1;k<=10;k++){world();assert(S_Cod1NativeClockBegin());before=readClock();tick=150;fault=k;
  if(k==1||k==2||k==8||k==9){assert(S_Cod1NativeClockFrame()&&!nested);r=readClock();assert(r.now==150&&r.frame==1&&calls==2);if(k==1)assert(r.paused&&r.pause_at==150);if(k==2)assert(r.scale==2);}
  else{assert(!S_Cod1NativeClockFrame()&&!S_Cod1NativeClockCurrent(&before));if(k==10)assert(!nested);}
  assert(!depth);++groups;
 }
 world();assert(S_Cod1NativeClockBegin());before=readClock();tick=150;leaveFault=1;assert(!S_Cod1NativeClockFrame()&&!S_Cod1NativeClockCurrent(&before)&&!depth);++groups;
 world();assert(S_Cod1NativeClockBegin());before=readClock();snd.s_soundStarted=0;n=calls;S_Update();assert(calls==n&&!S_Cod1NativeClockCurrent(&before)&&!addCalls&&!threadCalls);++groups;
 world();assert(S_Cod1NativeClockBegin());{uint32_t nan=0x7fc00000;memcpy(&scaleCvar.value,&nan,4);}assert(!S_Cod1NativeClockFrame()&&!S_Cod1NativeClockRead(&r));++groups;
 world();assert(S_Cod1NativeClockBegin());pauseCvar.integer=1;{uint32_t nan=0x7fc00000;memcpy(&scaleCvar.value,&nan,4);}assert(S_Cod1NativeClockFrame()&&readClock().scale==1);pauseCvar.integer=0;assert(!S_Cod1NativeClockFrame());++groups;
 world();assert(S_Cod1NativeClockBegin());sncClock.frame=UINT64_MAX;assert(!S_Cod1NativeClockFrame()&&!S_Cod1NativeClockRead(&r));++groups;
 world();assert(S_Cod1NativeClockBegin());sncSerial=sncClock.serial=UINT64_MAX-1;assert(!S_Cod1NativeClockFrame()&&sncSerial==UINT64_MAX&&!S_Cod1NativeClockBegin()&&!S_Cod1NativeClockRead(&r));++groups;
 assert(!depth);printf("PASS %u actual native sound clock groups; actual S_Update, timer/lock/legacy leaves\n",groups);return 0;
}

/* Actual publication service, actual VM invocation metadata and extracted
 * actual GAME publisher/trap. Server storage/broadcast and outer factory
 * current/direct predicates are explicit authored leaves, not whole GAME. */
#include <assert.h>
#include <stdint.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include "bg_cod1_native_sound_bank.h"
#define MAX_CONFIGSTRINGS 2560
#define MAX_GAMESTATE_CHARS 16000
#define CS_SOUNDS 288
#define SS_LOADING 1
#define SS_GAME 2
#define GT_SINGLE_PLAYER 2
#define GAME_INIT 0
#define GAME_RUN_FRAME 8
#define GAME_RUN_FRAME_SLICE 15
typedef struct vm_s {uint64_t invocationIdentity;void*dllHandle,*entryPoint;} vm_t;
typedef struct {vm_t*vm;uint64_t instance,serial,invocation;uintptr_t dll,entry;int command;const int*arguments;} vmInvocation_t;
static vm_t module,*gvm=&module,*currentVM;
#include "vm_invocation.inc"
static struct {int state,restarting,serverId;char*configstrings[MAX_CONFIGSTRINGS];}sv;
static struct {int time;}svs;
/* Match the one cvar member accessed by the production service. */
typedef struct {int integer;}testCvar_t;
static testCvar_t gameType={GT_SINGLE_PLAYER},*sv_gametype=&gameType;
static int com_errorEntered,writes,fault,currentOK,currentCalls,currentFault,trapCalls;
static char gscSoundIndices[256][128];
static int args[2]={GAME_RUN_FRAME,100};
static void store(int index,const char*value){char*copy=malloc(strlen(value)+1);assert(copy);strcpy(copy,value);free(sv.configstrings[index]);sv.configstrings[index]=copy;}
static void SV_SetConfigstring(int index,const char*value){
    if(sv.configstrings[index]&&!strcmp(value,sv.configstrings[index]))return;
    store(index,value);writes++;
    if(fault==1){vmInvocation_t parent=vmCurrentInvocation;int nested[2]={99,100};uint64_t call;fault=0;call=VM_Cod1InvocationEnter(gvm,nested);VM_Cod1InvocationLeave(&parent,call);}
    else if(fault==2){fault=0;sv.serverId++;}
    else if(fault==3){fault=0;store(CS_SOUNDS+9,"foreign");}
    else if(fault==4 && index==CS_SOUNDS+1){fault=0;currentOK=0;}
}
#include "sv_cod1_native_sound_bank.inc"
static int dispatch(int operation,...){const c1nsRequest_t*q;va_list ap;assert(operation==C1NS_SYSCALL);trapCalls++;va_start(ap,operation);q=va_arg(ap,const c1nsRequest_t*);va_end(ap);return SV_Cod1NativeSoundIndex(q);}
static int(*syscall)(int,...)=dispatch;
#include "game_trap.inc"
#define C1_ITEM_OWNER_MAP 2
typedef struct {struct {int owner_kind;uint64_t map_epoch;}items;int time;char sounds[256][128];}GscTurretFactoryLease;
static int GscTurretFactoryCurrent(GscTurretFactoryLease*l){++currentCalls;if(currentFault&&currentCalls==4){store(CS_SOUNDS+1,"tampered");currentFault=0;}return currentOK&&!memcmp(l->sounds,gscSoundIndices,sizeof(l->sounds));}
static int GscTurretFactoryDirect(GscTurretFactoryLease*l){return currentOK&&!memcmp(l->sounds,gscSoundIndices,sizeof(l->sounds));}
static int Cod1ScriptSoundText(const char*s){return C1NS_Name(s);}
#include "game_producer.inc"
static void reset(GscTurretFactoryLease*l){int i;
    for(i=0;i<MAX_CONFIGSTRINGS;i++){free(sv.configstrings[i]);sv.configstrings[i]=NULL;}
    memset(gscSoundIndices,0,sizeof(gscSoundIndices));memset(l,0,sizeof(*l));l->items.owner_kind=C1_ITEM_OWNER_MAP;l->items.map_epoch=77;l->time=100;
    sv.state=SS_GAME;sv.restarting=0;sv.serverId=7;svs.time=100;com_errorEntered=0;currentVM=gvm;
    module.dllHandle=(void*)1;module.entryPoint=(void*)2;VM_Cod1InvocationAbort();VM_Cod1InvocationAssign(gvm);VM_Cod1InvocationEnter(gvm,args);
    writes=fault=currentCalls=currentFault=trapCalls=0;currentOK=1;
}
int main(void){GscTurretFactoryLease l;c1nsRequest_t q;char marker[64];int before,i,groups=0;
    reset(&l);assert(GscTurretFactorySoundSet(&l,1,"loop")&&writes==2&&trapCalls==2);
    C1NS_Marker(marker,77,7,module.invocationIdentity);assert(!strcmp(C1NS_String(0),marker)&&!strcmp(C1NS_String(1),"loop"));++groups;
    assert(GscTurretFactorySoundSet(&l,2,"cooldown")&&writes==3&&!strcmp(C1NS_String(2),"cooldown"));before=writes;
    assert(GscTurretFactorySoundSet(&l,1,"loop")&&writes==before);++groups;
    reset(&l);store(CS_SOUNDS+2,"sound/legacy.wav");assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!writes&&!C1NS_String(0)[0]&&!C1NS_String(1)[0]&&!strcmp(gscSoundIndices[1],"loop"));++groups;
    reset(&l);fault=1;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==1&&C1NS_String(0)[0]&&!C1NS_String(1)[0]);++groups;
    reset(&l);fault=2;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==1&&!C1NS_String(1)[0]);++groups;
    reset(&l);fault=3;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==1&&!C1NS_String(1)[0]&&!strcmp(C1NS_String(9),"foreign"));++groups;
    reset(&l);fault=4;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&writes==2&&!strcmp(C1NS_String(1),"loop")&&!strcmp(gscSoundIndices[1],"loop"));++groups;
    reset(&l);currentFault=1;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!strcmp(C1NS_String(1),"tampered"));++groups;
    reset(&l);l.items.owner_kind=1;assert(GscTurretFactorySoundSet(&l,1,"legacy")&&!writes&&!trapCalls);++groups;
    reset(&l);currentOK=0;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!gscSoundIndices[1][0]&&!writes);++groups;
    reset(&l);{char*large=malloc(MAX_GAMESTATE_CHARS);memset(large,'x',MAX_GAMESTATE_CHARS-2);large[MAX_GAMESTATE_CHARS-2]=0;store(1,large);free(large);}assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!writes);++groups;
    reset(&l);currentVM=NULL;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!writes);++groups;
    reset(&l);sv.restarting=1;assert(!GscTurretFactorySoundSet(&l,1,"loop")&&!writes);++groups;
    reset(&l);assert(GscTurretFactorySoundSet(&l,1,"loop"));before=writes;memset(&q,0,sizeof(q));q.version=1;q.bytes=sizeof(q);q.operation=C1NS_VERIFY;q.index=1;q.epoch=77;q.target_time=100;memcpy(q.aliases,gscSoundIndices,sizeof(q.aliases));
    assert(SV_Cod1NativeSoundIndex(&q)&&writes==before);q.aliases[2][0]='x';assert(!SV_Cod1NativeSoundIndex(&q)&&writes==before);++groups;
    for(i=0;i<7;i++){reset(&l);memset(&q,0,sizeof(q));q.version=1;q.bytes=sizeof(q);q.operation=C1NS_PUBLISH;q.index=1;q.epoch=77;q.target_time=100;strcpy(q.aliases[1],"loop");
        if(i==0)q.version++;if(i==1)q.bytes--;if(i==2)q.index=0;if(i==3)q.epoch=0;if(i==4)q.reserved=1;if(i==5)q.target_time++;if(i==6)q.aliases[1][0]='"';
        assert(!SV_Cod1NativeSoundIndex(&q)&&!writes);
    }++groups;
    reset(&l);assert(GscTurretFactorySoundSet(&l,1,"loop"));VM_Cod1InvocationAssign(gvm);VM_Cod1InvocationEnter(gvm,args);before=writes;
    assert(!GscTurretFactorySoundSet(&l,2,"cooldown")&&writes==before);++groups;
    reset(&l);printf("PASS %d actual GAME publisher/ENGINE bank groups; real VM metadata, authored storage and owner leaves\n",groups);return 0;
}

#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <setjmp.h>
#include "q_shared.h"
#include "bg_cod1_native_sound_bind.h"
static void*bindingPointers[128];static int bindingAllocations;
static void*binding_calloc(size_t n,size_t size){void*p=calloc(n,size);int i;if(p){for(i=0;i<128;i++)if(!bindingPointers[i]){bindingPointers[i]=p;bindingAllocations++;return p;}abort();}return p;}
static void binding_free(void*p){int i;if(p)for(i=0;i<128;i++)if(bindingPointers[i]==p){bindingPointers[i]=NULL;bindingAllocations--;break;}free(p);}
#include "fresh_support.inc"
#include "cl_cod1_native_sound_entity.inc"
#include "cl_cod1_native_sound_bind.inc"
typedef struct {int currentValid;entityState_t currentState;}centity_t;
static centity_t cg_entities[MAX_GENTITIES];
static struct {snapshot_t*snap;int time;}cg;
static snapshot_t bindSnapshot;
#include "client_trap.inc"
#include "bind_trap.inc"
#include "cg_cod1_native_sound_entity.inc"
#include "cg_cod1_native_sound_bind.inc"
static vm_t bindGame;
static int bindFault,bindQueries,bindResult,bindTraps;
static int tokenChecks;
static int token_current(void*u){return ++tokenChecks<4&&CNR_Current(u);}
static const c1nbRequest_t*bindInput;
static jmp_buf bindJump;
int SV_Cod1NativeSoundEntitySnapshotRead(unsigned slot,const entityState_t*expected,int time,const char*marker,c1neReceipt_t*out){
 vmInvocation_t parent=vmCurrentInvocation;vm_t*previous=currentVM;uint64_t call;int a[3]={C1NE_CURRENT_COMMAND,0,0};
 assert(slot==MAX_CLIENTS&&time==100&&!strcmp(marker,CG_ConfigString(CS_SOUNDS))&&!memcmp(expected,&cl.parseEntities[9],sizeof(*expected)));bindQueries++;
 if(bindFault==1)return 0;currentVM=&bindGame;call=VM_Cod1InvocationEnter(&bindGame,a);
 if(bindFault==2&&bindInput)((c1nbRequest_t*)bindInput)->resource.alias[0]='X';
 if(bindFault==3)cl.parseEntities[9].time++;
 if(bindFault==4){vmInvocation_t nested=vmCurrentInvocation;int b[2]={99,0};uint64_t id;currentVM=cgvm;id=VM_Cod1InvocationEnter(cgvm,b);VM_Cod1InvocationLeave(&nested,id);currentVM=&bindGame;}
 if(bindFault==5)cgState.stringData[cgState.stringOffsets[CS_SOUNDS+1]]='X';
 if(bindFault==6)cg.time++;
 if(bindFault==7&&snaRows[1]&&snaBusy){S_Cod1LoadedInvalidate(s_knownSfx+snaRows[1]->handles[0]);bindFault=0;}
 if(bindFault==8&&snaPending){S_Cod1NativeAliasClear();bindFault=0;}
 if(bindFault==9&&snaRows[1]&&snaBusy){S_Cod1NativeAliasClear();bindFault=0;}
 if((bindFault==11&&snaPending)||(bindFault==12&&snaRows[1]&&snaBusy)){
  com_errorEntered=1;VM_Cod1InvocationAbort();S_Cod1NativeAliasClear();longjmp(bindJump,1);
 }
 VM_Cod1InvocationLeave(&parent,call);currentVM=previous;memset(out,0,sizeof(*out));out->module_revision=99;out->epoch=77;out->serial=bindFault==10&&bindQueries>1?6:5;out->entity=slot;out->generation=3;out->time=100;return 1;
}
static int binding_dispatch(int operation,const void*p){bindTraps++;if(operation==C1NC_SYSCALL)return CL_Cod1NativeSoundEntityCurrent(p);assert(operation==C1NB_SYSCALL);bindInput=p;bindResult=CL_Cod1NativeSoundBind(p);bindInput=NULL;return bindResult;}
static void bind_setup(void){setup();assert(!bindingAllocations);memset(&bindGame,0,sizeof(bindGame));bindGame.dllHandle=(void*)3;bindGame.entryPoint=(void*)4;VM_Cod1InvocationAssign(&bindGame);arguments[0]=CG_DRAW_ACTIVE_FRAME;currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);cls.state=CA_ACTIVE;
 memset(&cl.snap,0,sizeof(cl.snap));cl.snap.valid=1;cl.snap.messageNum=5;cl.snap.serverTime=100;cl.snap.serverCommandNum=7;cl.snap.numEntities=1;cl.snap.parseEntitiesNum=9;cl.snapshots[5]=cl.snap;cl.parseEntitiesNum=10;memset(cl.parseEntities+9,0,sizeof(entityState_t));cl.parseEntities[9].number=MAX_CLIENTS;
 memset(cg_entities,0,sizeof(cg_entities));cg_entities[MAX_CLIENTS].currentValid=1;cg_entities[MAX_CLIENTS].currentState=cl.parseEntities[9];memset(&bindSnapshot,0,sizeof(bindSnapshot));bindSnapshot.serverTime=100;bindSnapshot.serverCommandSequence=7;bindSnapshot.numEntities=1;bindSnapshot.entities[0]=cl.parseEntities[9];cg.snap=&bindSnapshot;cg.time=100;bindFault=bindQueries=bindTraps=bindResult=0;bindInput=NULL;
}
static int bind_read(unsigned index){return CG_Cod1NativeSoundBind(cg_entities+MAX_CLIENTS,index);}
int main(void){CNRLease l;SNABinding token,poison;uint64_t generation;int groups=0,n;
 assert(!InheritedResourceMain());assert(!bindingAllocations);
 bind_setup();assert(bind_read(1)&&snaRows[1]&&loads==1&&!draws&&bindQueries>2&&bindResult==1&&!snaPending&&!snaBusy);++groups;
 n=reads;generation=snaRows[1]->generation;assert(bind_read(1)&&reads==n&&loads==1&&snaRows[1]->generation==generation&&!draws);++groups;
 bind_setup();assert(bind_read(2)&&!snaRows[2]->loop&&loads==1&&!draws);++groups;
 bind_setup();assert(!bind_read(0)&&!bind_read(256)&&!bindTraps&&!loads&&!bindQueries);++groups;
 bind_setup();bindFault=1;assert(!bind_read(1)&&!reads&&!loads&&!snaRows[1]);++groups;
 bind_setup();bindFault=2;assert(!bind_read(1)&&!reads&&!loads&&!snaRows[1]);++groups;
 bind_setup();bindFault=3;assert(!bind_read(1)&&!reads&&!loads);++groups;
 bind_setup();bindFault=4;assert(!bind_read(1)&&!reads&&!loads);++groups;
 bind_setup();bindFault=5;assert(!bind_read(1)&&bindResult==1&&snaRows[1]&&!draws);++groups;
 bind_setup();bindFault=6;assert(!bind_read(1)&&bindResult==1&&snaRows[1]&&!draws);++groups;
 bind_setup();assert(bind_read(1));bindFault=7;assert(!bind_read(1)&&snaRows[1]&&!draws);++groups;
 bind_setup();bindFault=8;assert(!bind_read(1)&&!snaRows[1]&&!snaPending&&!bindingAllocations&&!snaBusy);++groups;
 bind_setup();assert(bind_read(1));bindFault=9;assert(!bind_read(1)&&!snaRows[1]&&!snaPending&&!bindingAllocations);++groups;
 bind_setup();bindFault=10;assert(!bind_read(1)&&!snaRows[1]&&!draws);++groups;
 bind_setup();table="name,sequence,file,channel,loop,type\nloop,1,a.wav,weapon,looping,loaded\nloop,2,b.wav,weapon,looping,loaded\n";assert(bind_read(1)&&snaRows[1]->plan.count==2&&loads==2&&!draws);++groups;
 bind_setup();table="name,sequence,file,channel,loop,type\nloop,1,a.wav,weapon,looping,loaded\nloop,2,b.wav,weapon,looping,loaded\n";invalidateAtLoad=2;assert(!bind_read(1)&&!snaRows[1]&&loads==2&&!snaPending&&!bindingAllocations);++groups;
 bind_setup();table="name,file,channel,loop,type,masterslave\nloop,a.wav,weapon,looping,loaded,0.5\n";assert(!bind_read(1)&&!loads&&!draws&&!snaRows[1]);++groups;
 bind_setup();assert(bind_read(1));memset(&l,0,sizeof(l));l.state=cl.gameState;l.server=cl.serverId;l.client_state=cls.state;l.scope=snaRows[1]->scope;assert(VM_Cod1InvocationRead(cgvm,&l.call));memset(&poison,0xa5,sizeof(poison));token=poison;tokenChecks=0;assert(!S_Cod1NativeAliasBind(&l.scope,&token,token_current,&l)&&tokenChecks==4&&!memcmp(&token,&poison,sizeof(token)));assert(S_Cod1NativeAliasBind(&l.scope,&token,CNR_Current,&l)&&S_Cod1NativeAliasBoundCurrent(&token));generation=token.generation;S_Cod1NativeAliasClear();assert(!S_Cod1NativeAliasBoundCurrent(&token)&&CG_Cod1NativeSoundRegister(1)&&snaRows[1]->generation!=generation);++groups;
 bind_setup();bindFault=11;if(!setjmp(bindJump)){bind_read(1);assert(!"expected abandoned pending allocation");}assert(!snaPending&&!snaBusy&&!bindingAllocations);com_errorEntered=0;bind_setup();assert(bind_read(1));++groups;
 bindFault=12;if(!setjmp(bindJump)){bind_read(1);assert(!"expected abandoned cached binding");}assert(!snaPending&&!snaBusy&&!bindingAllocations);com_errorEntered=0;bind_setup();assert(bind_read(1));++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations);printf("PASS %d current alias binding groups\n",groups);assert(groups==20);return 0;
}

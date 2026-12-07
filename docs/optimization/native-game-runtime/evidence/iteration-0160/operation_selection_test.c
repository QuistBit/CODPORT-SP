#include "q_shared.h"
#include "bg_cod1_native_sound_operation.h"
static int operationNative,operationFault,operationCalls;
static const c1noRequest_t*operationInput;
static void operation_callback(void);
#include "choice_prior.inc"
static void operation_callback(void){SNARow*r=snaRows[operationInput?operationInput->binding.resource.index:0];if(!operationInput||!operationFault)return;
 if(operationFault==1){((c1noRequest_t*)operationInput)->origin[0]=1;operationFault=0;}
 if(r&&r->choice_serial){if(operationFault==2)((c1noRequest_t*)operationInput)->cursor++;
 if(operationFault==3)S_Cod1NativeAliasClear();if(operationFault==4)S_Cod1LoadedInvalidate(s_knownSfx+r->handles[0]);operationFault=0;}
}
static void operation_world(unsigned kind){entityState_t*s;operationNative=0;operationFault=operationCalls=0;bind_setup();s=cl.parseEntities+9;
 s->pos.trType=TR_STATIONARY;s->loopSound=1;s->eventSequence=1;s->events[0]=C1NO_ALIAS_EVENT;s->eventParms[0]=2;cg_entities[MAX_CLIENTS].currentState=*s;bindSnapshot.entities[0]=*s;operationNative=1;
 table=kind==C1NO_LOOP?"name,sequence,file,channel,loop,type,probability\nloop,1,a.wav,weapon,looping,loaded,1\nloop,2,b.wav,weapon,looping,loaded,1\nloop,3,c.wav,weapon,looping,loaded,1\n":"name,sequence,file,channel,loop,type,probability\nshot,1,a.wav,weapon,nonlooping,loaded,1\nshot,2,b.wav,weapon,nonlooping,loaded,1\nshot,3,c.wav,weapon,nonlooping,loaded,1\n";
}
static int invoke_operation(unsigned kind,uint32_t cursor){return CG_Cod1NativeSoundOperation(cg_entities+MAX_CLIENTS,kind,cursor,cg_entities[MAX_CLIENTS].currentState.pos.trBase);}
int main(void){int groups=0,n;unsigned i;uint64_t serial;c1noRequest_t q;CNCLease capture;snapshot_t*ignored;int time;
 operationNative=0;assert(!ChoiceMain());
 for(i=1;i<=2;i++){operation_world(i);assert(invoke_operation(i,0)==C1NO_SELECTED&&operationCalls==1&&snaRows[i]&&snaRows[i]->choice_serial==1&&draws==2);++groups;}
 operation_world(C1NO_LOOP);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED);serial=snaRows[1]->choice_serial;n=reads;assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&snaRows[1]->choice_serial==serial+1&&reads==n&&draws==4);++groups;
 operation_world(C1NO_EVENT);operationNative=0;assert(!invoke_operation(C1NO_EVENT,0)&&!operationCalls&&!draws);++groups;
 operation_world(C1NO_EVENT);assert(!invoke_operation(C1NO_EVENT,1)&&!operationCalls&&!draws);++groups;
 operation_world(C1NO_LOOP);assert(!invoke_operation(C1NO_LOOP,1)&&!operationCalls&&!draws);++groups;
 operation_world(C1NO_EVENT);cg_entities[MAX_CLIENTS].currentState.events[0]=1;bindSnapshot.entities[0]=cg_entities[MAX_CLIENTS].currentState;cl.parseEntities[9]=bindSnapshot.entities[0];assert(!invoke_operation(C1NO_EVENT,0)&&!operationCalls);++groups;
 operation_world(C1NO_EVENT);cg_entities[MAX_CLIENTS].currentState.eventParms[0]=1;bindSnapshot.entities[0]=cg_entities[MAX_CLIENTS].currentState;cl.parseEntities[9]=bindSnapshot.entities[0];assert(!invoke_operation(C1NO_EVENT,0)&&operationCalls==1&&!draws);++groups;
 for(i=1;i<=4;i++){operation_world(C1NO_EVENT);operationFault=i;assert(!invoke_operation(C1NO_EVENT,0));if(i==1)assert(!draws);else assert(draws==2);if(i==2)assert(snaRows[2]->choice_serial==1);++groups;}
 operation_world(C1NO_EVENT);bindFault=1;assert(!invoke_operation(C1NO_EVENT,0)&&!draws&&!loads);++groups;
 operation_world(C1NO_EVENT);bindFault=4;assert(!invoke_operation(C1NO_EVENT,0)&&!draws);++groups;
 operation_world(C1NO_EVENT);memset(&q,0,sizeof(q));assert(CG_CNC_Capture(cg_entities+MAX_CLIENTS,&q.binding.entity,&ignored,&time));q.version=C1NO_VERSION;q.bytes=sizeof(q);q.operation=C1NO_EVENT;q.binding.version=C1NB_VERSION;q.binding.bytes=sizeof(q.binding);q.binding.resource.version=C1NR_VERSION;q.binding.resource.bytes=sizeof(q.binding.resource);q.binding.resource.index=2;strcpy(q.binding.resource.marker,q.binding.entity.marker);strcpy(q.binding.resource.alias,"shot");assert(C1NO_Valid(&q));q.bytes--;assert(!CL_Cod1NativeSoundOperation(&q)&&!draws);++groups;
 operation_world(C1NO_EVENT);cg_entities[MAX_CLIENTS].currentState.pos.trBase[0]=1;assert(!invoke_operation(C1NO_EVENT,0)&&!operationCalls);++groups;
 operation_world(C1NO_EVENT);assert(CG_Cod1NativeSoundLoop(cg_entities+MAX_CLIENTS)==1&&operationCalls==1);++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations&&groups==17);printf("PASS %d native operation selection groups; no playback ACK\n",groups);return 0;
}

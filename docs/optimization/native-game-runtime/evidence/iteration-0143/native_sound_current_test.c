#include "entity_fixture.inc"
static vm_t caller;
static int callerArgs[2]={12345,0},readMode,readCalls,otherCalls;
static int __cdecl caller_entry(int command,...){(void)command;otherCalls++;return 17;}
static int __cdecl other_entry(int command,...){(void)command;return 17;}
static int __cdecl live_game_entry(int command,...){va_list ap;c1neRequest_t*q;int bytes;
 if(command!=C1NE_CURRENT_COMMAND){otherCalls++;return 17;}
 va_start(ap,command);q=(c1neRequest_t*)(intptr_t)va_arg(ap,int);bytes=va_arg(ap,int);va_end(ap);readCalls++;
 assert(q&&bytes==sizeof(*q)&&C1NE_Valid(q)&&q->operation==C1NE_CURRENT);
 switch(readMode){
 case 1:return 0;
 case 2:q->state.time++;break;
 case 3:nativeEntities[q->entity].s.time++;break;
 case 4:C1NE_Find(q->entity)->owner.serial++;break;
 case 5:store(CS_SOUNDS+9,"foreign");break;
 case 6:svs.time++;break;
 case 7:sv.serverId++;break;
 case 8:VM_BeforeFree(gvm);break;
 case 9:VM_BeforeFree(&caller);break;
 case 10:assert(VM_Call(gvm,98765,0)==17);break;
 case 11:assert(VM_Call(&caller,98765,0)==17);break;
 case 12:{c1neReceipt_t out,poison;memset(&out,0xa5,sizeof(out));poison=out;assert(!SV_Cod1NativeSoundEntityRead(q->entity,&q->state,&out)&&!memcmp(&out,&poison,sizeof(out)));break;}
 case 13:com_errorEntered=1;VM_Cod1InvocationAbort();VM_BeforeFree(gvm);longjmp(errorReturn,1);
 case 14:caller.entryPoint=other_entry;break;
 case 15:sv.gentities=nativeEntities+1;break;
 case 16:c1nsRevision++;break;
 }
 return C1NE_OK;
}
static void live_setup(GscTurretFactoryLease*l,c1neRequest_t*q){
 fresh(l);assert(SV_Cod1NativeSoundEndGameModule());VM_BeforeFree(gvm);module.entryPoint=live_game_entry;VM_Cod1InvocationAssign(gvm);assert(SV_Cod1NativeSoundBeginGameModule(0));VM_Cod1InvocationEnter(gvm,args);two(l);
 memset(q,0,sizeof(*q));q->version=C1NE_VERSION;q->bytes=sizeof(*q);q->operation=C1NE_PUBLISH;q->epoch=77;q->serial=1;q->entity=MAX_CLIENTS;q->generation=1;q->target_time=100;nativeEntities[q->entity].s.number=q->entity;q->state=nativeEntities[q->entity].s;assert(trap_Cod1NativeSoundEntity(q)==C1NE_OK);
 memset(&caller,0,sizeof(caller));caller.dllHandle=(void*)4;caller.entryPoint=caller_entry;VM_Cod1InvocationAssign(&caller);currentVM=&caller;VM_Cod1InvocationEnter(&caller,callerArgs);readCalls=otherCalls=readMode=0;
}
int main(void){GscTurretFactoryLease l;c1neRequest_t q;c1neReceipt_t out,poison;vmInvocation_t before,after;int i,groups=0;
 assert(retained_entity_main()==0);
 live_setup(&l,&q);assert(VM_Cod1InvocationRead(&caller,&before));assert(SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&readCalls==1&&out.serial==1&&out.generation==1);assert(VM_Cod1InvocationRead(&caller,&after)&&after.serial==before.serial+2&&after.invocation==before.invocation&&currentVM==&caller);++groups;
 for(i=1;i<=11;i++){live_setup(&l,&q);readMode=i;memset(&out,0xa5,sizeof(out));poison=out;assert(!SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&readCalls==1&&!memcmp(&out,&poison,sizeof(out))&&!c1neReading);++groups;}
 live_setup(&l,&q);readMode=12;assert(SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&readCalls==1&&!c1neReading);++groups;
 live_setup(&l,&q);readMode=13;if(!setjmp(errorReturn)){SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out);assert(!"expected abandoned query");}assert(!c1neReading&&!c1nsModule.vm&&!c1nsHookVM);com_errorEntered=0;live_setup(&l,&q);assert(SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out));++groups;
 for(i=14;i<=16;i++){live_setup(&l,&q);readMode=i;memset(&out,0xa5,sizeof(out));poison=out;assert(!SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&readCalls==1&&!memcmp(&out,&poison,sizeof(out)));}++groups;
 live_setup(&l,&q);currentVM=gvm;assert(!SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&!readCalls);currentVM=NULL;assert(!SV_Cod1NativeSoundEntityRead(q.entity,&q.state,&out)&&!readCalls);currentVM=gvm;VM_Cod1InvocationEnter(gvm,args);q.operation=C1NE_CURRENT;assert(!trap_Cod1NativeSoundEntity(&q));++groups;
 fresh(&l);printf("PASS %d live owner VM boundary groups\n",groups);assert(groups==16);return 0;
}

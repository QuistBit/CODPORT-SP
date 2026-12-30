/* SPDX-License-Identifier: GPL-3.0-or-later
 * Actual ENGINE native source service, VM_Call/metadata and CG trap wrapper;
 * authored snapshot/registration/GAME entry leaves reused from E0146. */
static void source_callback(void);
#include "source_client_fixture.inc"
#include "source_trap.inc"
static int sourceMode,sourceTrapCalls;
static c1nfQuery_t *sourceBorrow;
static int native_source_dispatch(const void*input,void*out){int result;sourceTrapCalls++;sourceBorrow=(c1nfQuery_t*)input;result=CL_Cod1NativeEntitySourceRead(input,out);sourceBorrow=NULL;return result;}
static void source_callback(void){
 if(!sourceBorrow)return;
 switch(sourceMode){
 case 1:sourceBorrow->entity++;break;
 case 2:sourceBorrow->marker[6]='f';break;
 case 3:cl.snapshots[5].numEntities++;break;
 case 4:C1NE_Find(MAX_CLIENTS)->first_time++;break;
 case 5:C1NE_Find(MAX_CLIENTS)->owner.generation++;break;
 case 6:cl.parseEntities[9].eventSequence++;break;
 case 7:nativeEntities[MAX_CLIENTS].s.time++;break;
 }
}
static void source_setup(GscTurretFactoryLease*l,c1neRequest_t*q,c1nfQuery_t*n){
 sourceBorrow=NULL;sourceMode=sourceTrapCalls=0;client_setup(l,q);memset(n,0,sizeof(*n));n->version=C1NF_VERSION;n->bytes=sizeof(*n);n->message=5;n->server_time=100;n->server_command=7;n->entity=q->entity;strcpy(n->marker,c1nsOwned.marker);
}
static int source_read(c1nfQuery_t*q,c1nfSource_t*out){return trap_Cod1NativeEntitySourceRead(q,out);}
static void source_publish(c1neRequest_t*q){game_call_context(q->target_time);nativeEntities[q->entity].s=q->state;assert(trap_Cod1NativeSoundEntity(q)==C1NE_OK);client_call_context();}
static void unchanged(c1nfQuery_t*n,c1nfSource_t*out,const c1nfSource_t*poison){assert(!source_read(n,out)&&!memcmp(out,poison,sizeof(*out)));}
int main(void){
 GscTurretFactoryLease l;c1neRequest_t q;c1nfQuery_t n;c1nfSource_t out,poison;vmInvocation_t before,after;int i,groups=0;
 static const uint32_t values[]={0,1,255,256,257,0x7fffffff,0x80000000,0xffffffff};
 assert(retained_snapshot_main()==0);memset(&poison,0xa5,sizeof(poison));
 for(i=0;i<8;i++){
  source_setup(&l,&q,&n);q.state.eventSequence=(int)values[i];q.state.eventParm=177;q.state.time=4321;q.state.events[3]=172;q.state.eventParms[3]=233;source_publish(&q);
  cl.parseEntities[9]=q.state;cl.parseEntities[9].eventSequence&=255;out=poison;
  assert(VM_Cod1InvocationRead(cgvm,&before)&&source_read(&n,&out)&&readCalls==1&&sourceTrapCalls==1&&VM_Cod1InvocationRead(cgvm,&after)&&after.serial==before.serial+2);
  assert(!memcmp(&out.state,&q.state,sizeof(q.state))&&out.owner.entity==q.entity&&out.owner.generation==1&&out.owner.time==100&&out.owner.epoch==77);++groups;
 }
 source_setup(&l,&q,&n);q.state.eventSequence=256;source_publish(&q);cg_entities[q.entity].currentState=q.state;cgSnapshot.entities[0]=q.state;cl.parseEntities[9]=q.state;cl.parseEntities[9].eventSequence=0;
 assert(!client_read()&&!readCalls);out=poison;assert(source_read(&n,&out)&&out.state.eventSequence==256&&readCalls==1);++groups;
 for(i=1;i<=7;i++){source_setup(&l,&q,&n);sourceMode=i;out=poison;unchanged(&n,&out,&poison);assert(readCalls==1);}++groups;
 for(i=1;i<=7;i++)if(i!=6){source_setup(&l,&q,&n);clientFault=i;out=poison;unchanged(&n,&out,&poison);assert(readCalls==1);}++groups;
 for(i=1;i<=16;i++)if(i!=12&&i!=13){source_setup(&l,&q,&n);readMode=i;out=poison;unchanged(&n,&out,&poison);assert(readCalls==1);}++groups;
 source_setup(&l,&q,&n);readMode=12;assert(source_read(&n,&out)&&readCalls==1);++groups;
 source_setup(&l,&q,&n);readMode=13;out=poison;if(!setjmp(errorReturn)){source_read(&n,&out);assert(!"expected abandoned native source query");}assert(!memcmp(&out,&poison,sizeof(out))&&!c1neReading&&!c1nsModule.vm);com_errorEntered=0;source_setup(&l,&q,&n);assert(source_read(&n,&out));++groups;
 source_setup(&l,&q,&n);n.message=4;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.server_time=99;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);cl.snap.serverTime=cl.snapshots[5].serverTime=n.server_time=150;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.server_command++;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.snap_flags=SNAPFLAG_SERVERCOUNT;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);cl.snap.numEntities=cl.snapshots[5].numEntities=2;cl.parseEntities[10]=cl.parseEntities[9];cl.parseEntitiesNum=11;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.entity++;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.entity=MAX_CLIENTS-1;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.entity=MAX_GENTITIES;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);cl.parseEntitiesNum=9+MAX_PARSE_ENTITIES;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);cl.snapshots[5].messageNum=4;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.marker[47]=n.marker[47]=='0'?'1':'0';out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);n.reserved=1;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);sv.gentities=NULL;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);sv.gentitySize=sizeof(sharedEntity_t)-1;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);sv.num_entities=q.entity;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);nativeEntities[q.entity].s.time++;out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);memset(C1NE_Find(q.entity),0,sizeof(C1NERow));out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);callerArgs[0]=CG_INIT;VM_Cod1InvocationEnter(cgvm,callerArgs);out=poison;unchanged(&n,&out,&poison);assert(!readCalls);++groups;
 source_setup(&l,&q,&n);assert(!CL_Cod1NativeEntitySourceRead(&n,(c1nfSource_t*)&n)&&!readCalls);++groups;
 source_setup(&l,&q,&n);out=poison;assert(!CL_Cod1NativeEntitySourceRead(NULL,&out)&&!memcmp(&out,&poison,sizeof(out))&&!CL_Cod1NativeEntitySourceRead(&n,NULL)&&!readCalls);++groups;
 fresh(&l);printf("PASS %d native full source groups; query=%u source=%u; ordinary CG installation pending\n",groups,(unsigned)sizeof(c1nfQuery_t),(unsigned)sizeof(c1nfSource_t));return 0;
}

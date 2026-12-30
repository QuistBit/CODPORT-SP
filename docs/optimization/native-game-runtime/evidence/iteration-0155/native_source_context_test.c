/* SPDX-License-Identifier: GPL-3.0-or-later
 * Real typed getter -> authored CG storage installation -> actual CG native
 * source query/trap/ENGINE/VM providers. Ordinary snapshot writers are pending. */
static void context_callback(void);
#include "retained_source_fixture.inc"
#include "bg_cod1_native_sound_bind.h"
static int contextMode;
static c1nfQuery_t*contextQuery;
static c1nfSource_t*contextValue;
static void context_callback(void){
 if(!clientInput||!contextMode)return;
 switch(contextMode){
 case 1:((c1ncRequest_t*)clientInput)->source_owner.generation++;break;
 case 2:((c1ncRequest_t*)clientInput)->source_message++;break;
 case 3:contextQuery->message++;break;
 case 4:contextValue->owner.serial++;break;
 case 5:contextValue->state.eventSequence++;break;
 case 6:C1NE_Find(MAX_CLIENTS)->owner.generation++;break;
 case 7:C1NE_Find(MAX_CLIENTS)->first_time++;break;
 }
}
static void context_setup(GscTurretFactoryLease*l,c1neRequest_t*q,c1nfQuery_t*n,c1nfSource_t*value,uint32_t sequence){
 contextMode=0;contextQuery=n;contextValue=value;source_setup(l,q,n);q->state.eventSequence=(int)sequence;q->state.time=4321;q->state.eventParm=177;q->state.events[3]=172;q->state.eventParms[3]=233;source_publish(q);
 cl.parseEntities[9]=q->state;cl.parseEntities[9].eventSequence&=255;assert(source_read(n,value));
 cg_entities[q->entity].currentState=value->state;cgSnapshot.entities[0]=value->state;clientTrapCalls=readCalls=sourceTrapCalls=0;
}
static int context_read(c1nfQuery_t*n,c1nfSource_t*v){return CG_Cod1NativeSoundSourceCurrent(cg_entities+MAX_CLIENTS,n,v);}
int main(void){
 GscTurretFactoryLease l;c1neRequest_t q;c1nfQuery_t n;c1nfSource_t value;c1ncRequest_t input;vmInvocation_t before,after;int i,groups=0;
 static const uint32_t sequences[]={0,1,255,256,257,0x7fffffff,0x80000000,0xffffffff};
 assert(retained_source_main()==0);
 for(i=0;i<8;i++){
  context_setup(&l,&q,&n,&value,sequences[i]);assert(VM_Cod1InvocationRead(cgvm,&before)&&context_read(&n,&value)&&readCalls==1&&clientTrapCalls==1&&VM_Cod1InvocationRead(cgvm,&after)&&after.serial==before.serial+2);
  assert(!memcmp(&value.state,&cg_entities[MAX_CLIENTS].currentState,sizeof(value.state))&&!memcmp(&q.state,&value.state,sizeof(q.state)));++groups;
 }
 context_setup(&l,&q,&n,&value,256);assert(!client_read()&&!readCalls&&context_read(&n,&value)&&readCalls==1);++groups;
 for(i=1;i<=7;i++){context_setup(&l,&q,&n,&value,256);contextMode=i;assert(!context_read(&n,&value)&&readCalls==1);}++groups;
 for(i=1;i<=14;i++){context_setup(&l,&q,&n,&value,256);clientFault=i;assert(!context_read(&n,&value)&&readCalls==1);}++groups;
 for(i=1;i<=16;i++)if(i!=12&&i!=13){context_setup(&l,&q,&n,&value,256);readMode=i;assert(!context_read(&n,&value)&&readCalls==1);}++groups;
 for(i=0;i<3;i++){context_setup(&l,&q,&n,&value,256);if(i==0)value.owner.module_revision++;if(i==1)value.owner.serial++;if(i==2)value.owner.generation++;assert(!context_read(&n,&value)&&readCalls==1);}++groups;
 for(i=0;i<5;i++){context_setup(&l,&q,&n,&value,256);if(i==0)value.owner.epoch++;if(i==1)value.owner.entity++;if(i==2)value.owner.time++;if(i==3)value.owner.reserved=1;if(i==4)value.owner.module_revision=0;assert(!context_read(&n,&value)&&!readCalls);}++groups;
 context_setup(&l,&q,&n,&value,256);value.state.time++;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);value.state.time++;cg_entities[MAX_CLIENTS].currentState=value.state;cgSnapshot.entities[0]=value.state;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);n.message=4;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);cl.snapshots[5].numEntities=cl.snap.numEntities=2;cl.parseEntitiesNum=11;cl.parseEntities[10]=cl.parseEntities[9];assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);cl.parseEntitiesNum=9+MAX_PARSE_ENTITIES;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);cl.snapshots[5].messageNum=4;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);cgSnapshot.entities[0].time++;assert(!context_read(&n,&value)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);game_call_context(100);{c1neRequest_t old=q;q.operation=C1NE_RETIRE;assert(trap_Cod1NativeSoundEntity(&q)==1);q=old;q.generation++;q.serial++;assert(trap_Cod1NativeSoundEntity(&q)==1);}client_call_context();assert(!context_read(&n,&value)&&readCalls==1);++groups;
 context_setup(&l,&q,&n,&value,256);readMode=13;if(!setjmp(errorReturn)){context_read(&n,&value);assert(!"expected native context abort");}assert(!c1neReading&&!c1nsModule.vm);com_errorEntered=0;context_setup(&l,&q,&n,&value,256);assert(context_read(&n,&value));++groups;
 context_setup(&l,&q,&n,&value,256);readMode=12;assert(context_read(&n,&value)&&readCalls==1);++groups;
 context_setup(&l,&q,&n,&value,256);memset(&input,0,sizeof(input));input.version=C1NC_VERSION;input.bytes=sizeof(input);input.server_time=100;input.server_command=7;strcpy(input.marker,n.marker);input.state=value.state;input.source_kind=C1NC_NATIVE_SOURCE;input.source_message=n.message;input.source_owner=value.owner;
 input.source_kind=7;assert(!CL_Cod1NativeSoundEntityCurrent(&input)&&!readCalls);input.source_kind=C1NC_LEGACY_SOURCE;assert(!CL_Cod1NativeSoundEntityCurrent(&input)&&!readCalls);input.source_kind=C1NC_NATIVE_SOURCE;input.version=1;assert(!CL_Cod1NativeSoundEntityCurrent(&input)&&!readCalls);++groups;
 context_setup(&l,&q,&n,&value,256);assert(!CG_Cod1NativeSoundSourceCurrent(NULL,&n,&value)&&!CG_Cod1NativeSoundSourceCurrent(cg_entities+MAX_CLIENTS,NULL,&value)&&!CG_Cod1NativeSoundSourceCurrent(cg_entities+MAX_CLIENTS,&n,NULL)&&!readCalls);++groups;
 fresh(&l);printf("PASS %d native full-source CNC groups; CNC=%u binding=%u; ordinary CG installation/native32 cursor pending\n",groups,(unsigned)sizeof(c1ncRequest_t),(unsigned)sizeof(c1nbRequest_t));return 0;
}

static int __cdecl client_game_entry(int,...);
#include "live_fixture.inc"
#include "cg_public.h"
#include "client_snapshot_type.inc"
#ifndef PACKET_BACKUP
#define PACKET_BACKUP 32
#define PACKET_MASK (PACKET_BACKUP-1)
#endif
#ifndef MAX_PARSE_ENTITIES
#define MAX_PARSE_ENTITIES 2048
#endif
#define CA_ACTIVE 6
static struct {int state;}cls;
static struct {gameState_t gameState;int serverId,parseEntitiesNum;clSnapshot_t snap,snapshots[PACKET_BACKUP];entityState_t parseEntities[MAX_PARSE_ENTITIES];}cl;
static vm_t*cgvm=&caller;
#include "client_resource_scope.inc"
#include "cl_cod1_native_sound_entity.inc"
typedef struct {int currentValid;entityState_t currentState;}centity_t;
static centity_t cg_entities[MAX_GENTITIES];
static struct {snapshot_t*snap;int time;}cg;
static snapshot_t cgSnapshot;
static char cgMarker[49];
static int clientFault,clientTrapCalls,clientResult;
static const c1ncRequest_t*clientInput;
static const char*CG_ConfigString(int index){assert(index==CS_SOUNDS);return cgMarker;}
#include "client_trap.inc"
#include "cg_cod1_native_sound_entity.inc"
static int native_client_dispatch(const void*p){clientTrapCalls++;clientInput=p;clientResult=CL_Cod1NativeSoundEntityCurrent(p);clientInput=NULL;return clientResult;}
static int __cdecl client_game_entry(int command,...){va_list ap;int result;const c1neRequest_t*q;int bytes;
 if(command!=C1NE_CURRENT_COMMAND)return live_game_entry(command);
 va_start(ap,command);q=(const c1neRequest_t*)(intptr_t)va_arg(ap,int);bytes=va_arg(ap,int);va_end(ap);result=live_game_entry(command,(int)(intptr_t)q,bytes);
 switch(clientFault){case 1:cl.gameState.stringData[1]='x';break;case 2:cl.parseEntities[9].time++;break;case 3:cl.parseEntitiesNum++;break;case 4:cl.snapshots[5].serverTime++;break;case 5:cl.snap.messageNum++;break;case 6:((c1ncRequest_t*)clientInput)->state.time++;break;case 7:cl.serverId++;break;case 8:cg_entities[MAX_CLIENTS].currentState.time++;break;case 9:cgSnapshot.serverCommandSequence++;break;case 10:cg.snap=NULL;break;case 11:cg.time++;break;case 12:cg_entities[MAX_CLIENTS].currentValid=0;break;case 13:cgSnapshot.entities[0].time++;break;case 14:cgMarker[6]='f';break;}return result;
}
static void client_setup(GscTurretFactoryLease*l,c1neRequest_t*q){
 clientFault=clientTrapCalls=clientResult=0;clientInput=NULL;callerArgs[0]=CG_DRAW_ACTIVE_FRAME;live_setup(l,q);cls.state=CA_ACTIVE;memset(&cl,0,sizeof(cl));cl.serverId=sv.serverId;cl.gameState.stringOffsets[CS_SOUNDS]=1;strcpy(cl.gameState.stringData+1,c1nsOwned.marker);cl.gameState.dataCount=50;
 cl.snap.valid=1;cl.snap.messageNum=5;cl.snap.serverTime=100;cl.snap.serverCommandNum=7;cl.snap.numEntities=1;cl.snap.parseEntitiesNum=9;cl.snapshots[5]=cl.snap;cl.parseEntitiesNum=10;cl.parseEntities[9]=q->state;
 memset(cg_entities,0,sizeof(cg_entities));cg_entities[MAX_CLIENTS].currentValid=1;cg_entities[MAX_CLIENTS].currentState=q->state;memset(&cgSnapshot,0,sizeof(cgSnapshot));cgSnapshot.serverTime=100;cgSnapshot.serverCommandSequence=7;cgSnapshot.numEntities=1;cgSnapshot.entities[0]=q->state;cg.snap=&cgSnapshot;cg.time=100;strcpy(cgMarker,c1nsOwned.marker);
}
static int client_read(void){return CG_Cod1NativeSoundEntityCurrent(cg_entities+MAX_CLIENTS);}
static void game_call_context(int time){currentVM=gvm;args[0]=GAME_RUN_FRAME;args[1]=time;svs.time=time;VM_Cod1InvocationEnter(gvm,args);}
static void client_call_context(void){currentVM=&caller;VM_Cod1InvocationEnter(&caller,callerArgs);}
int main(void){GscTurretFactoryLease l;c1neRequest_t q,old;c1ncRequest_t raw;vmInvocation_t before,after;int i,groups=0;
 assert(retained_current_main()==0);
 client_setup(&l,&q);assert(VM_Cod1InvocationRead(cgvm,&before)&&client_read()&&clientTrapCalls==1&&readCalls==1&&VM_Cod1InvocationRead(cgvm,&after)&&after.serial==before.serial+2);++groups;
 for(i=1;i<=7;i++){client_setup(&l,&q);clientFault=i;assert(!client_read()&&readCalls==1);}++groups;
 for(i=8;i<=14;i++){client_setup(&l,&q);clientFault=i;assert(!client_read()&&clientResult==1&&readCalls==1);}++groups;
 client_setup(&l,&q);cg_entities[MAX_CLIENTS].currentValid=0;assert(!client_read()&&!clientTrapCalls);cg_entities[MAX_CLIENTS].currentValid=1;{centity_t other=cg_entities[MAX_CLIENTS];assert(!CG_Cod1NativeSoundEntityCurrent(&other));}++groups;
 client_setup(&l,&q);cgSnapshot.numEntities=2;cgSnapshot.entities[1]=q.state;assert(!client_read()&&!clientTrapCalls);++groups;
 client_setup(&l,&q);cl.snapshots[5].messageNum=4;assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);cl.parseEntitiesNum=9+MAX_PARSE_ENTITIES;assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);cl.snap.snapFlags=SNAPFLAG_SERVERCOUNT;assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);cgSnapshot.serverTime=cl.snap.serverTime=cl.snapshots[5].serverTime=99;assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);game_call_context(150);q.target_time=150;assert(trap_Cod1NativeSoundEntity(&q)==1&&C1NE_Find(q.entity)->first_time==100);client_call_context();assert(client_read());++groups;
 client_setup(&l,&q);game_call_context(200);old=q;q.operation=C1NE_RETIRE;assert(trap_Cod1NativeSoundEntity(&q)==1);q=old;q.target_time=200;q.serial=2;q.generation=2;assert(trap_Cod1NativeSoundEntity(&q)==1);client_call_context();assert(!client_read()&&!readCalls);cgSnapshot.serverTime=cl.snap.serverTime=cl.snapshots[5].serverTime=200;cg.time=200;assert(client_read());++groups;
 client_setup(&l,&q);cgMarker[47]=cgMarker[47]=='0'?'1':'0';strcpy(cl.gameState.stringData+1,cgMarker);assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);callerArgs[0]=CG_INIT;VM_Cod1InvocationEnter(cgvm,callerArgs);assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);readMode=10;assert(!client_read()&&readCalls==1);++groups;
 client_setup(&l,&q);readMode=11;assert(!client_read()&&readCalls==1);++groups;
 client_setup(&l,&q);readMode=9;assert(!client_read()&&readCalls==1);++groups;
 client_setup(&l,&q);memset(&raw,0,sizeof(raw));raw.version=C1NC_VERSION;raw.bytes=sizeof(raw);raw.server_time=100;raw.server_command=7;raw.state=q.state;strcpy(raw.marker,cgMarker);cl.snapshots[5].numEntities=MAX_ENTITIES_IN_SNAPSHOT+1;cl.parseEntitiesNum=9+cl.snapshots[5].numEntities;memset(cl.parseEntities,0,sizeof(cl.parseEntities));cl.parseEntities[9+MAX_ENTITIES_IN_SNAPSHOT]=q.state;assert(!CL_Cod1NativeSoundEntityCurrent(&raw)&&!readCalls);++groups;
 client_setup(&l,&q);cl.parseEntities[9].time++;assert(!client_read()&&!readCalls);++groups;
 client_setup(&l,&q);readMode=1;assert(!client_read()&&readCalls==1);++groups;
 client_setup(&l,&q);readMode=13;if(!setjmp(errorReturn)){client_read();assert(!"expected abandoned CG query");}assert(!c1neReading&&!c1nsModule.vm);com_errorEntered=0;client_setup(&l,&q);assert(client_read());++groups;
 fresh(&l);printf("PASS %d CG snapshot scope groups\n",groups);assert(groups==20);return 0;
}

#define main unused_factory_regression_main
#include "factory_frame_test.c"
#undef main
static void entity_setup(void){setup(0);accepted();closed(1000);fixture_entity_phase(1000,1);entityOwnerReads=0;}
static void routed(void){G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);}
static void must_refuse(const char*why){GscTurretFactoryRow row=gscFactoryTurrets[0];
 check(G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)==0,why);
 check(!gscTestBusy&&!gscFactoryTurretBusy&&gscFactoryTurrets[0].due==row.due&&gscFactoryTurrets[0].handler==row.handler,"entry refusal does not execute native worker");cases++;
}
int main(void){int i,before;GscEntityFramePhase phase,saved;GscEntityRef ref;GscTurretFactoryRow row;
 const int stages[]={G_FRAME_CLOSED,G_FRAME_RESTART,G_FRAME_PREPARE,G_FRAME_SCRIPT,G_FRAME_TAIL};
 const int ownerFaults[]={1,2,3,4,5,6,7,8,11,12,13,14,15,16};
 entity_setup();ref=gscFactoryTurrets[0].owner;check(G_Cod1EntityFrameRead(&ref,&phase)&&phase.time==1000&&phase.previousTime==950&&phase.frameNumber==1&&phase.slot==MAX_CLIENTS,"actual scheduler phase value");cases++;
 routed();check(!fixtureFatal&&gscFactoryTurrets[0].handler==12&&gscFactoryTurrets[0].due==1050&&gscFactoryTurrets[0].frameResult==1,"actual entity router owns firstthink");cases++;
 row=gscFactoryTurrets[0];before=entityOwnerReads;routed();check(!fixtureFatal&&!memcmp(&row,gscFactoryTurrets,sizeof(row))&&entityOwnerReads==before,"same frame skips native worker and external owner callbacks");cases++;
 fixture_entity_phase(1050,2);routed();check(!fixtureFatal&&gscFactoryTurrets[0].due==1100&&gscFactoryTurrets[0].frameNumber==2,"next frame resumes owned steady no-model worker");cases++;
 entity_setup();gscFactoryTurrets[0].due=1100;routed();check(!fixtureFatal&&gscFactoryTurrets[0].handler==13&&gscFactoryTurrets[0].due==1100&&gscFactoryTurrets[0].frameResult==1,"future due untouched with native frame stamp");cases++;
 entity_setup();g_entities[MAX_CLIENTS].think=fixture_donor;g_entities[MAX_CLIENTS].nextthink=1000;routed();check(fixtureFatal==1&&!fixtureDonor,"owned corruption refuses without donor think fallthrough");cases++;
 entity_setup();gscVehicleFramesSelected=1;g_entities[MAX_CLIENTS].think=fixture_donor;g_entities[MAX_CLIENTS].nextthink=1000;routed();check(!fixtureFatal&&fixtureDonor==1&&!gscFactoryTurrets[0].frameStamped,"legacy route retains actual donor fallthrough");cases++;
 entity_setup();G_FreeEntity(g_entities+MAX_CLIENTS);{gentity_t*e=G_Spawn();e->think=fixture_donor;e->nextthink=1000;routed();check(!fixtureFatal&&fixtureDonor==1,"unowned replacement retains actual donor think");}cases++;
 for(i=0;i<sizeof(stages)/sizeof(stages[0]);i++){entity_setup();g_frameSliceStage=stages[i];ref=gscFactoryTurrets[0].owner;memset(&phase,0xa5,sizeof(phase));saved=phase;check(!G_Cod1EntityFrameRead(&ref,&phase)&&!memcmp(&phase,&saved,sizeof(phase)),"wrong phase refuses without output");must_refuse("outside entity phase");}
 for(i=0;i<6;i++){entity_setup();switch(i){case 0:g_frameSliceEntity++;break;case 1:g_frameSliceTime++;break;case 2:level.framenum=0;break;case 3:level.previousTime=1001;break;case 4:level.spawning=1;break;case 5:level.restarted=1;break;}must_refuse("actual phase/cursor/time/frame retired");}
 for(i=0;i<15;i++){entity_setup();switch(i){
 case 0:view.busy=1;break;case 1:view.last_host_ms++;break;case 2:view.origin_host_ms=-1;break;case 3:view.logical_ms++;break;case 4:view.state=GSC_SESSION_PREPARED;break;case 5:view.has_runtime=0;break;case 6:view.error[0]='x';break;case 7:view.session_id++;break;case 8:gscTestId++;break;case 9:gscFactoryTurrets[0].itemOwnerKind=C1_ITEM_OWNER_LEGACY;break;case 10:gscMapItems.ready=0;break;case 11:gscMapItems.selected=0;break;case 12:gscMapItems.constructing=1;break;case 13:fixtureRevision++;break;case 14:GscItemMapBindingCancel();break;}
 must_refuse("real Session/map/journal/native identity required");}
 for(i=0;i<sizeof(ownerFaults)/sizeof(ownerFaults[0]);i++){entity_setup();ownerFault=100+ownerFaults[i];check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&injected,"external owner mutation/reentry refuses");check(gscFactoryTurrets[0].due==1000&&gscFactoryTurrets[0].handler==13&&!gscFactoryTurretBusy&&!gscTestBusy,"stamp precedes callback; no worker after revoked owner");if(ownerFaults[i]==4)check(g_entities[MAX_CLIENTS].health==777,"replacement remains untouched");cases++;}
 entity_setup();gscTestBusy=1;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&gscTestStopRequested&&!gscFactoryTurrets[0].frameStamped,"nested GAME owner cancels before stamp");gscTestBusy=gscTestStopRequested=0;cases++;
 entity_setup();routed();fixture_entity_phase(1010,1);must_refuse("same frame with changed physical time is not a duplicate");
 entity_setup();routed();fixture_entity_phase(900,2);must_refuse("new frame cannot rewind stamped physical time");
 entity_setup();g_entities[MAX_CLIENTS].health++;routed();check(fixtureFatal==1&&!gscFactoryTurrets[0].frameStamped,"pre-stamp body refusal");cases++;
 entity_setup();ownerFault=102;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&gscFactoryTurrets[0].frameResult==-1,"failed callback leaves failed attempt stamp");before=entityOwnerReads;gscFactoryTurrets[0].controls[0]=0;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&entityOwnerReads==before,"failed same-frame attempt never becomes successful duplicate");cases++;
 /* Row order and real entity order deliberately differ. The exact allocation
  * chosen by the actual router is the only one allowed to execute. */
 setup(0);accepted();request.precache_operation++;memset(&ticket,0,sizeof(ticket));check(prepare()&&finish(1),"second actual constructor row");closed(1000);fixture_entity_phase(1000,1);
 row=gscFactoryTurrets[0];gscFactoryTurrets[0]=gscFactoryTurrets[1];gscFactoryTurrets[1]=row;
 routed();check(!fixtureFatal&&gscFactoryTurrets[1].owner.slot==MAX_CLIENTS&&gscFactoryTurrets[1].due==1050&&gscFactoryTurrets[0].due==1000,"entity slot order is independent from factory pool row order");cases++;
 g_frameSliceEntity=MAX_CLIENTS+1;G_RunFrameEntity(MAX_CLIENTS+1,g_entities+MAX_CLIENTS+1);check(!fixtureFatal&&gscFactoryTurrets[0].due==1050,"cursor resumes at next entity without repeating first row");cases++;
 nativeEntityFault=0;entity_setup();nativeEntityPublishes=nativeEntityRetires=0;routed();check(!fixtureFatal&&nativeEntityPublishes==1&&nativeEntityLast.operation==C1NE_PUBLISH&&nativeEntityLast.epoch==17&&nativeEntityLast.entity==MAX_CLIENTS&&nativeEntityLast.generation==slotGeneration[MAX_CLIENTS]&&nativeEntityLast.serial==gscFactoryTurrets[0].serial&&nativeEntityLast.target_time==1000&&!memcmp(&nativeEntityLast.state,&g_entities[MAX_CLIENTS].s,sizeof(entityState_t)),"genuine map entity key and public state published");cases++;
 for(i=1;i<=6;i++){nativeEntityFault=0;entity_setup();nativeEntityPublishes=nativeEntityRetires=0;nativeEntityFault=i;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&nativeEntityPublishes==1&&nativeEntityRetires==(i!=1),"refused or post-callback invalid publication is not accepted; exact prefix revoked");cases++;}
 nativeEntityFault=0;entity_setup();nativeEntityRetires=0;nativeEntityFault=7;check(!GscTurretFactoryRelease(gscFactoryTurrets)&&nativeEntityRetires==1&&gscFactoryTurrets[0].present&&gscFactoryTurrets[0].broken&&!gscFactoryTurrets[0].freeing,"retirement refusal preserves owned allocation");cases++;nativeEntityFault=0;
 /* New live-query boundary: same allocation/state is insufficient after
  * Session or journal retirement; current readonly owner proof is required. */
 nativeEntityFault=0;entity_setup();routed();{c1neRequest_t q=nativeEntityLast;int state;
 q.operation=C1NE_CURRENT;g_frameSliceStage=G_FRAME_CLOSED;
 check(G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"closed current idle Session/journal query succeeds");cases++;
 state=g_frameSliceStage;g_frameSliceStage=G_FRAME_ENTITIES;check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"partial server frame has no audio read grant");g_frameSliceStage=state;cases++;
 check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)-1),"wrong query size");q.operation=C1NE_PUBLISH;check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"publication is not current query");cases++;}
 for(i=0;i<16;i++){c1neRequest_t q;nativeEntityFault=0;entity_setup();routed();q=nativeEntityLast;q.operation=C1NE_CURRENT;g_frameSliceStage=G_FRAME_CLOSED;
 switch(i){case 0:view.state=GSC_SESSION_COMPLETED;break;case 1:view.busy=1;break;case 2:view.has_runtime=0;break;case 3:view.error[0]='x';break;case 4:view.last_host_ms++;break;case 5:view.logical_ms++;break;case 6:gscTestId++;break;case 7:gscTestStopRequested=1;break;case 8:GscItemMapBindingCancel();break;case 9:gscTestItem.owner_serial++;break;case 10:slotGeneration[MAX_CLIENTS]++;break;case 11:gscFactoryTurrets[0].serial++;break;case 12:gscFactoryTurrets[0].frameResult=-1;break;case 13:q.state.time++;break;case 14:gscTestBusy=1;break;case 15:level.framenum++;break;}
 check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"live Session/journal/allocation/frame/public-state retirement refuses");cases++;}
 for(i=0;i<3;i++){c1neRequest_t q;nativeEntityFault=0;entity_setup();routed();q=nativeEntityLast;q.operation=C1NE_CURRENT;g_frameSliceStage=G_FRAME_CLOSED;ownerFault=100+(i==0?4:i==1?7:6);check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q))&&injected,"callback-owned state mutation refuses live query");cases++;}
 printf("ENTITY_FRAME_RESULT cases=%d passed control=0 actual_constructor=1 genuine_GAME=0\n",cases);return 0;
}

static int operationTraps,operationSelections,legacyLoops,operationFault;
#include "retained_apply.inc"
void C1EntityEffectsFixture(centity_t*);
static void operation_frame(int number,uint32_t end,int loop){int i;frame_seed(number,1,end);for(i=0;i<MAX_EVENTS;i++){seed.entities[0].events[i]=C1NO_ALIAS_EVENT;seed.entities[0].eventParms[i]=16;}seed.entities[0].loopSound=loop;}
static void operation_next(int number,uint32_t end,int loop){snapshot_t*s;operation_frame(number,end,loop);s=C1SnapshotReadFixture();check(s&&C1SnapshotNextFixture(s),"native operation next stage");C1SnapshotTransitionFixture();}
__declspec(dllexport)int C1EventProbe(void){snapshot_t*s;int groups=0,n;
 check(!RetainedApplyProbe(),"retained actual applied bank/owner routing regressions");begin();CG_Cod1NativeSnapshotClear(0);cg.snap=NULL;cgs.processedSnapshotNum=0;nativePresent=allowCurrent=1;sourceFault=eventAction=eventDone=operationFault=0;generation=1;serial=1;publication=99;operationTraps=operationSelections=legacyLoops=0;
 cgs.gameState.stringOffsets[CS_SOUNDS+16]=cgs.gameState.dataCount;strcpy(cgs.gameState.stringData+cgs.gameState.dataCount,"fixture_alias");cgs.gameState.dataCount+=14;dllEntry(ApplyTrap);
 operation_frame(1,1,16);s=C1SnapshotReadFixture();check(s&&C1SnapshotInitialFixture(s)&&operationTraps==1&&operationSelections==1&&cg_entities[MAX_CLIENTS].previousEventSequence==1,"ordinary installed native0xAC calls typed operation once without RTCW dispatch");++groups;
 C1EntityEffectsFixture(cg_entities+MAX_CLIENTS);check(operationTraps==2&&operationSelections==2&&!legacyLoops,"actual CG entity-effects loop uses native operation source/alias/origin");++groups;
 operationFault=1;operation_next(2,2,16);check(operationTraps==3&&cg_entities[MAX_CLIENTS].previousEventSequence==2,"ordinary native operation callback reentry does not select same prefix twice");++groups;
 operationFault=2;operation_next(3,3,16);check(operationTraps==4&&cg_entities[MAX_CLIENTS].previousEventSequence==3,"actual reset invalidates event continuation after attempted operation");n=operationTraps;CG_CheckEvents(cg_entities+MAX_CLIENTS);check(operationTraps==n,"consumed native operation is not replayed after reset");++groups;
 operationFault=0;allowCurrent=0;n=operationSelections;C1EntityEffectsFixture(cg_entities+MAX_CLIENTS);check(operationSelections==n&&!legacyLoops,"refused native current never falls into legacy loop handles");allowCurrent=1;++groups;
 n=operationTraps;cg.snap->entities[0].time++;C1EntityEffectsFixture(cg_entities+MAX_CLIENTS);check(operationTraps==n&&!legacyLoops,"invalid native applied source suppresses legacy fallback");cg.snap->entities[0].time--;++groups;
 cg_entities[80].currentState.loopSound=1;C1EntityEffectsFixture(cg_entities+80);cg.predictedPlayerEntity.currentState.number=0;cg.predictedPlayerEntity.currentState.loopSound=1;C1EntityEffectsFixture(&cg.predictedPlayerEntity);check(legacyLoops==2,"legacy client and predicted entity loop behavior retained");++groups;
 operation_next(4,3,0);n=operationTraps;C1EntityEffectsFixture(cg_entities+MAX_CLIENTS);check(operationTraps==n&&legacyLoops==2,"native alias0 emits no operation and no legacy/stop substitute");++groups;
 operationFault=3;n=operationTraps;{int selected=operationSelections;operation_next(5,5,0);check(operationTraps==n+2&&operationSelections==selected+1&&cg_entities[MAX_CLIENTS].previousEventSequence==5,"selection refusal with unchanged current source does not defer the later native ring prefix");}++groups;
 printf("OPERATION_CG groups=%d failures=%d\n",groups,trapFailures);return trapFailures?1:0;
}

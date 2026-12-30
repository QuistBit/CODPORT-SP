#include "g_local.h"
#include "gsc_session.h"
#include <assert.h>
#include "session_fixture.inc"
level_locals_t level;
vmCvar_t g_gametype,g_missionStats,g_listEntity;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=77;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityActive=1;
int G_Cod1ScriptFrameEntered(void);
#include "owner.inc"
extern uint64_t prepareEngine(void);
extern void runEngine(int);
extern void refuseTime(void);
static GscTreeModel model;
static unsigned visits;
void QDECL G_Error(const char *fmt,...){fprintf(stderr,"GAME %s\n",fmt);abort();}
qboolean G_Cod1MapEntities(void){return qtrue;}
static int receive(void *u,const GscEntityTreeRequest *q,char *e,size_t cap,GscEntityTreeCurrent current,void *ctx) {
    unsigned nodes=q->tree_index==1?16:q->tree_index==2?6:0;
    GscEntityTreeRequest copy=*q;
    uint64_t before=model.revision;
    CHECK(current(ctx,q)&&!current(ctx,&copy)&&valid(u,&q->entity));
    ++calls;
    CHECK(!GscTreeModelApply(&model,nodes,session,&copy,current,ctx));
    if(calls==1){
        first=*q;
        CHECK(q->declared_count==15 && nodes==16 && !q->now_ms && level.time==17000);
        refuseTime();
        ++cod1EntityGeneration[ref.slot];CHECK(!GscTreeModelApply(&model,nodes,session,q,current,ctx));--cod1EntityGeneration[ref.slot];
        CHECK(!gsc_session_entity_tree_physical(session,q,current,ctx,17050,0));
        CHECK(!gsc_session_entity_tree_physical(session,q,current,&copy,17000,0));
        CHECK(!GscTreeModelApply(&model,33,session,q,current,ctx));
    }else CHECK(level.time==17050 && q->now_ms==50);
    CHECK(GscTreeModelApply(&model,nodes,session,q,current,ctx));
    CHECK(!GscTreeModelApply(&model,nodes,session,q,current,ctx));
    if(calls==2||calls==5)CHECK(model.revision==before);
    else CHECK(model.revision>before);
    if(calls==2)CHECK(q->definition_identity==first.definition_identity);
    if(calls==3)CHECK(q->declared_count==5 && nodes==6 && first.definition_identity!=q->definition_identity);
    if(calls>=4)CHECK(!q->definition_identity && !nodes);
    return current(ctx,q);
}
static int step(int now,int (*expired)(void)){
    ++visits;
    CHECK(G_Cod1ScriptFrameEntered());
    if(visits==1){CHECK(gsc_session_start(session,id,now,error,sizeof(error)));return 0;}
    if(visits==2){CHECK(calls==1);return 1;}
    CHECK(visits==3 && gsc_session_advance(session,id,now,error,sizeof(error)));
    return 1;
}
/* Execute the production stage machine. Omit unrelated AI, UI, entity
 * work, profile counters and save checks. The host chooses one yield. */
typedef int c1fp35Token;
#define C1FP35_Begin(x) 0
#define C1FP35_End(x,y,z) ((void)0)
#define G_Cod1GscTestRunFrameSlice step
#define G_Cod1RngOwnerEnd() abort()
#define G_Cod1GscTestShutdown() abort()
#define G_CheckPendingSaveGame() ((void)0)
#define G_UpdateCvars() ((void)0)
#define G_Cod1GscLoopSoundFrame() ((void)0)
#define G_RunFrameEntity(x,y) ((void)0)
#define AICast_Active() 0
#define AICast_StartServerFrame(x) abort()
#define G_PlayerRunAgePlayTime() ((void)0)
#define ClientEndFrame(x) abort()
#define CheckExitRules() ((void)0)
#define CheckTeamStatus() ((void)0)
#define CheckVote() ((void)0)
#define CheckCvars() ((void)0)
#define CheckReloadStatus() ((void)0)
#include "frame.inc"
int gameCommand(int command,int now,int budget){return runCommand(command,now,budget);}
static void run(void){
    GscSessionMapAnimationSelection selection={0};
    GscMapExecutionCertificate cert={77,map};
    GscEntityTreeHost host={NULL,receive};
    GscSessionSnapshot view;
    int j;
    CHECK(sizeof(cod1TreeSelect_t)==64 && sizeof(cod1TreeResult_t)==24 && COD1_STATE_ABI==79);
    calls=reads=releases=visits=0;live=map_live=1;error[0]=0;id=0;
    level.num_entities=256;g_gametype.integer=GT_SINGLE_PLAYER;
    g_entities[ref.slot].inuse=qtrue;g_entities[ref.slot].s.number=ref.slot;
    cod1EntityGeneration[ref.slot]=ref.generation;
    memset(&model,0,sizeof(model));
    model.key.epoch=ref.epoch;model.key.generation=ref.generation;model.key.slot=ref.slot;model.key.lease=5003;
    model.topology=prepareEngine();
    CHECK((session=make())!=NULL);
    host.user=session;
    CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    selection.map_certificate=cert;selection.names.count=2;
    strcpy(selection.names.names[0],"animation_rig_parachute");strcpy(selection.names.names[1],"c47");
    for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
    CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
    CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){t=getent(\"probe\",\"targetname\");"
        "x=#animtree;t useAnimTree(x);wait 0.05;t useanimtree(x);t useAnimTree(second());t stopuseanimtree();t stopUseAnimTree();}\n"
        "#using_animtree(\"c47\");\nsecond(){return #animtree;}");
    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
    runEngine(backend);
    CHECK(gsc_session_snapshot(session,&view)&&reads&&reads==releases);
    CHECK(calls==5 && visits==3 && view.state==GSC_SESSION_COMPLETED);
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    printf("backend=%d calls=%d visits=%u done=2 abi=%d select=%u result=%u\n",backend,calls,visits,COD1_STATE_ABI,(unsigned)sizeof(cod1TreeSelect_t),(unsigned)sizeof(cod1TreeResult_t));
}
int main(void){
    int n;
    for(n=0;n<2;n++){
        FILE *f=fopen(n?"second.atr":"first.atr","rb");
        CHECK(f);sizes[n]=fread(atr[n],1,sizeof(atr[n]),f);CHECK(sizes[n]&&feof(f));fclose(f);
    }
    for(backend=0;backend<2;backend++)run();
    return 0;
}

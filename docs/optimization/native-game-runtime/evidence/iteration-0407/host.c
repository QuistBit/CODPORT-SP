#include "g_local.h"
#include "gsc_session.h"
#include <assert.h>
#include "bg_cod1_script_entity.h"
static int EntitySetModel(void*,const GscEntityRef*,const char*,char*,size_t);
#include "session_fixture.inc"
level_locals_t level;
vmCvar_t g_gametype,g_missionStats,g_listEntity;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=77;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityActive=1;
int G_Cod1ScriptFrameEntered(void);
static int cod1EntityReady=1;
static unsigned char cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static uint64_t cod1ActorSerial;
static int AmmoCandidateOwned(const GscEntityRef *q){return 0;}
static void ActorNativeStaticInvalidateSource(const GscEntityRef *q){CHECK(valid(NULL,q));}
static int EntityDiagnosticsEnabled(void){return 0;}
static int G_Cod1TurretFactorySetModel(const GscEntityRef *q,const char *name,char *e,size_t cap){return -1;}
#include "extracted.inc"
extern void prepareEngine(void*,int);
extern void runEngine(int);
static unsigned visits;
void QDECL G_Error(const char *fmt,...){fprintf(stderr,"GAME %s\n",fmt);abort();}
qboolean G_Cod1MapEntities(void){return qtrue;}
void retireDuringLoad(void) {
    CHECK(ScriptTreeRelease(&ref));
    ++cod1EntityGeneration[ref.slot];
}
static int receive(void *u,const GscEntityTreeRequest *q,char *e,size_t cap,GscEntityTreeCurrent current,void *ctx) {
    GscTreeModel *m=&scriptModelThreads[ref.slot].tree;
    unsigned nodes=q->tree_index?16:0;
    GscEntityTreeRequest copy=*q;
    uint64_t before=m->revision;
    CHECK(current(ctx,q)&&!current(ctx,&copy)&&valid(u,&q->entity));
    ++calls;
    CHECK(!GscScriptModelTreeApply(nodes,session,&copy,current,ctx));
    if(calls==1){
        first=*q;
        CHECK(q->declared_count==15 && nodes==16 && !q->now_ms && level.time==17000);
        CHECK(!m->key.lease && !m->topology);
    }
    CHECK(GscScriptModelTreeApply(nodes,session,q,current,ctx));
    CHECK(!GscScriptModelTreeApply(nodes,session,q,current,ctx));
    CHECK(m->key.lease && m->key.slot==ref.slot && m->key.generation==ref.generation && (!!m->topology == (scenario==2)));
    if(scenario!=2 && calls==2)CHECK(m->revision==before&&q->definition_identity==first.definition_identity);
    else CHECK(m->revision>before);
    return current(ctx,q);
}
static int step(int now,int (*expired)(void)){
    ++visits;
    CHECK(G_Cod1ScriptFrameEntered());
    if(visits==1){CHECK(gsc_session_start(session,id,now,error,sizeof(error)));return 0;}
    if(visits==2){CHECK(calls==1);return 1;}
    if(scenario==1 && visits==3){
        CHECK(!gsc_session_advance(session,id,now,error,sizeof(error)));
        CHECK(!G_Cod1EntitySameAllocation(&ref));
        return 1;
    }
    CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    if(visits==7 || (scenario==2 && visits==4))CHECK(ScriptTreeRelease(&ref));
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
    gentity_t *entity=g_entities+ref.slot;
    CHECK(sizeof(cod1ScriptModelRequest_t)==120 && sizeof(cod1ScriptModelResult_t)==32 && COD1_STATE_ABI==80);
    calls=reads=releases=visits=0;live=map_live=1;error[0]=0;id=0;
    level.num_entities=256;g_gametype.integer=GT_SINGLE_PLAYER;
    memset(entity,0,sizeof(*entity));
    entity->inuse=qtrue;entity->s.number=ref.slot;entity->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    entity->classname="script_model";entity->r.linked=qtrue;entity->r.svFlags=SVF_USE_CURRENT_ORIGIN;
    cod1EntityGeneration[ref.slot]=ref.generation;
    cod1ActorByEntity[ref.slot]=1;
    ScriptModelThreadBorn(&ref);
    CHECK(!ScriptModelThreadCurrent(&ref,ref.generation));
    cod1ActorByEntity[ref.slot]=0;
    ScriptModelThreadBorn(&ref);
    CHECK(!G_Cod1ScriptTreeAcquire(&ref));
    prepareEngine(g_entities,sizeof(*entity));
    CHECK((session=make())!=NULL);
    host.user=session;
    CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
    selection.map_certificate=cert;selection.names.count=2;
    strcpy(selection.names.names[0],"animation_rig_parachute");strcpy(selection.names.names[1],"c47");
    for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
    CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
    CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){t=getent(\"probe\",\"targetname\");"
        "x=#animtree;t useAnimTree(x);wait 0.05;t setmodel(\"xmodel/c47\");wait 0.05;"
        "t setmodel(\"xmodel/c47\");t setmodel(\"\");t setmodel(\"xmodel/crate_misc1\");wait 0.05;"
        "t setmodel(\"\");wait 0.05;t useanimtree(x);t setmodel(\"xmodel/c47\");wait 0.05;t setmodel(\"\");t stopuseanimtree();}\n"
        "#using_animtree(\"c47\");\nsecond(){return #animtree;}");
    if(scenario==2)strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){t=getent(\"probe\",\"targetname\");"
        "t setmodel(\"xmodel/c47\");t useAnimTree(#animtree);wait 0.05;t stopuseanimtree();wait 0.05;}");
    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(session,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
    runEngine(scenario);
    CHECK(gsc_session_snapshot(session,&view)&&reads&&reads==releases);
    if(scenario==2)CHECK(calls==2 && visits==4 && view.state==GSC_SESSION_COMPLETED);
    else if(!scenario)CHECK(calls==3 && visits==7 && view.state==GSC_SESSION_COMPLETED);
    else CHECK(calls==1 && visits==3 && view.state!=GSC_SESSION_COMPLETED);
    CHECK(gsc_session_destroy(session,error,sizeof(error)));
    printf("backend=%d case=%d calls=%d visits=%u abi=%d\n",backend,scenario,calls,visits,COD1_STATE_ABI);
    ++ref.generation;
}
int main(void){
    int n;
    for(n=0;n<2;n++){
        FILE *f=fopen(n?"second.atr":"first.atr","rb");
        CHECK(f);sizes[n]=fread(atr[n],1,sizeof(atr[n]),f);CHECK(sizes[n]&&feof(f));fclose(f);
    }
    for(backend=0;backend<2;backend++)for(scenario=0;scenario<3;scenario++)run();
    return 0;
}

#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_native_grenade.h"
#include "ai_cast_global.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"physical_turn:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype,g_missionStats,g_listEntities;
static vmCvar_t g_listEntity;
static int cod1EntityActive,cod1EntityReady;
static uint64_t cod1EntityEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static qboolean g_cod1MapEntities;
typedef struct {int unused;} c1fp35Token;
enum {C1FP35_GSC,C1FP35_ENTITIES,C1FP35_AI,C1FP35_GAME_POST};
static c1fp35Token C1FP35_Begin(int now){(void)now;return (c1fp35Token){0};}
static void C1FP35_End(unsigned stage,c1fp35Token token,int status){(void)stage;(void)token;(void)status;}

static const GscEntityRef launcher={7,1,1},first={7,MAX_CLIENTS+9,21},second={7,MAX_CLIENTS+10,22};
static unsigned scripts,loops,notifies,flights,donorTraces,donorAi,logRefusals;
static int scriptDone,partial,mode;
static unsigned order[16],open;
enum {NORMAL,REENTER,REUSE_ON_NOTICE,CHANGE_PREVIOUS,REFUSE_NOTICE,REFUSE_FLIGHT,END_FLIGHT};
enum {NOTICE=1,FLIGHT=2,DONOR=3};

static void CheckExitRules(void);
static void CheckTeamStatus(void);
static void CheckVote(void);
static void CheckCvars(void);
static void CheckReloadStatus(void);
static void G_UpdateCvars(void);
static void GrenadeRetrace(gentity_t*,const vec3_t,const vec3_t,trace_t*);
void G_MissileImpact(gentity_t*,trace_t*,int,vec3_t);
int G_Cod1ActorGrenadeBroadcast(const GscEntityRef*,int);
#include "grenade_turn_bodies.inc"

void QDECL G_Error(const char*fmt,...){fprintf(stderr,"unexpected GAME error: %s\n",fmt);exit(99);}
void QDECL G_Printf(const char*fmt,...){if(strstr(fmt,"native physical turn refused"))logRefusals++;}
void G_CheckPendingSaveGame(void){}
static void G_UpdateCvars(void){}
void G_Cod1RngOwnerEnd(void){}
void G_Cod1GscTestShutdown(void){}
void G_Cod1GscLoopSoundFrame(void){loops++;}
int G_Cod1GscTestRunFrameSlice(int now,int(*expired)(void)){(void)expired;if(now!=level.time)return 0;scripts++;return scriptDone;}
static void CheckExitRules(void){}
static void CheckTeamStatus(void){}
static void CheckVote(void){}
static void CheckCvars(void){}
static void CheckReloadStatus(void){}
void trap_Cvar_Set(const char *name,const char *value){(void)name;(void)value;}
int trap_Milliseconds(void){return partial&&flights>0?101:100;}
void trap_LinkEntity(gentity_t*e){(void)e;}
void trap_UnlinkEntity(gentity_t*e){(void)e;}
void G_FreeEntity(gentity_t*e){e->inuse=qfalse;}
void G_SetOrigin(gentity_t*e,vec3_t origin){VectorCopy(origin,e->r.currentOrigin);}
void G_RunSpit(gentity_t*e){(void)e;}
void G_RunItem(gentity_t*e){(void)e;}
void G_RunMover(gentity_t*e){(void)e;}
void G_RunThink(gentity_t*e){(void)e;}
void G_RunClient(gentity_t*e){(void)e;}
void ClientEndFrame(gentity_t*e){(void)e;}
int G_Cod1ScriptMotionFrame(gentity_t*e){(void)e;return 0;}
int G_Cod1EntityLinkRunEntity(gentity_t*e){(void)e;return 1;}
qboolean AICast_Active(void){return qfalse;}
void AICast_StartServerFrame(int now){(void)now;}
void G_PlayerRunAgePlayTime(void){}
void AICast_CheckDangerousEntity(gentity_t*e,int flags,float dist,float tactical,float aggro,qboolean friendly){
 (void)e;(void)flags;(void)dist;(void)tactical;(void)aggro;(void)friendly;donorAi++;
}
void BG_EvaluateTrajectory(const trajectory_t*tr,int now,vec3_t value){(void)now;VectorCopy(tr->trBase,value);}
vec_t VectorNormalize(vec3_t v){(void)v;return 0;}
vec_t VectorLength(const vec3_t v){(void)v;return 0;}
void trap_Trace(trace_t*out,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int pass,int mask){
 (void)a;(void)mins;(void)maxs;(void)pass;(void)mask;
 donorTraces++;order[open++]=DONOR;
 memset(out,0,sizeof(*out));out->fraction=1;VectorCopy(b,out->endpos);
}
static void GrenadeRetrace(gentity_t*e,const vec3_t a,const vec3_t b,trace_t*out){(void)e;(void)a;(void)b;(void)out;}
void G_MissileImpact(gentity_t*e,trace_t*tr,int damage,vec3_t dir){(void)e;(void)tr;(void)damage;(void)dir;exit(98);}

int G_Cod1ActorGrenadeBroadcast(const GscEntityRef*ref,int now) {
    const GscEntityRef *bound=G_Cod1NativeGrenadeTurnCurrent(cod1NativeGrenadeTurn);
    if (!bound || bound->generation!=ref->generation || ref->slot!=bound->slot || now!=level.time)
        return 0;
    notifies++;order[open++]=NOTICE;
    if (mode==REENTER) G_RunMissile(g_entities+ref->slot);
    if (mode==REUSE_ON_NOTICE) cod1EntityGeneration[ref->slot]++;
    if (mode==CHANGE_PREVIOUS) level.previousTime++;
    return mode!=REFUSE_NOTICE;
}
static int NativeGrenadeStep(cod1GrenadeTerminal_t *terminal) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&terminal->ref);
    const GscEntityRef*bound=G_Cod1NativeGrenadeTurnCurrent(cod1NativeGrenadeTurn);
    if (!bound || !record || !record->stepping || record->noticing ||
        bound->slot!=terminal->ref.slot || bound->generation!=terminal->ref.generation)
        return 0;
    flights++;order[open++]=FLIGHT;
    if(mode==END_FLIGHT){
        g_entities[bound->slot].s.eType=ET_GENERAL;
        memset(record,0,sizeof(*record));
    }
    return mode!=REFUSE_FLIGHT;
}

static void install(const GscEntityRef*ref,qboolean registered){
    gentity_t*entity=g_entities+ref->slot;
    cod1EntityGeneration[ref->slot]=ref->generation;
    entity->inuse=qtrue;entity->s.number=(int)ref->slot;
    entity->s.eType=ref->slot==launcher.slot?ET_PLAYER:ET_MISSILE;
    if(registered){
        entity->r.ownerNum=launcher.slot;
        entity->parent=g_entities+launcher.slot;
        NativeGrenadeRegister(ref);NativeGrenadeRecordLauncher(ref,&launcher);
    }
}
static void reset(int scenario) {
    memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    memset(nativeGrenadeForecasts,0,sizeof(nativeGrenadeForecasts));
    cod1EntityActive=cod1EntityReady=1;cod1EntityEpoch=7;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.num_entities=second.slot+1;level.maxclients=1;level.time=500;level.previousTime=450;level.framenum=7;
    g_frameSliceStage=G_FRAME_CLOSED;cod1NativeGrenadeTurn=NULL;
    scripts=loops=notifies=flights=donorTraces=donorAi=logRefusals=open=0;
    scriptDone=1;partial=0;mode=scenario;
    install(&launcher,qfalse);install(&first,qtrue);
}
static int frame(int now){
    return G_OpenFrame(now)&&G_RunFrameSliceImpl(now,0)==COD1_FRAME_DONE;
}
int main(void){
    reset(NORMAL);install(&second,qtrue);
    scriptDone=0;
    CHECK(G_OpenFrame(550)&&G_RunFrameSliceImpl(550,1)==COD1_FRAME_MORE);
    CHECK(scripts==1&&!notifies&&!flights&&g_frameSliceStage==G_FRAME_SCRIPT);
    scriptDone=1;partial=1;
    CHECK(G_RunFrameSliceImpl(550,1)==COD1_FRAME_MORE);
    CHECK(g_frameSliceEntity==(int)second.slot&&scripts==2&&notifies==1&&flights==1&&loops==1&&level.framenum==8);
    CHECK(!G_Cod1NativeGrenadeTurnCurrent(cod1NativeGrenadeTurn));
    partial=0;
    CHECK(G_RunFrameSliceImpl(550,1)==COD1_FRAME_TAIL);
    CHECK(notifies==2&&flights==2&&open==4&&order[0]==NOTICE&&order[1]==FLIGHT&&order[2]==NOTICE&&order[3]==FLIGHT);
    CHECK(loops==1&&!donorTraces);
    CHECK(G_RunFrameSliceImpl(550,0)==COD1_FRAME_DONE);
    puts("MISSILE_TURN script_then_two_exact_slots_across_partial_resume=1");

    reset(NORMAL);
    G_RunMissile(g_entities+first.slot);
    CHECK(!open&&!donorTraces&&!cod1NativeGrenadeTurn);
    puts("MISSILE_TURN direct_native_call_without_frame_refused=1");
    reset(REENTER);
    CHECK(frame(550)&&notifies==1&&flights==1&&!donorTraces&&open==2);
    puts("MISSILE_TURN nested_native_entry_does_not_consume_second_turn=1");
    reset(REUSE_ON_NOTICE);
    CHECK(frame(550)&&notifies==1&&!flights&&!donorTraces&&!logRefusals);
    puts("MISSILE_TURN notice_replaces_generation_no_motion_or_donor=1");
    reset(CHANGE_PREVIOUS);
    CHECK(frame(550)&&notifies==1&&!flights&&!donorTraces&&!logRefusals);
    puts("MISSILE_TURN changed_physical_previous_time_refuses_before_motion=1");
    reset(REFUSE_NOTICE);
    CHECK(frame(550)&&notifies==1&&!flights&&!donorTraces&&logRefusals==1);
    puts("MISSILE_TURN notice_refusal_never_falls_through_to_donor=1");
    reset(REFUSE_FLIGHT);
    CHECK(frame(550)&&notifies==1&&flights==1&&!donorTraces&&logRefusals==1);
    puts("MISSILE_TURN motion_refusal_never_falls_through_to_donor=1");
    reset(END_FLIGHT);
    CHECK(frame(550)&&notifies==1&&flights==1&&!donorTraces&&!logRefusals);
    CHECK(g_entities[first.slot].s.eType==ET_GENERAL&&!cod1NativeGrenadeTurn);
    puts("MISSILE_TURN terminal_type_transition_is_single_native_operation=1");
    reset(NORMAL);
    memset(&nativeGrenadeForecasts[first.slot],0,sizeof(nativeGrenadeForecasts[first.slot]));
    CHECK(frame(550)&&!notifies&&!flights&&donorTraces==1&&donorAi==1&&order[0]==DONOR);
    puts("MISSILE_TURN unregistered_missile_keeps_donor_entry=1");
    reset(NORMAL);
    CHECK(frame(550)&&frame(600)&&notifies==1&&flights==2);
    CHECK(order[0]==NOTICE&&order[1]==FLIGHT&&order[2]==FLIGHT&&!donorTraces);
    puts("MISSILE_TURN next_frame_advances_without_repeating_notice=1");
    puts("PASS physical missile turn cases=10");
    return 0;
}

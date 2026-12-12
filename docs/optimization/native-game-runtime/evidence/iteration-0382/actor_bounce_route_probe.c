#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_native_grenade.h"
#include "g_cod1_actor_grenade.h"
#include "g_cod1_navigation_route.h"
#include "bg_cod1_weapondef.h"
#include "gsc_host/g_cod1_actor_grenade_arc.h"
#include <assert.h>
#include "ai_cast_global.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"actor_bounce_route:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype,g_missionStats,g_listEntities,g_gravity;
static vmCvar_t g_listEntity;
static int cod1EntityActive,cod1EntityReady;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static cod1ActorWeaponFieldHost_t cod1ActorWeaponFields;
static uint64_t cod1ActorWeaponFieldsEpoch;
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestActorPrefixEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestCompleted;
static void GscTestDrop(void);
static int ActorGoalBuffers(const void*,size_t,void*,size_t,char*,size_t);
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static qboolean g_cod1MapEntities;
typedef struct {int unused;} c1fp35Token;
enum {C1FP35_GSC,C1FP35_ENTITIES,C1FP35_AI,C1FP35_GAME_POST};
static c1fp35Token C1FP35_Begin(int now){(void)now;return (c1fp35Token){0};}
static void C1FP35_End(unsigned stage,c1fp35Token token,int status){(void)stage;(void)token;(void)status;}

static const GscEntityRef launcher={7,1,1},actorRef={7,MAX_CLIENTS+3,11},missile={7,MAX_CLIENTS+9,21};
static const GscEntityRef foreign={7,MAX_CLIENTS+5,18};
static unsigned scripts,loops,notifies,flights,donorTraces,donorAi,logRefusals,surfaceEvents;
static unsigned routeCalls,routeTraces,routeSights,arcSights,arcTraces,sessionReads;
static int sessionMs,routeLength;
static unsigned sessionIdentity,otherIdentity;
static int scriptDone,partial,mode;
static unsigned order[16],open;
enum {NORMAL,FORCE_LENGTH,CHANGE_FRAME,TURNOVER_ACTOR,TURNOVER_MISSILE,
      SWITCH_SESSION,CHANGE_FORECAST,REENTER_BOUNCE,CHANGE_DEADLINE};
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
#include "actor_bounce_route_bodies.inc"
#include "g_cod1_grenade_hints.inc"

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


static C1PNGraph graph;
static unsigned char records[4][116];
static const C1PSNode nodes[4]={{0,2,{5,6,7}},{2,1,{69,6,20}},{3,1,{40,20,7}},{4,1,{56,6,20}}};
static const C1PSLink links[5]={{1,{0},1},{2,{0},10},{3,{0},1},{3,{0},10},{0,{0},1}};

static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t size){
    (void)error;(void)size;
    return !ActorOverlap(p,n,out,bytes)&&!ActorPathOutputPrivate(p,n)&&!ActorPathOutputPrivate(out,bytes);
}
static void GscTestDrop(void){gscTestSession=NULL;gscTestId=0;}
int G_Cod1GscNativeCampaignActive(void){return 1;}
unsigned CW_RegistryRevision(void){assert(0);return 0;}
int G_Cod1EntityStorageProtected(const void *p,size_t size) {
    return NativeGrenadeOverlap(p,size,cod1Actors,sizeof(cod1Actors)) ||
        NativeGrenadeOverlap(p,size,nativeGrenadeForecasts,sizeof(nativeGrenadeForecasts));
}

int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
    if(s!=(const void*)&sessionIdentity || gscTestBusy)
        return 0;
    sessionReads++;
    memset(out,0,sizeof(*out));
    out->state=GSC_SESSION_RUNNING;out->has_program=out->has_runtime=1;
    out->last_host_ms=sessionMs;out->logical_ms=sessionMs-500;out->origin_host_ms=500;
    out->session_id=gscTestId;
    return 1;
}

int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t*q,int*blocked) {
    assert(q->version==COD1_SPATIAL_VERSION && q->bytes==sizeof(*q));
    assert(q->contentsMask==COD1_ACTOR_GRENADE_MASK);
    assert(q->passEntity[0]==actorRef.slot && q->passEntity[1]==ENTITYNUM_NONE);
    arcSights++;
    *blocked=0;
    return COD1_SPATIAL_OK;
}

int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t*q,trace_t*result) {
    assert(q->contentsMask==COD1_ACTOR_GRENADE_MASK);
    assert(q->passEntity[0]==actorRef.slot && q->passEntity[1]==ENTITYNUM_NONE);
    arcTraces++;
    memset(result,0,sizeof(*result));
    result->fraction=1;
    result->entityNum=ENTITYNUM_NONE;
    return COD1_SPATIAL_OK;
}

int trap_Cod1PathWorldSight(const cod1SpatialTraceQuery_t*q,int*blocked) {
    assert(q->passEntity[0]==ENTITYNUM_NONE && q->passEntity[1]==ENTITYNUM_NONE);
    assert(q->contentsMask==0x820011 && q->mins[2]==17 && q->maxs[2]==72);
    routeSights++;
    *blocked=q->start[0]<30;
    return COD1_SPATIAL_OK;
}

int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*out) {
    assert(q->passEntity[0]==ENTITYNUM_NONE && q->passEntity[1]==ENTITYNUM_NONE);
    assert(q->contentsMask==0x820011 && q->mins[2]==18 && q->maxs[2]==72);
    routeTraces++;
    memset(out,0,sizeof(*out));
    memcpy(out->endpos,q->end,12);out->plane.normal[2]=1;
    out->entityNum=ENTITYNUM_WORLD;
    if(q->end[2]<q->start[2]){out->fraction=.25f;out->endpos[2]=q->start[2]-18;}
    else out->fraction=1;
    return COD1_SPATIAL_OK;
}

static int bound_sight(void*opaque,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
    const cod1ActorRouteGraphServices_t*s=opaque;
    return s->current(s->context)&&s->sight(s->context,a,mins,maxs,b,pass,pass2,mask,blocked)&&s->current(s->context);
}
static int bound_trace(void*opaque,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
    const cod1ActorRouteGraphServices_t*s=opaque;
    return s->current(s->context)&&s->trace(s->context,capsule,a,b,mins,maxs,pass,mask,out)&&s->current(s->context);
}

int G_Cod1NodeGraphPlanActorPath(GscSession*s,uint64_t id,const cod1ActorRouteGraphInput_t*input,
 const cod1ActorRouteGraphServices_t*services,cod1ActorRouteGraphPlan_t*out) {
    const vec3_t pickup={69,6,20};
    cod1ActorRouteGraphInput_t copy=*input;
    cod1ActorRouteGraphServices_t binding=*services;

    if(s!=(void*)&sessionIdentity || id!=51 || !gscTestBusy || !binding.current(binding.context))
        return 0;
    assert(VectorCompare(input->request.goal,pickup));
    assert(input->request.allowTraverse==1 && input->request.moveAllowanceSquared==0);
    routeCalls++;
    if (mode==CHANGE_FRAME) level.framenum++;
    if (mode==TURNOVER_ACTOR) {
        cod1EntityGeneration[actorRef.slot]++;
        cod1Actors[0].owner.generation++;
        cod1Sentients[0].owner.generation++;
        cod1Actors[0].grenadePreparation.busy=77;
        cod1Actors[0].pathPlanning=91;
    }
    if (mode==TURNOVER_MISSILE) cod1EntityGeneration[missile.slot]++;
    if (mode==SWITCH_SESSION) gscTestSession=(void*)&otherIdentity;
    if (mode==CHANGE_FORECAST) ++NativeGrenadeForecastOwner(&missile)->forecast.returnTime;
    if (mode==CHANGE_DEADLINE) ++g_entities[missile.slot].nextthink;
    if (mode==REENTER_BOUNCE) {
        G_RunMissile(g_entities+missile.slot);
        assert(routeCalls==1 && flights==1 && !surfaceEvents);
    }
    if(!binding.current(binding.context))
        return 0;
    if(mode==FORCE_LENGTH) {
        out->path=copy.path;
        C1PFSetShort(out->path.words,0x380,routeLength);
        out->result=(C1PNActorRouteResult){.action=C1PN_ACTOR_ROUTE_BUILT};
    } else {
        if(input->graphReceipt!=71) {
            assert(C1PFShort(input->path.words,0x380)==0);
            copy.path.nearestNode=-1;copy.path.nearestValid=copy.path.nearestFallback=0;
        }
        if(!C1PNActorRoute(&out->path,&out->result,&copy.path,&graph,&copy.request,
            bound_sight,bound_trace,NULL,&binding) || !binding.current(binding.context))
            return 0;
    }
    out->graphReceipt=71;out->topologyRevision=2;
    return 1;
}

int G_Cod1ActorGrenadeBroadcast(const GscEntityRef*ref,int now) {
    const GscEntityRef *bound=G_Cod1NativeGrenadeTurnCurrent(cod1NativeGrenadeTurn);
    if(!bound || !ActorRefEqual(ref,bound) || now!=level.time)
        return 0;
    notifies++;order[open++]=NOTICE;
    return 1;
}

void G_AddEvent(gentity_t*g,int event,int parm) {
    assert(g==g_entities+missile.slot && event==EV_COD1_GRENADE_BOUNCE && parm==7);
    assert(nativeGrenadeBounceTurn==NULL && G_Cod1NativeGrenadeTurnCurrent(cod1NativeGrenadeTurn));
    surfaceEvents++;
}
static int NativeGrenadeTerminalMaterial(const trace_t*unused){(void)unused;return 7;}

static int NativeGrenadeBounce(const GscEntityRef*ref,const cod1LocationTraceResult_t*contact,
    const GscEntityRef*target,cod1NativeGrenadeBounce_t*out) {
    C1GrenadeForecastOwner*record=NativeGrenadeForecastOwner(ref);
    assert(ActorRefEqual(ref,&missile) && record && record->stepping && !nativeGrenadeBounceTurn);
    assert(contact!=NULL && target!=NULL);
    VectorSet(record->forecast.origin,101,6,20);
    record->forecast.sampleTime=700;record->forecast.returnTime=750;record->forecastPublished=qtrue;
    *out=(cod1NativeGrenadeBounce_t){.audible=qtrue,.observersPending=qtrue};
    return 1;
}

static int NativeGrenadeStep(const cod1NativeGrenadeTurn_t*turn,cod1GrenadeTerminal_t*terminal) {
    const cod1LocationTraceResult_t contact={0};
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&terminal->ref);
    const GscEntityRef *bound=G_Cod1NativeGrenadeTurnCurrent(turn);
    if(!bound || !record || !record->stepping || record->noticing || !ActorRefEqual(bound,&terminal->ref))
        return 0;
    flights++;order[open++]=FLIGHT;
    return NativeGrenadeStepBounce(turn,terminal,&contact,&actorRef,qtrue);
}

static void install(const GscEntityRef*ref,int type,float x,float y,float z) {
    gentity_t*entity=g_entities+ref->slot;
    cod1EntityGeneration[ref->slot]=ref->generation;
    entity->inuse=qtrue;entity->s.number=(int)ref->slot;entity->s.eType=type;
    entity->r.linked=qtrue;
    VectorSet(entity->r.currentOrigin,x,y,z);
}

static void sentient(unsigned row,const GscEntityRef*ref,unsigned kind,unsigned pool,unsigned team) {
    cod1SentientRecord_t*s=cod1Sentients+row;
    s->owner=*ref;s->serial=101+row;s->activation=0;
    s->kind=kind;s->actorIndex=pool;s->defaults.team=team;
    cod1SentientByEntity[ref->slot]=row+1;
}

static void reset(int scenario) {
    memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    memset(nativeGrenadeForecasts,0,sizeof(nativeGrenadeForecasts));memset(cod1Actors,0,sizeof(cod1Actors));
    memset(cod1Sentients,0,sizeof(cod1Sentients));memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
    memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));
    memset(cod1EntityLinkParents,0,sizeof(cod1EntityLinkParents));
    cod1EntityActive=cod1EntityReady=1;cod1EntityEpoch=7;
    cod1ActorEngineSceneBusyEpoch=0;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;g_gravity.value=800;
    level.num_entities=missile.slot+1;level.maxclients=1;level.time=500;level.previousTime=450;level.framenum=7;
    g_frameSliceStage=G_FRAME_CLOSED;cod1NativeGrenadeTurn=NULL;nativeGrenadeBounceTurn=NULL;
    scripts=loops=notifies=flights=donorTraces=donorAi=logRefusals=open=surfaceEvents=0;
    routeCalls=routeSights=routeTraces=arcSights=arcTraces=sessionReads=0;
    scriptDone=1;partial=0;mode=scenario;routeLength=0;
    sessionMs=550;gscTestSession=(void*)&sessionIdentity;gscTestId=51;gscTestActorPrefixEpoch=actorRef.epoch;
    gscTestBusy=gscTestStopRequested=gscTestCompleted=0;
    install(&launcher,ET_PLAYER,25,26,27);
    install(&actorRef,ET_GENERAL,5,6,7);
    install(&foreign,ET_GENERAL,0,0,0);
    install(&missile,ET_MISSILE,100,6,20);
    g_entities[missile.slot].r.ownerNum=launcher.slot;
    g_entities[missile.slot].parent=g_entities+launcher.slot;
    g_entities[missile.slot].nextthink=780;
    NativeGrenadeRegister(&missile);
    NativeGrenadeRecordLauncher(&missile,&launcher);
    sentient(0,&actorRef,COD1_ACTOR_LEASE_ACTOR,0,2);
    sentient(1,&launcher,COD1_ACTOR_LEASE_PLAYER,COD1_ACTOR_NO_INDEX,1);
    cod1Actors[0].owner=actorRef;cod1Actors[0].sentientIndex=0;
    cod1Actors[0].serial=cod1Sentients[0].serial;
    cod1Actors[0].alive=cod1Actors[0].nativeDataInitialized=1;
    cod1ActorByEntity[actorRef.slot]=1;
    cod1Sentients[0].enemyKnown=1;
    cod1Actors[0].grenade1164=missile;
    cod1Actors[0].critical.stack[0]=5;
    cod1Actors[0].critical.stack[1]=9;
    cod1Actors[0].critical.top=1;
    cod1Actors[0].turretMount.currentStack[0]=4;
    C1PFSetShort((unsigned char*)cod1Actors[0].defaults.pathWords,0x38a,2047);
    C1PFSetFloat((unsigned char*)cod1Actors[0].defaults.pathWords,0x3b0,32768);
    level.spawning=qtrue;Cod1GrenadeHintsBegin();
    level.spawning=qfalse;Cod1GrenadeHintsFinish();
}

static int frame(int now){
    return G_OpenFrame(now)&&G_RunFrameSliceImpl(now,0)==COD1_FRAME_DONE;
}

static int signed_path_length(void){
    return C1PFShort((unsigned char*)cod1Actors[0].defaults.pathWords,0x380);
}

int main(void) {
    cod1ActorRecord_t *actor=&cod1Actors[0];
    C1GrenadeForecastOwner *record=&nativeGrenadeForecasts[missile.slot];

    for(unsigned i=0;i<4;i++) {
        C1PFSetShort(records[i],0x20,nodes[i].active);
        C1PFSetWord(records[i],0x24,1);
        memcpy(records[i]+0x38,nodes[i].origin,12);
    }
    graph=(C1PNGraph){&records[0][0],4,C1NTreeBuild(&records[0][0],sizeof(records),4),nodes,links,5};
    CHECK(graph.tree!=NULL);
    reset(NORMAL);
    CHECK(frame(550));
    CHECK(scripts==1&&notifies==1&&flights==1&&routeCalls==1&&surfaceEvents==1&&sessionReads==1);
    CHECK(order[0]==NOTICE&&order[1]==FLIGHT&&open==2&&!donorTraces&&!logRefusals);
    CHECK(signed_path_length()==2&&!routeSights&&routeTraces==2&&arcSights==1&&arcTraces==1);
    CHECK(ActorRefEqual(&record->secondary,&actorRef)&&g_entities[missile.slot].nextthink==1780);
    CHECK(actor->nativeInteraction1170==1&&actor->grenadePreparation.mode==COD1_ARC_MIN_TIME);
    CHECK(actor->grenadePreparation.launch[0]==69&&actor->grenadePreparation.launch[2]==80&&
        actor->grenadePreparation.offset[2]==60&&
        actor->grenadePreparation.velocity[0]==-383.384186f&&
        actor->grenadePreparation.velocity[1]==174.265549f&&
        actor->grenadePreparation.velocity[2]==-427.373474f);
    CHECK(actor->scriptedController.timer28==605&&actor->scriptedController.timer2c==600&&
        actor->scriptedController.timer34==1100&&!gscTestBusy&&!actor->grenadePreparation.busy);
    CHECK(!nativeGrenadeBounceTurn&&!cod1NativeGrenadeTurn);
    puts("BOUNCE_ROUTE live_slot_signed_path_fresh_owner_and_mortar=1");

    sessionMs=600;routeSights=routeTraces=0;
    CHECK(frame(600));
    CHECK(routeCalls==2&&surfaceEvents==2&&notifies==1&&!routeSights&&!routeTraces);
    CHECK(g_entities[missile.slot].nextthink==1780&&actor->scriptedController.timer2c==600&&
        actor->scriptedController.timer34==1100);
    puts("BOUNCE_ROUTE repeated_owner_retained_path_no_second_extension=1");

    for(int count=-1;count<=0;count++) {
        reset(FORCE_LENGTH);
        routeLength=count;record->secondary=actorRef;
        CHECK(frame(550)&&routeCalls==1&&!record->secondary.epoch&&logRefusals==1&&!surfaceEvents);
        CHECK(ActorRefEqual(&actor->grenade1164,&missile)&&g_entities[missile.slot].nextthink==780);
        CHECK(signed_path_length()==count&&!actor->nativeInteraction1170&&!actor->scriptedController.timer2c);
        puts(count?"BOUNCE_ROUTE negative_path_refuses_claim_and_drops_only_self=1":
                   "BOUNCE_ROUTE zero_path_refuses_claim_and_drops_only_self=1");
    }

    reset(NORMAL);record->secondary=foreign;
    CHECK(frame(550)&&!routeCalls&&!arcSights&&ActorRefEqual(&record->secondary,&foreign)&&logRefusals==1);
    CHECK(!actor->nativeInteraction1170&&g_entities[missile.slot].nextthink==780);
    puts("BOUNCE_ROUTE foreign_association_never_replanned_or_dropped=1");

    reset(NORMAL);sessionMs=500;
    CHECK(frame(550)&&sessionReads==1&&!routeCalls&&logRefusals==1&&!record->secondary.epoch);
    CHECK(!gscTestBusy&&!actor->grenadePreparation.busy&&!actor->nativeInteraction1170);
    puts("BOUNCE_ROUTE stale_campaign_session_clock_refused=1");

    reset(NORMAL);actor->critical.stack[0]=4;actor->turretMount.currentStack[0]=5;
    CHECK(frame(550)&&surfaceEvents==1&&!routeCalls&&!sessionReads&&!arcSights&&!logRefusals);
    puts("BOUNCE_ROUTE committed_state_cannot_replace_pending_base=1");

    for(int control=CHANGE_FRAME;control<=CHANGE_DEADLINE;control++) {
        static const char *names[]={"frame_stamp","actor_generation","missile_generation",
            "session_replacement","forecast_revision","recursive_entry","deadline_replacement"};
        if(control==REENTER_BOUNCE)
            continue;
        reset(control);
        CHECK(frame(550)&&routeCalls==1&&!surfaceEvents&&!record->secondary.epoch);
        CHECK(!signed_path_length()&&!actor->nativeInteraction1170&&!actor->scriptedController.timer34&&
            !gscTestBusy&&!nativeGrenadeBounceTurn&&!cod1NativeGrenadeTurn);
        CHECK(g_entities[missile.slot].nextthink==(control==CHANGE_DEADLINE?781:780));
        if(control==TURNOVER_ACTOR)CHECK(actor->grenadePreparation.busy==77&&actor->pathPlanning==91);
        else CHECK(!actor->grenadePreparation.busy&&!actor->pathPlanning);
        printf("BOUNCE_ROUTE %s_revokes_publication=1\n",names[control-CHANGE_FRAME]);
    }

    reset(REENTER_BOUNCE);
    CHECK(frame(550)&&routeCalls==1&&flights==1&&surfaceEvents==1&&logRefusals==0);
    CHECK(ActorRefEqual(&record->secondary,&actorRef)&&g_entities[missile.slot].nextthink==1780);
    puts("BOUNCE_ROUTE recursive_native_entry_keeps_single_transaction=1");

    C1NTreeFree((C1NTree*)graph.tree);
    puts("PASS native actor bounce route cases=14");
    return 0;
}

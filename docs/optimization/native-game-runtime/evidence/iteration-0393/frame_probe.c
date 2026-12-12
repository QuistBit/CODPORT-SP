#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_actor.h"
#include "g_cod1_actor_read_phase.h"
#include "../qcommon/cod1_xanim_clock.h"
#include <stdarg.h>
#define C1GA_COUNT 2078u
#define CHECK(c) do { if(!(c)) { fprintf(stderr,"frame:%d %s\n",__LINE__,#c); exit(3); } }while(0)
extern GscSession *StartProbe(int,int,uint64_t *);
extern void StopProbe(GscSession *);
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
vmCvar_t g_gametype;
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch,cod1EntityEpoch;
static int gscTestStopRequested,gscTestCompleted,errors,visits,control;
static int phasePaused,cut;
static int PauseBetweenTasks(void) {
    if(visits!=1 || cut)return 0;
    cut=1;
    return 1;
}
qboolean G_Cod1MapEntities(void){return qtrue;}
void QDECL G_Error(const char *fmt,...){++errors;}
void QDECL G_Printf(const char *fmt,...){(void)fmt;}
/* No rendering or unrelated services in the frame prefix. */
#define C1FP35_Begin(t) (0)
#define C1FP35_End(a,b,c) ((void)0)
typedef int c1fp35Token;
#define G_Cod1RngOwnerEnd() ((void)0)
#define G_Cod1GscTestShutdown() ((void)0)
#define G_CheckPendingSaveGame() ((void)0)
#define G_UpdateCvars() ((void)0)
#define G_Cod1GscLoopSoundFrame() ((void)0)
#define trap_Milliseconds() (0)
static int G_FrameSliceExpired(void){return 0;}
static int origins;
static int64_t CountOrigin(const GscSession *s,uint64_t id,uint64_t runtime,uint64_t generation,int now) {
    ++origins;
    return gsc_session_actor_frame_origin(s,id,runtime,generation,now);
}
#define gsc_session_actor_frame_origin CountOrigin
#include "g_cod1_actor_teleport.h"
/* Outside the selected pair, dispatch is a test failure. */
#define G_Cod1ActorTeleport(...) (exit(9),C1_TELEPORT_UNAVAILABLE)
#define G_Cod1ActorGrenadeInvoke(...) (exit(9),"unexpected")
#include "frame_bodies.inc"
#undef gsc_session_actor_frame_origin

static int starts,ends,failed;
/* Observe the live forwarded call without changing its address or receipt. */
static int ProbeDispatch(void *user,const GscActorMethodRequest *request,GscActorMethodReply *out,
                         char *err,size_t cap,int (*current)(void *),void *context) {
    GscActorMethodRequest copy=*request;
    int before=origins,ok;
    CHECK(gsc_session_actor_method_bound(user,request,current,context));
    CHECK(!gsc_session_actor_method_bound(user,&copy,current,context));
    CHECK(!gsc_session_actor_method_bound(user,request,current,&copy));
    CHECK(!gsc_session_actor_method_bound(user,request,NULL,context));
    ok=GscActorMethodGameInvoke(user,request,out,err,cap,current,context);
    if(ok)CHECK(out->kind==GSC_ACTOR_METHOD_RESULT_VOID && origins-before==2);
    return ok;
}
GscActorMethodHost ProbeHost(GscSession *s) {
    GscActorMethodHost host={s,ProbeDispatch};
    return host;
}

void ObserveFence(void) {
    const GscActorMethodGameCall *c=gscPredictionCall;
    GscActorMethodRequest copy;
    if(!c)return;
    CHECK(c->checked && c->session==gscTestSession && c->now==17100 && c->frame==33);
    copy=*c->request;
    CHECK(copy.now_ms==17100 && !copy.initializing && !copy.invalid_operands && copy.entity.slot==144);
    CHECK(!gsc_session_actor_method_bound(c->session,&copy,c->current,c->context));
    CHECK(!G_Cod1GamePredictionCurrent(&copy,gscFrameCursor.generation,(void *)c));
    CHECK(!G_Cod1GamePredictionCurrent(c->request,gscFrameCursor.generation,(void *)c));
    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION) {
        starts++;
        if(control==5)++cod1Sentients[0].serial;
    } else {
        CHECK(copy.method==GSC_ACTOR_END_PREDICTION);
        ends++;
        if(control==6)++cod1Actors[0].dobj.summary.topologySerial;
    }
}

static c1atl14Node_t nodes[C1GA_COUNT];
static C1GANotifyState notify;
static C1GANameEntry names[C1GA_COUNT];
static unsigned order[C1GA_COUNT];
static C1GARecord *r=cod1GenericActors;
static C1ActorXAnim *o;

static cod1ActorRecord_t saved,modified;
static C1AIRecord savedProjection,modifiedProjection;
static gentity_t savedBody,modifiedBody;
static unsigned char expected[384];

static void Fill(int after,int backend) {
    cod1ActorRecord_t *a=cod1Actors;
    C1AIRecord *p=cod1ActorImmediate;
    gentity_t *body=g_entities+144;
    unsigned i,n=0;
    unsigned char input[384];
    for(i=0;i<384;i++)input[i]=(unsigned char)((i*29+17)^(after?255:0));
    input[14]=input[15]=0;
    if(!after)memcpy(expected,input,384);
#define TAKE(x) do { memcpy(&(x),input+n,sizeof(x)); n+=sizeof(x); } while(0)
    TAKE(a->defaults.allocation.cell025c);
    TAKE(a->scriptedController.requestedCategory260);
    TAKE(a->nativeMode264);
    TAKE(a->scriptedController.nativeClass268);
    TAKE(a->scriptedController.requestedClass269);
    CHECK(n==14);
    n+=2;
    TAKE(a->defaults.lifeWords);
    TAKE(a->defaults.allocation.cell0134);
    TAKE(a->orientAngles138);
    TAKE(p->cell0144);
    TAKE(a->defaults.allocation.cell0120);
    TAKE(a->nativeData.orientation.pitch);
    TAKE(a->nativeData.orientation.yaw);
    TAKE(a->nativeData.orientation.yawCopy);
    TAKE(a->orientWord130);
    TAKE(a->desiredAngle148);
    TAKE(body->r.currentOrigin);
    TAKE(body->r.currentAngles);
    TAKE(a->nativeData.orientation.lookforward);
    TAKE(a->nativeData.orientation.lookright);
    TAKE(a->nativeData.orientation.lookup);
    CHECK(n==384);
#undef TAKE
    if(after||backend) {
        p->runtime=r->runtime;p->catalog=r->catalog;p->lease=r->lease;
        p->knownAngle=p->known144=1;p->tick=17050+after*50;
        p->cell0138=a->orientAngles138[0];
        p->cell013c=a->orientAngles138[1];
        p->cell0140=a->orientAngles138[2];
    } else {
        memset(p,0,sizeof(*p));
        memset(expected+0x128,0,4);
    }
    a->desiredAngleUnavailable=after;
    memset(a->nativeData.entity.origin,after+1,12);
    memset(a->nativeData.entity.angles,after+5,12);
    if(!after) {
        saved=*a;savedProjection=*p;savedBody=*body;
    } else {
        /* Writes outside the original transfer must survive End. */
        saved.nativeData.orientation.lookPitch=a->nativeData.orientation.lookPitch=12;
        saved.nativeData.orientation.lookYaw=a->nativeData.orientation.lookYaw=19;
        saved.nativeData.orientation.history[20]=a->nativeData.orientation.history[20]=31;
        saved.scriptedController.force250=a->scriptedController.force250=1;
        saved.scriptedController.lastCategory258=a->scriptedController.lastCategory258=4;
        saved.nativeData.entity.nativeEntityFlags=a->nativeData.entity.nativeEntityFlags=0x1000;
        saved.nativeData.entity.originTrajectory[0]=a->nativeData.entity.originTrajectory[0]=95;
        saved.defaults.pathWords[0]=a->defaults.pathWords[0]=93;
        savedBody.s.eFlags=body->s.eFlags=11;
        savedBody.s.pos.trBase[0]=body->s.pos.trBase[0]=17;
        modified=*a;modifiedProjection=*p;modifiedBody=*body;
    }
}
static void Verify(int restored) {
    CHECK(!memcmp(cod1Actors,restored?&saved:&modified,sizeof(saved)));
    CHECK(!memcmp(cod1ActorImmediate,restored?&savedProjection:&modifiedProjection,sizeof(savedProjection)));
    CHECK(!memcmp(g_entities+144,restored?&savedBody:&modifiedBody,sizeof(savedBody)));
}
static int executor;

static void Setup(int backend) {
    executor=backend;
    unsigned i;
    uint64_t runtime;
    starts=ends=failed=0;
    gscTestSession=StartProbe(backend,control,&runtime);
    gscTestId=29;
    gscTestMapEpoch=cod1EntityEpoch=cod1GenericEpoch=77;
    cod1GenericReceipt=101;
    cod1EntityActive=cod1EntityReady=cod1NativeAnimEnabled=1;
    g_gametype.integer=GT_SINGLE_PLAYER;
    level.num_entities=160;
    level.time=17000; level.framenum=31;
    g_entities[144].inuse=qtrue; g_entities[144].s.number=144;
    cod1EntityGeneration[144]=3;
    cod1ActorByEntity[144]=cod1SentientByEntity[144]=1;
    memset(r,0,sizeof(*r)); memset(&notify,0,sizeof(notify)); memset(nodes,0,sizeof(nodes));
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
    memset(cod1Actors,0,sizeof(cod1Actors[0]));
    memset(cod1Sentients,0,sizeof(cod1Sentients[0]));
    r->nodes=nodes; r->notify=&notify; r->names=names;
    r->lease.entity=(GscEntityRef){77,144,3};
    cod1Actors[0].owner=cod1Sentients[0].owner=r->lease.entity;
    cod1Actors[0].serial=cod1Sentients[0].serial=r->lease.serial=19;
    cod1Sentients[0].kind=r->lease.kind=COD1_ACTOR_LEASE_ACTOR;
    cod1Actors[0].nativeDataInitialized=cod1Actors[0].alive=1;
    cod1Actors[0].dobj.present=1;
    cod1Actors[0].dobj.summary.topologySerial=7;
    r->used=1; r->runtime=runtime; r->revision=1; r->catalog=43; r->tick=17050;
    notify.ownerIdentity=29;
    for(i=0;i<C1GA_COUNT;i++){order[i]=i;nodes[i].rate=1;notify.flags[i].cursor=-1;}
    cod1GenericDefinitions[0].children=C1GA_COUNT-1;
    CHECK(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    nodes[0].currentWeight=nodes[0].goalWeight=nodes[1].currentWeight=nodes[1].goalWeight=1;
    nodes[1].phase=nodes[1].oldPhase=.125f;
    o=ActorXAnimAcquire(r);
    CHECK(o && o->tree.live==2 && ActorLeaseValid(&r->lease));
    errors=visits=phasePaused=cut=0;
    Fill(0,executor);
}

int OnPosition(const GscEntityRef *entity,float value) {
    uint64_t generation=gscFrameCursor.generation;
    cod1ActorReadPhase_t phase;
    CHECK(ActorRefEqual(entity,&r->lease.entity));
    CHECK(G_Cod1ScriptFrameEntered() && G_Cod1GscReservePhase(r->runtime,generation,&phase));
    CHECK(phase.now==17100 && phase.previousTime==17050 && phase.logical==100 &&
          phase.origin==17000 && phase.gameFrame==33 && phase.generation==2);
    CHECK(!G_Cod1GscReservePhase(r->runtime+1,generation,&phase));
    CHECK(!G_Cod1GscReservePhase(r->runtime,generation+1,&phase));
    if(!visits) {
        c1XAnimTxn_t tx;
        CHECK(value==1 && starts==1 && !ends && !G_Cod1ActorReserveSettled());
        CHECK(!memcmp(expected,cod1ActorReserve.fields.image,sizeof(expected)));
        Fill(1,executor);
        CHECK(C1XAnimStart(&tx,&o->tree));
        C1XAnimEdit(&tx,1)->server.phase=.375f;
        C1XAnimEdit(&tx,1)->flag.token=3;
        CHECK(!ActorReserveClock(r,generation,&tx) && nodes[1].phase==.125f);
        C1XAnimEdit(&tx,1)->flag.token=0;
        origins=0;
        CHECK(ActorReserveClock(r,generation,&tx));
        printf("origin_checks_per_clock=%d\n",origins);
        C1XAnimDiscard(&tx);
        CHECK(nodes[1].phase==.375f);
    } else {
        CHECK(visits==1 && value==2 && nodes[1].phase==.375f);
#define REFUSE(v) do { ++(v); CHECK(!ActorReserveEnd(r,generation)); --(v); } while(0)
        {
            C1ActorXAnimCommand edit={0};
            c1XAnimRow_t *row;
            edit.owner=o;edit.source=edit.stage=r;edit.revision=r->revision;
            edit.identity=o->identity; edit.direct=1; edit.target=1;
            strcpy(edit.name,"probe");
            CHECK(C1XAnimStart(&edit.tx,&o->tree));
            row=C1XAnimEdit(&edit.tx,1);
            CHECK(row);
            row->flag.token=3;
            CHECK(ActorXAnimCommandGenerations(&edit,1,1));
            CHECK(!ActorXAnimPublishCommand(&edit));
            edit.reserveFrame=generation;
            CHECK(ActorXAnimPublishCommand(&edit) && notify.nameCount==1);
            C1XAnimDiscard(&edit.tx);
        }
        REFUSE(cod1ActorImmediate->runtime);
        REFUSE(cod1ActorImmediate->catalog);
        REFUSE(cod1ActorImmediate->lease.serial);
        REFUSE(notify.pending[1]);
        Verify(0);
        REFUSE(cod1Actors[0].dobj.summary.topologySerial);
        REFUSE(cod1Actors[0].dobj.busy);
        REFUSE(cod1EntityGeneration[144]);
        REFUSE(cod1Sentients[0].serial);
        REFUSE(cod1ActorByEntity[144]);
        REFUSE(gscTestMapEpoch);
        REFUSE(gscTestId);
        REFUSE(level.previousTime);
        REFUSE(level.framenum);
        REFUSE(gscFrameCursor.generation);
        REFUSE(level.time);
        CHECK(nodes[1].phase==.375f && !G_Cod1ActorReserveSettled());
        Verify(0);
        if(control==2) {
            ActorXAnimRetire(0);
            CHECK(!G_Cod1ActorReserveSettled() && !cod1ActorReserve.cells);
        }
    }
    Verify(0);
    ++visits;
    return 1;
}

/* Drive the production phase functions. Native cursor selection and the
 * unrelated map hosts are controlled. Neither session.busy nor task is set here. */
int G_Cod1GscTestRunFrameSlice(int now,int (*expired)(void)) {
    char err[512]={0};
    cod1ActorReadPhase_t phase;
    CHECK(G_Cod1ScriptFrameEntered());
    if(!phasePaused) {
        gscFrameCursor.stage=GSC_FRAME_NATIVE;
        gscFrameCursor.sessionId=gscTestId;
        gscFrameCursor.nativeStage=NATIVE_CURRENT;
        CHECK(gsc_session_r237_frame_begin(gscTestSession,gscTestId,now,&gscFrameCursor.generation,err,sizeof(err)));
        CHECK(!G_Cod1GscReservePhase(r->runtime,gscFrameCursor.generation,&phase));
    }
    if(phasePaused!=1) {
        int result=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gscFrameCursor.generation,0,PauseBetweenTasks,err,sizeof(err));
        if(result==2) {
            CHECK(visits==1 && cut && !G_Cod1ActorReserveSettled());
            phasePaused=2;
            return 0;
        }
        if(result!=1) {
            const char *why=control==3?"nested BeginPrediction":control==4?"EndPrediction without matching BeginPrediction":
                control==5?"BeginPrediction snapshot refused":control==6?"EndPrediction restore refused":NULL;
            if(!why || !strstr(err,why))fprintf(stderr,"unexpected: %s\n",err);
            CHECK(!result && why && strstr(err,why));
            printf("expected_refusal=%s\n",why);
            failed=1;
            return 0;
        }
        phasePaused=1;
        return 0;
    }
    gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gscFrameCursor.generation,1,NULL,err,sizeof(err))==1);
    phasePaused=0;
    return 1;
}
int main(void) {
    int backend,tick,done;
    for(backend=0;backend<2;backend++)for(control=0;control<=6;control++) {
        Setup(backend);
        for(tick=17050;tick<=17100;tick+=50) {
            CHECK(G_OpenFrame(tick));
            CHECK(G_RunFrameSliceImpl(tick,0)==COD1_FRAME_MORE);
            CHECK(!G_Cod1ScriptFrameEntered() && !gscPredictionCall);
            if(failed)break;
            CHECK(phasePaused && G_OpenFrame(tick));
            if(tick==17100) {
                CHECK(cut && visits==1 && phasePaused==2 && !G_Cod1ActorReserveSettled());
                CHECK(!ActorReserveEnd(r,gscFrameCursor.generation) && nodes[1].phase==.375f);
                CHECK(G_RunFrameSliceImpl(tick,0)==COD1_FRAME_MORE && !gscPredictionCall);
                if(failed)break;
                CHECK(phasePaused==1 && !G_Cod1ScriptFrameEntered() && visits==2 && G_OpenFrame(tick));
            }
            done=G_RunFrameSliceImpl(tick,0);
            CHECK(!G_Cod1ScriptFrameEntered() && !phasePaused);
            if(tick==17100 && control) {
                CHECK(done==COD1_FRAME_MORE && errors==1 && g_frameSliceStage==G_FRAME_SCRIPT);
                CHECK(!G_ReserveBoundary() && errors==2);
            } else CHECK(done==COD1_FRAME_DONE && !errors && g_frameSliceStage==G_FRAME_ENTITIES);
            g_frameSliceStage=G_FRAME_CLOSED;
        }
        CHECK(failed==(control>=3));
        if(control==0) {
            CHECK(starts==2 && ends==2 && visits==2 && G_Cod1ActorReserveSettled());
            CHECK(nodes[1].phase==.125f && !notify.nameCount && !notify.flags[1].token && notify.serial==1);
            Verify(1);
        } else if(control<=2) {
            CHECK(starts==1 && !ends && visits==2 && !G_Cod1ActorReserveSettled());
        } else if(control==6) {
            CHECK(starts==1 && ends==1 && visits==2 && !G_Cod1ActorReserveSettled());
            --cod1Actors[0].dobj.summary.topologySerial;
            Verify(0);
            CHECK(nodes[1].phase==.375f && notify.nameCount==1);
        } else {
            CHECK(visits==0 && G_Cod1ActorReserveSettled()==(control!=3) && !ends);
            CHECK(starts==(control!=4) && nodes[1].phase==.125f);
            Verify(1);
        }
        printf("backend=%d control=%d begin_fences=%d end_fences=%d suspended=%d failure=%d boundaries=%d settled=%d\n",
               backend,control,starts,ends,cut,failed,errors,G_Cod1ActorReserveSettled());
        g_frameSliceStage=G_FRAME_CLOSED;
        ActorReserveClear(); ActorXAnimRetire(0);
        StopProbe(gscTestSession);
    }
    puts("PASS typed prediction pair through VM Session GAME and Actor");
    return 0;
}

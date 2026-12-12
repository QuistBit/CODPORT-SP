#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_actor.h"
#include "g_cod1_actor_read_phase.h"
#include "../qcommon/cod1_xanim_clock.h"
#include "../qcommon/cod1_actor_bone14.h"
#include "../qcommon/cod1_actor_clock_ranges46.h"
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

static int starts,ends,failed,steps,wake;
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
    if(ok) {
        CHECK(out->kind==(request->method==GSC_ACTOR_PREDICT_ANIM?
            GSC_ACTOR_METHOD_RESULT_INTEGER:GSC_ACTOR_METHOD_RESULT_VOID));
        CHECK(origins-before==2);
    }
    return ok;
}
GscActorMethodHost ProbeHost(GscSession *s) {
    GscActorMethodHost host={s,ProbeDispatch};
    return host;
}

static int modeCalls,validations,armed,challenged;
static int ModeValidate(void *u,const GscEntityRef *q,uint64_t runtime,int now,char *error,size_t cap,
                        int (*current)(void *),void *ctx) {
    ++validations;
    return now==17100 && ActorRefEqual(q,&cod1GenericActors[0].lease.entity) &&
        runtime==cod1GenericActors[0].runtime && ActorLeaseValid(&cod1GenericActors[0].lease) && current(ctx);
}
static int ModeInvoke(void *u,const GscActorAnimationRequest *q,char *error,size_t cap,
                      int (*current)(void *),void *ctx) {
    GscActorAnimationRequest copy=*q;
    int legacy=0,ok,before=origins;
    uint64_t frame;
    const void *session;
    CHECK(current(ctx) && q->now_ms==17100 && q->catalog_identity==cod1GenericActors[0].catalog);
    CHECK(MapModeSessionTake(&copy,current,ctx,&session,&frame)<0);
    CHECK(MapModeSessionTake(q,current,&copy,&session,&frame)<0);
    modeCalls++;
    if(modeCalls==2){
        armed=1;
        if(control==7)cod1ControllerAnimation.busy=1;
        if(control==8)cod1ControllerOperation.busy=1;
        if(control==9)cod1ActorAnimationMotions[0].used=1;
    }
    ok=ActorModeDispatch(q,error,cap,current,ctx,&legacy);
    armed=0;
    CHECK(!legacy && ok>=0);
    if(ok){
        CHECK(origins-before==2);
        CHECK(MapModeSessionTake(q,current,ctx,&session,&frame)<0);
        CHECK(cod1Actors[0].nativeMode264==(uint32_t)ActorModeNumber(q->notify));
        if(modeCalls==3)CHECK(cod1Actors[0].nativeMode264==6);
        if(modeCalls==4)CHECK(!cod1Actors[0].nativeMode264);
        CHECK(cod1Actors[0].nativeData.entity.nativeEntityFlags==
             (cod1Actors[0].nativeMode264==8?0x4010200u:0x4000200u));
    }
    return ok;
}
GscActorAnimationHost ModeHost(void){
    GscActorAnimationHost h={NULL,ModeValidate,ModeInvoke};return h;
}
extern uint64_t CurrentCatalog(const GscSession *);
void ObserveFence(void) {
    const GscActorMethodGameCall *c=gscPredictionCall;
    GscActorMethodRequest copy;
    if(armed && !challenged){
        challenged=1;
        if(control==3)++cod1Actors[0].dobj.summary.topologySerial;
        if(control==4)cod1Actors[0].nativeData.entity.nativeEntityFlags|=2;
        if(control==5)++cod1Actors[0].serial;
        if(control==6)cod1Actors[0].nativeMode264=7;
    }
    if(!c)return;
    CHECK(c->checked && c->session==gscTestSession && c->now==17100 && c->frame==33);
    copy=*c->request;
    CHECK(copy.now_ms==17100 && !copy.initializing && !copy.invalid_operands && copy.entity.slot==144);
    CHECK(!gsc_session_actor_method_bound(c->session,&copy,c->current,c->context));
    CHECK(!G_Cod1GamePredictionCurrent(&copy,gscFrameCursor.generation,(void *)c));
    CHECK(!G_Cod1GamePredictionCurrent(c->request,gscFrameCursor.generation,(void *)c));
    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION)starts++;
    else if(copy.method==GSC_ACTOR_END_PREDICTION)ends++;
    else {
        CHECK(copy.method==GSC_ACTOR_LERP_POSITION);
        ++steps;
    }
}
static c1atl14Node_t nodes[C1GA_COUNT];
static C1GANotifyState notify;
static C1GANameEntry names[C1GA_COUNT];
static unsigned order[C1GA_COUNT];
static C1GARecord *r=cod1GenericActors;
static C1ActorXAnim *o;


static C1ActorReserveFields initial;
static const float pos[]={5,6,7},next[]={6.5f,6,8},rot[]={-12.125f,95.125f,-7};
static void Resources(void) {
    cod1ActorRecord_t *a=cod1Actors;
    gentity_t *ent=g_entities+144;
    cod1DObjSummary_t *model=&a->dobj.summary;
    const float phys[]={55,56,57};
    model->version=COD1_DOBJ_VERSION;
    model->bytes=sizeof(*model);
    model->modelCount=model->boneCount=1;
    model->topologySerial=7;
    a->nativeMode264=0;
    a->nativeData.entity.nativeEntityFlags=0x4000200;
    memset(ent->r.currentAngles,0,12);
    memcpy(ent->r.currentOrigin,pos,12);
    memcpy(a->defaults.lifeWords,phys,12);
    a->defaults.lifeWords[6]=0xbeef07fe;
    memcpy(a->defaults.lifeWords+11,pos,12);
    notify.serial=1;
    memset(&initial,0,sizeof(initial));
    ActorReserveTransfer(&initial,r,0);
}
static void Setup(int backend) {
    unsigned i;
    uint64_t runtime;
    modeCalls=validations=armed=challenged=0;
    memset(&cod1ControllerAnimation,0,sizeof(cod1ControllerAnimation));
    memset(&cod1ControllerOperation,0,sizeof(cod1ControllerOperation));
    cod1ActorAnimationMotions[0].used=0;
    steps=wake=starts=ends=failed=0;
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
    r->used=1; r->runtime=runtime; r->revision=1; r->catalog=CurrentCatalog(gscTestSession); r->tick=17050;
    notify.ownerIdentity=29;
    for(i=0;i<C1GA_COUNT;i++){order[i]=i;nodes[i].rate=1;notify.flags[i].cursor=-1;}
    cod1GenericDefinitions[0].children=C1GA_COUNT-1;
    CHECK(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    nodes[0].currentWeight=nodes[0].goalWeight=nodes[1].currentWeight=nodes[1].goalWeight=1;
    nodes[1].phase=nodes[1].oldPhase=.125f;
    Resources();
    o=ActorXAnimAcquire(r);
    CHECK(o && o->tree.live==2 && ActorLeaseValid(&r->lease));
    errors=visits=phasePaused=cut=0;
}
static void Verify(int moved,unsigned mode,unsigned flags) {
    C1ActorReserveFields actual={0},expected=initial;
    const float velocity[]={30,0,20},orientation[]={347.8765869140625f,95.11962890625f,95.11962890625f};
    const uint32_t ground=0xbeef07ff;
    ActorReserveTransfer(&actual,r,0);
    if(moved) {
        memcpy(expected.image+0x1c,velocity,12);
        memcpy(expected.image+0x28,&ground,4);
        memset(expected.image+0x3c,0,12);
        memcpy(expected.image+0x130,orientation,12);
        memcpy(expected.image+0x144,next,12);
        memcpy(expected.image+0x150,rot,12);
        memcpy(expected.origin,next,12);
        memcpy(expected.angles,rot,12);
    }
    expected.image[8]=(unsigned char)mode;
    CHECK(cod1Actors[0].nativeData.entity.nativeEntityFlags==flags);
    CHECK(!memcmp(&actual,&expected,sizeof(actual)));
    CHECK(nodes[1].phase==.125f && notify.serial==1 && o->tree.live==2);
}
int OnPosition(const GscEntityRef *entity,float value) {
    CHECK(ActorRefEqual(entity,&r->lease.entity));
    CHECK(G_Cod1ScriptFrameEntered() && level.time==17100 && !gscPredictionCall);
    CHECK(value==++visits && control<2 && starts==1 && ends==(visits>1));
    CHECK(G_Cod1ActorReserveSettled()==(visits>1));
    if(visits==1)Verify(!control,control?3:8,control?0x4000200:0x4010200);
    if(visits==2)Verify(0,control?8:4,control?0x4000200:0x4010200);
    if(visits==3)Verify(1,8,0x4010200);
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
            const char *why=control==2?"invalid animMode":"actor animation host refused";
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
    for(backend=0;backend<2;backend++)for(control=0;control<=9;control++) {
        Setup(backend);
        for(tick=17050;tick<=17100;tick+=50) {
            CHECK(G_OpenFrame(tick));
            CHECK(G_RunFrameSliceImpl(tick,0)==COD1_FRAME_MORE);
            CHECK(!G_Cod1ScriptFrameEntered() && !gscPredictionCall);
            if(failed)break;
            CHECK(phasePaused && G_OpenFrame(tick));
            if(tick==17100) {
                CHECK(cut && visits==1 && phasePaused==2 && !G_Cod1ActorReserveSettled());
                CHECK(!ActorReserveEnd(r,gscFrameCursor.generation));
                CHECK(G_RunFrameSliceImpl(tick,0)==COD1_FRAME_MORE && !gscPredictionCall);
                if(failed)break;
                CHECK(phasePaused==1 && !G_Cod1ScriptFrameEntered() && visits==3 && G_OpenFrame(tick));
            }
            done=G_RunFrameSliceImpl(tick,0);
            CHECK(!G_Cod1ScriptFrameEntered() && !phasePaused);
            CHECK(done==COD1_FRAME_DONE && !errors && g_frameSliceStage==G_FRAME_ENTITIES);
            g_frameSliceStage=G_FRAME_CLOSED;
        }
        CHECK(failed==(control>=2) && starts==1 && !wake && modeCalls==validations);
        if(!failed) {
            CHECK(visits==3 && steps==2-control && ends==1 && G_Cod1ActorReserveSettled() && modeCalls==5);
        } else {
            CHECK(!visits && !steps && !ends && !G_Cod1ActorReserveSettled() && modeCalls==2);
            if(control==7)CHECK(cod1ControllerAnimation.cancelled);
            if(control==8)CHECK(cod1ControllerOperation.cancelled);
            Verify(0,control==2?8:control==6?7:4,control==4?0x4000202:0x4000200);
        }
        CHECK(challenged==(control<7));
        printf("backend=%d control=%d modes=%d lerp=%d suspended=%d failure=%d settled=%d\n",
               backend,control,modeCalls,steps,cut,failed,G_Cod1ActorReserveSettled());
        g_frameSliceStage=G_FRAME_CLOSED;
        ActorReserveClear(); ActorXAnimRetire(0);
        StopProbe(gscTestSession);
    }
    printf("x86_request_bytes=%u\n",(unsigned)sizeof(GscActorAnimationRequest));
    puts("PASS R232 map animMode, LerpPosition, reserve and owner fences");
    return 0;
}

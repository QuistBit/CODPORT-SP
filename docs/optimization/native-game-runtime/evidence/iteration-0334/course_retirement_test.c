/* Actual committed-delete reader and native course selector with controlled
 * world, Session and actor-clock leaves. No live GAME producer is mocked as proof. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_bootstrap.h"
#include <stdio.h>
#include <stdlib.h>

#define CHECK(expr) do { if(!(expr)) { fprintf(stderr,"line %d %s\n",__LINE__,#expr); exit(1); } } while(0)

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_debugMove;
void QDECL G_Printf(const char *format,...){(void)format;}
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static uint32_t cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static struct {GscEntityRef owner;} cod1EntityNativeStatic[MAX_GENTITIES];
static struct {int activation;uint64_t serial;GscEntityRef owner;} cod1Actors[COD1_ACTOR_CAPACITY],cod1Sentients[COD1_SENTIENT_CAPACITY];
static struct {int selected,scripted;cod1ActorLease_t lease;} cod1FaceFrames[COD1_ACTOR_CAPACITY];
typedef struct {int active;} C1ActorClockContinuation;

static cod1ActorBootstrapSnapshot_t cod1ActorPrefix;
static int cod1ActorPrefixBusy;
typedef struct {cod1ActorDeleteReceipt_t receipt;int state,notified;} Cod1ActorDeleteRecord;
static Cod1ActorDeleteRecord cod1ActorDeletes[COD1_ACTOR_CAPACITY];
static struct {
    int programSelected,instructorStopped,instructorResolved;
    uint64_t epoch,instructorDeleteTransaction;
    GscEntityRef instructor;
} gscTestTurret;
static struct {GscMapExecutionCertificate map_certificate;} gscTestCarbineActors;

static const GscEntityRef actor={.epoch=9,.slot=MAX_CLIENTS+10,.generation=4};
static const GscEntityRef runner={.epoch=9,.slot=MAX_CLIENTS+11,.generation=2};
static GscSession *gscTestSession;
static uint64_t gscTestId=17,epoch;
static int current,resolveCalls,runnerBegin,runnerEnd,instructorSteps,expiry,sessionReady,certificateReady;
static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b){
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
#define Cod1AiRefEqual ActorRefEqual
static int Cod1AiOverlap(const void *a,size_t as,const void *b,size_t bs){
    const uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return x<=y?y-x<as:x-y<bs;
}
static int Cod1ActorPrefixPrivate(const void *p,size_t n){
    return Cod1AiOverlap(p,n,&cod1ActorPrefix,sizeof(cod1ActorPrefix))||
           Cod1AiOverlap(p,n,cod1ActorDeletes,sizeof(cod1ActorDeletes));
}
uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int AmmoCandidateOwned(const GscEntityRef *ref){(void)ref;return 0;}
int G_Cod1EntitySameAllocation(const GscEntityRef *ref){
    return ref&&ref->epoch==epoch&&ref->slot<MAX_GENTITIES&&
           g_entities[ref->slot].inuse&&cod1EntityGeneration[ref->slot]==ref->generation;
}
static int Cod1ActorPrefixHeaderCurrent(uint64_t receipt){
    return receipt==55&&receipt==cod1ActorPrefix.receipt&&cod1ActorPrefix.epoch==epoch&&
           !cod1ActorPrefix.closed&&!cod1ActorPrefix.invalid;
}
static int map_current(uint64_t receipt){return certificateReady&&Cod1ActorPrefixHeaderCurrent(receipt);}
int G_Cod1TrainingJumperDeleteCommitted(const GscEntityRef *ref,const cod1ActorLease_t *lease){(void)ref;(void)lease;return 0;}
static int GscTestTurretCurrent(void *ctx){(void)ctx;return current;}
static int GscTestResolveInstructor(void){++resolveCalls;return G_Cod1EntitySameAllocation(&gscTestTurret.instructor);}
int gsc_session_snapshot(const GscSession *session,GscSessionSnapshot *out){
    if(session!=gscTestSession||!sessionReady)return 0;
    memset(out,0,sizeof(*out));out->session_id=gscTestId;out->last_host_ms=level.time;
    out->origin_host_ms=950;out->logical_ms=level.time-950;return 1;
}
int gsc_session_r237_frame_view(const GscSession *s,uint64_t id,GscR237FrameView *out){
    if(s!=gscTestSession||id!=gscTestId)return 0;
    memset(out,0,sizeof(*out));out->frame_open=1;out->frame_generation=40;
    out->host_now_ms=level.time-950;return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t *lease){return G_Cod1EntitySameAllocation(&lease->entity);}
static int ActorClockContinuationCurrent(const C1ActorClockContinuation *c,const GscEntityRef *ref,
        int now,uint64_t frame,int(*check)(void *),void *ctx){return c->active&&ref&&now==level.time&&frame==40&&check(ctx);}
static int CourseClockBegin46(const GscEntityRef *ref,int now,uint64_t frame,int(*check)(void*),void *ctx){
    if(!ActorRefEqual(ref,&runner)||now!=level.time||frame!=40||!check(ctx))return 0;
    ++runnerBegin;return 1;
}
static int FoleyDispatchFrameSlice(const GscEntityRef *ref,int now,uint64_t frame,int(*check)(void*),void *ctx,
        int before,const cod1ActorLease_t *lease,C1ActorClockContinuation *cont,int(*expired)(void)){
    (void)cont;(void)expired;
    if(!ActorRefEqual(ref,&runner)||!ActorRefEqual(ref,&lease->entity)||now!=level.time||frame!=40||!check(ctx)||!before)return 0;
    ++runnerEnd;return 1;
}
static int FoleyPrivateSelectedBeforeVm(const GscEntityRef *ref,int now,uint64_t frame,int(*check)(void*),void *ctx,
        cod1ActorLease_t *lease,C1ActorClockContinuation *cont,int(*expired)(void)){
    (void)cont;(void)expired;
    if(!ref||!ActorRefEqual(ref,&actor)||now!=level.time||frame!=40||!check(ctx))return 0;
    ++instructorSteps;*lease=cod1ActorPrefix.rows[0].lease;
    return G_Cod1EntitySameAllocation(ref);
}

#include "retirement_receipt_actual.inc"
#include "course_cursor_actual.inc"
static int CourseClockRunner(CourseClockCursor *c,unsigned i,int now,uint64_t frame,int(*check)(void *),void *ctx){
    if(i!=1||frame!=40||now!=level.time||!check(ctx))return 0;
    c->speaking[c->count++]=cod1FaceFrames[i].lease;return 1;
}
#include "course_steps_actual.inc"
#include "course_entry_actual.inc"

static void reset(int deleted){
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));
    memset(&gscTestTurret,0,sizeof(gscTestTurret));memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));
    memset(g_entities,0,sizeof(g_entities));memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    for(unsigned i=0;i<COD1_ACTOR_CAPACITY;++i)cod1Actors[i].activation=-1;
    for(unsigned i=0;i<COD1_SENTIENT_CAPACITY;++i)cod1Sentients[i].activation=-1;
    epoch=9;level.time=2950;
    current=sessionReady=certificateReady=1;resolveCalls=runnerBegin=runnerEnd=instructorSteps=expiry=0;
    gscTestTurret.instructor=actor;gscTestTurret.instructorResolved=gscTestTurret.programSelected=1;
    gscTestTurret.epoch=epoch;
    g_entities[actor.slot].inuse=!deleted;g_entities[runner.slot].inuse=1;
    cod1EntityGeneration[actor.slot]=actor.generation;cod1EntityGeneration[runner.slot]=runner.generation;
    cod1ActorPrefix.epoch=epoch;cod1ActorPrefix.receipt=55;cod1ActorPrefix.selected=cod1ActorPrefix.runComplete=1;
    cod1ActorPrefix.placedRows=1;
    cod1ActorBootstrapRow_t *row=&cod1ActorPrefix.rows[0];
    row->entity=actor;row->lease.entity=actor;row->lease.serial=7;row->lease.kind=COD1_ACTOR_LEASE_ACTOR;row->retired=deleted;
    cod1ActorDeletes[0].receipt=(cod1ActorDeleteReceipt_t){.epoch=epoch,.receipt=55,.transaction=51,.entity=actor,.lease=row->lease};
    cod1ActorDeletes[0].notified=deleted;cod1ActorDeletes[0].state=deleted?COD1_ACTOR_DELETE_RETIRED:COD1_ACTOR_DELETE_LIVE;
    cod1FaceFrames[1].selected=cod1FaceFrames[1].scripted=1;cod1FaceFrames[1].lease.entity=runner;
    gscTestCarbineActors.map_certificate.current=map_current;gscTestCarbineActors.map_certificate.receipt=55;
}
static int expired_once(void){return ++expiry==1;}
static int entry(int resume,int(*expired)(void)){return FoleyPrivateBeforeVm(level.time,40,resume,expired);}
int main(void){
    cod1ActorDeleteReceipt_t out, untouched;
    reset(0);CHECK(entry(0,NULL)==1&&instructorSteps==1&&runnerBegin==1&&runnerEnd==1);
    reset(1);CHECK(entry(0,NULL)==1&&instructorSteps==0&&runnerBegin==1&&runnerEnd==1&&gscTestTurret.instructorDeleteTransaction==51);
    g_entities[actor.slot].inuse=1;++cod1EntityGeneration[actor.slot];++level.time;
    CHECK(entry(0,NULL)==1&&instructorSteps==0&&resolveCalls==1&&runnerEnd==2);
    reset(1);g_entities[actor.slot].inuse=1;++cod1EntityGeneration[actor.slot];CHECK(entry(0,NULL)==0&&!runnerBegin);
    reset(1);cod1ActorDeletes[0].state=COD1_ACTOR_DELETE_FAILED;CHECK(entry(0,NULL)==0&&!gscTestTurret.instructorDeleteTransaction);
    reset(1);cod1ActorDeletes[0].notified=0;CHECK(entry(0,NULL)==0&&!runnerBegin);
    reset(1);cod1ActorDeletes[0].receipt.lease.serial++;CHECK(entry(0,NULL)==0&&!runnerBegin);
    reset(1);certificateReady=0;CHECK(entry(0,NULL)==0&&!runnerBegin);
    reset(1);sessionReady=0;CHECK(entry(0,NULL)==0&&!gscTestTurret.instructorDeleteTransaction);
    reset(1);++gscTestTurret.instructor.generation;CHECK(entry(0,NULL)==0&&!runnerBegin);
    reset(1);memset(&out,0x27,sizeof(out));untouched=out;
    CHECK(!G_Cod1ActorBootstrapReadCommittedDelete(&actor,56,&out)&&!memcmp(&out,&untouched,sizeof(out)));
    reset(1);CHECK(entry(0,expired_once)==2&&!runnerBegin&&gscTestTurret.instructorDeleteTransaction==51);
    CHECK(entry(1,expired_once)==1&&instructorSteps==0&&runnerBegin==1&&runnerEnd==1);
    reset(0);CHECK(entry(0,expired_once)==2&&!runnerBegin);
    CHECK(TrainingCourseClocksBeforeVmSlice(NULL,level.time,40,GscTestTurretCurrent,NULL,1,expired_once)==0);
    puts("COURSE_RETIREMENT_RESULT cases=12 producer=controlled receipt_and_cursor=actual");
    return 0;
}

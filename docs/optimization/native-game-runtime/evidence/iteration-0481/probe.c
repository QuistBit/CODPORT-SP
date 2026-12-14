/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1MapReceiverView ProbeMapReceiverView
#define G_Cod1GscPreparedBankLive ProbeBankLive
#define G_Cod1GscPreparedBankCurrent ProbeBankCurrent
#define G_Cod1GscPreparedBankCopy ProbeBankCopy
#define G_Cod1GscFeature47 ProbeFeature
#define G_Cod1MapEntities ProbeMapEntities
int traceCore,traceBlocked;
#ifdef PRIOR
#include "old/g_cod1_entity_host.c"
#else
#include "traced/g_cod1_entity_host.c"
#endif
#include <assert.h>
#include "filesystem.inc"
qboolean ProbeMapEntities(void){return qtrue;}
static struct {uint64_t id,epoch,receipt;int prepared,cancelled,attempted,consumed;} gscTestEarlyProgram;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static GscSession *gscTestSession;
static uint64_t gscTestId;
int MapCurrent(uint64_t);
#define GscCampaignProgramCurrent MapCurrent
#ifdef PRIOR
#include "old-bridge.inc"
#else
#include "bridge.inc"
#endif
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations,accepted,invokes,injected,mode;
static int armed;
static int (*lastCurrent)(void*);
static void *lastNonce;
static int (*commandCurrent)(void*);
static void *commandNonce;
static GscActorAnimationRequest *forwarded;
static int alternate(void*p){abort();}
void map_observe(void){
    if(!armed||injected||(mode!=10&&!cod1GenericOperation.busy))return;
    ++injected;
    switch(mode){
        case 20:forwarded->scalar_bits[0]^=1;break;
        case 19:case 9:++cod1EntityGeneration[144];break;
        case 18:assert(!commandCurrent(commandNonce));break;
        case 17:case 6:level.time+=50;break;
        case 16:case 5:++cod1LocoResources.revision;break;
        case 15:case 10:case 4:++cod1Actors->serial;++cod1Sentients->serial;break;
        case 7:assert(lastCurrent&&!lastCurrent(lastNonce));break;
        case 8:++gscTestId;break;
        default:abort();
    }
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    cod1ActorBankOwner_t b={77,37,id,v.program};
    gscTestEarlyProgram.consumed=0;
    gscTestSession=s;gscTestId=id;
    gscTestEarlyProgram.id=id;gscTestEarlyProgram.epoch=77;gscTestEarlyProgram.receipt=37;
    gscTestEarlyProgram.attempted=gscTestEarlyProgram.prepared=gscVehicleFramesSelected=1;
    level.spawning=qtrue;cod1EntityActive=1;cod1EntityEpoch=77;
    assert(!cod1GenericMapOwner.program&&G_Cod1GscPreparedBankLive(&b));
    dllEntry(filesystem);opened=readsDone=closed=remaining=0;
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));
    assert(opened&&readsDone==opened&&closed==opened&&!remaining);
    assert(G_Cod1ActorPlacedMapDataCurrent(&b,v.declared)&&GscMapActorBankReport(0));
    assert(cod1LocoResources.count==263&&cod1LocoResources.leaf[273].root&&cod1LocoResources.leaf[273].body&&cod1LocoResources.leaf[273].metadata);
    level.spawning=qfalse;
    assert(!ActorGenericMapCurrent(&b)&&ActorGenericMapMatches(&b)&&!ActorGenericBuild());
    bank=b;
}
void prepared(GscSession *session,uint64_t id,GscActorCatalogView v){
    unsigned gen=3;
    cod1ActorRecord_t *a=cod1Actors;
    cod1SentientRecord_t *s=cod1Sentients;
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *o=cod1ActorXAnim;
    GscEntityRef ref={77,144,gen};
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityEpoch=ref.epoch;cod1EntityActive=1;cod1EntityGeneration[144]=gen;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    memset(a,0,sizeof *a);memset(s,0,sizeof *s);
    lease.entity=a->owner=s->owner=ref;lease.serial=a->serial=s->serial=42+gen;
    cod1ActorByEntity[144]=cod1SentientByEntity[144]=1;
    lease.kind=s->kind=COD1_ACTOR_LEASE_ACTOR;
    a->dobj.present=a->nativeDataInitialized=a->spatial.linked=1;
    a->dobj.summary.topologySerial=101;
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!r->used&&!o->tree.slots&&GscMapActorBankReport(1));
    a->alive=1;
    assert(G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLinkedAndAlive(&lease));
    validations=accepted=invokes=injected=armed=traceCore=traceBlocked=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
}
int liveActor(const GscEntityRef *q,uint64_t serial){
    cod1ActorLease_t l;
    return serial==lease.serial&&ActorGoalLease(q,&l)&&!memcmp(&l,&lease,sizeof l);
}
int validate(void *u,const GscEntityRef *r,uint64_t runtime,int now,char *why,size_t cap,int(*cur)(void*),void*p){
    GscMapExecutionCertificate m={77,MapCurrent};
    GscSessionTiming t;
    const GscActorAnimationHost *an=G_Cod1ActorComposedAnimationHost();
    assert(an->validate==ActorGenericValidate&&an->invoke==ActorImmediateInvoke);
    assert(gsc_session_timing(gscTestSession,&t)&&t.session_id==gscTestId&&t.busy&&t.state==GSC_SESSION_RUNNING);
    assert(t.logical_ms==0&&t.last_host_ms==now&&t.origin_host_ms==now&&!t.has_error);
    assert(cur&&cur(p)==1&&liveActor(r,45)&&runtime==ready.instance&&now==level.time);
    assert(!gsc_session_map_actor_catalog_view(gscTestSession,gscTestId,37,m,1).program);
    assert(!cod1GenericOperation.busy&&ActorGoalBuffers(r,sizeof(*r),NULL,0,why,cap)&&!ActorGenericPrivate(r,sizeof(*r)));
    assert(ActorGenericMapMatches(&bank)&&!cod1PlacedBankBusy&&!cod1GenericReceipt&&!cod1GenericEpoch);
    assert(G_Cod1ActorPlacedMapDataCurrent(&bank,ready.declared)&&!ActorGenericBuild()&&cur(p)==1);
    GscEntityRef copy=*r;
    cod1ActorBankOwner_t other=bank;
    assert(!an->validate(an->user,&copy,runtime,now,why,cap,cur,p));
    assert(!an->validate(an->user,r,runtime+1,now,why,cap,cur,p));
    assert(!an->validate(an->user,r,runtime,now+1,why,cap,cur,p));
    assert(!an->validate(an->user,r,runtime,now,why,cap,cur,NULL));
    ++other.program;
    assert(!G_Cod1MapReceiverView(&other,r,runtime,now,NULL,p,0,45).program);
    assert(!G_Cod1MapReceiverView(&bank,r,runtime,now,cur,p,1,45).program);
    if(lastCurrent)assert(lastNonce!=p&&!lastCurrent(lastNonce));
    lastCurrent=cur;lastNonce=p;
    armed=mode>=4&&mode<10;
    int ok=an->validate(an->user,r,runtime,now,why,cap,cur,p);
    armed=0;
    assert(ok==(mode<4||mode>=10));
    if(ok){
        assert(cur(p)==1&&liveActor(r,45));
        assert(!an->validate(an->user,r,runtime,now,why,cap,cur,p));
        ++accepted;
    }
    traceCore=traceBlocked=0;++validations;armed=mode==10;return ok;
}
int invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t cap,int(*cur)(void*),void*p){
    const GscActorAnimationHost *an=G_Cod1ActorComposedAnimationHost();
    assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(validations==1&&accepted==1&&!invokes++&&cur(p)==1);
    assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273&&q->now_ms==level.time);
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&liveActor(&q->entity,45));
    assert(!G_Cod1MapReceiverView(&bank,&q->entity,q->runtime_identity,q->now_ms,cur,p,0,45).program);
    assert(G_Cod1ActorPlacedMapDataCurrent(&bank,ready.declared)&&!ActorGenericBuild());
    assert(!ActorLocomotionReady(bank.epoch)&&!cod1GenericEpoch&&!cod1PlacedBankBusy);
    GscActorAnimationRequest copy=*q;
    forwarded=(GscActorAnimationRequest*)q;
    commandCurrent=cur;commandNonce=p;
    if(mode==12){++cod1Actors->serial;++cod1Sentients->serial;assert(cur(p)==1);}
    if(mode==13)forwarded->scalar_bits[0]^=1;
    if(mode>=11&&mode<=14)++injected;
    traceCore=traceBlocked=0;
    armed=mode>=15;
    int ok=an->invoke(an->user,mode==11?&copy:q,why,cap,mode==14?alternate:cur,p);
    armed=0;
    assert(traceCore==traceBlocked);
#ifdef PRIOR
    assert(traceCore==1);
#else
    assert(traceCore==(mode<=3));
    if(mode<=3){
        assert(!an->invoke(an->user,q,why,cap,cur,p));
        assert(!an->invoke(an->user,q,why,cap,cur,lastNonce));
        assert(traceCore==1&&traceBlocked==1);
    }
#endif
    forwarded=NULL;
    assert(!ok&&!cod1GenericActors[0].used&&!cod1ActorXAnim[0].tree.slots);
    return ok;
}
void finish(void){
    assert(!cod1GenericActors[0].used&&!cod1ActorXAnim[0].tree.slots);
    assert(!cod1GenericOperation.busy&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
    if(mode==10)assert(cod1Actors->serial==46&&!invokes);
    armed=0;
    if(lastCurrent)assert(!lastCurrent(lastNonce));
#ifndef PRIOR
    if(commandCurrent)assert(!commandCurrent(commandNonce));
#endif
    ActorGenericReset();
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}

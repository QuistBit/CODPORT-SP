/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1GscPreparedBankLive ProbeBankLive
#define G_Cod1GscPreparedBankCurrent ProbeBankCurrent
#define G_Cod1GscPreparedBankCopy ProbeBankCopy
#define G_Cod1GscFeature47 ProbeFeature
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include "filesystem.inc"
qboolean ProbeMapEntities(void){return qtrue;}
static struct {uint64_t id,epoch,receipt;int prepared,cancelled,attempted,consumed;} gscTestEarlyProgram;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static GscSession *gscTestSession;
static uint64_t gscTestId;
int MapCurrent(uint64_t);
#define GscCampaignProgramCurrent MapCurrent
#include "bridge.inc"
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations;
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
    validations=0;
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
    int ok=an->validate(an->user,r,runtime,now,why,cap,cur,p);
    assert(!ok&&cur(p)==1&&liveActor(r,45));
    ++validations;
    return ok;
}
void finish(void){
    assert(!cod1GenericActors[0].used&&!cod1ActorXAnim[0].tree.slots);
    assert(!cod1GenericOperation.busy&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
    ActorGenericReset();
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}

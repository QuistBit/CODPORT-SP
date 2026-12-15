/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1MapReceiverView ObserveView
#define G_Cod1GscPreparedActorLeaves ProbeLeaves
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
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations,accepted,invokes,injected,mode;
extern int wide,fault;
void map_observe(void){}
static unsigned as_bits(float x){unsigned bits;memcpy(&bits,&x,4);return bits;}
/* Compare a detached tree only. This is not a map capability. */
static void detached(void){
    c1XAnimTree_t t={0};c1al14State_t state={0};
    uint32_t ids[3]={ActorGenericOrdinal("look_straight"),ActorGenericOrdinal("look_left"),ActorGenericOrdinal("look_right")};
    unsigned char seen[C1GA_COUNT]={0};
    assert(C1XAnimInit(&t,cod1GenericDefinitions,&cod1GenericTopology));
    printf("ordinals %u %u %u\n",ids[0],ids[1],ids[2]);
    for(unsigned i=0;i<3;i++){
        unsigned n=ids[i];assert(n&&n<t.count);
        for(;;){
            if(seen[n])break;
            seen[n]=1;
            printf("path %u %u %u %u\n",n,t.defs[n].parent,t.defs[n].children,n?cod1GenericNames[n].flags:0);
            if(!n)break;
            n=t.defs[n].parent;
        }
    }
    for(unsigned step=0;step<6;step++){
        uint32_t nodes[3];
        for(unsigned j=0;j<3;j++)nodes[j]=ids[(step/2+j)%3];
        c1al14Result_t effect={0};int now=17050+step*50;
        assert(C1AL14_Nodes(&state,nodes,now,&effect)&&effect.count==3);
        assert(effect.state.stamp==now&&effect.state.ready&&!memcmp(effect.state.nodes,nodes,sizeof(nodes)));
        c1XAnimTxn_t tx={0};uint64_t before=t.revision;
        assert(C1XAnimStart(&tx,&t));
        for(unsigned k=0;k<3;k++){
            c1al14Command_t *cmd=effect.command+k;c1XAnimCommand_t request={0};
            assert(cmd->node==nodes[(k+1)%3]&&cmd->kind==(k==2?109:97));
            assert(cmd->blend==0&&cmd->rate==(k==2)&&cmd->weight==(k==2));
            request.target=cmd->node;request.kind=k==2?C1XANIM_SET:C1XANIM_CLEAR;
            request.weight=cmd->weight;request.blend=cmd->blend;request.rate=cmd->rate;
            assert(C1XAnimCommandStage(&tx,&request,cod1LocoResources.metadata)&&t.revision==before);
        }
        assert(C1XAnimCommit(&tx));
        state=effect.state;
        for(unsigned n=0;n<C1GA_COUNT;n++){
            const c1XAnimRow_t*row=C1XAnimGet(&t,n);
            if(!row)continue;
            const c1atl14Node_t*c=&row->server;
            printf("sample %u %u %u %u %u %u %u %u %u %u\n",step,n,as_bits(c->phase),as_bits(c->oldPhase),
                c->cycle,c->oldCycle,as_bits(c->remaining),as_bits(c->goalWeight),as_bits(c->currentWeight),as_bits(c->rate));
        }
    }
    C1XAnimDestroy(&t);
}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    GscEntityRef e={77,144,3};
    assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&lease.serial==45&&!lease.actorIndex);
    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);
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
    load_test(&b);
    assert(opened&&readsDone==opened&&closed==opened&&!remaining);
    assert(G_Cod1ActorPlacedMapDataCurrent(&b,v.declared)&&GscMapActorBankReport(0));
    assert(cod1LocoResources.count>0&&cod1LocoResources.leaf[273].root&&cod1LocoResources.leaf[273].body&&cod1LocoResources.leaf[273].metadata);
    level.spawning=qfalse;
    assert(!ActorGenericMapCurrent(&b)&&ActorGenericMapMatches(&b)&&!ActorGenericBuild());
    bank=b;
}
int liveActor(const GscEntityRef *q,uint64_t serial){
    cod1ActorLease_t l;
    return serial==lease.serial&&ActorGoalLease(q,&l)&&!memcmp(&l,&lease,sizeof l);
}
void prepared(GscSession*session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&GscMapActorBankReport(1));
    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));
    assert(cod1Actors->alive&&cod1Actors->nativeDataInitialized&&!cod1Actors->dobj.present);
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    validations=accepted=invokes=injected=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    assert(!cod1GenericMapPeer&&!cod1TurretAnimationReceipt);
    if(!fault&&!wide)detached();
}
int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){abort();}
int invoke(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*cur)(void*),void*p){abort();}
static int check(void*u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    assert(liveActor(r,45)&&id==ready.instance&&now==level.time&&cur(p)==1);
    const GscActorLookHost *h=G_Cod1ActorLookHost();
    assert(h->validate==ActorLookValidate&&h->invoke==ActorLookInvoke);
    ++validations;
    int ok=h->validate(h->user,r,id,now,e,n,cur,p);
    assert(!ok&&n&&strstr(e,"E0569 v slot=144.3 row=0"));
    assert(cur(p)==1&&liveActor(r,45));
    return ok;
}
static int apply(void*u,const GscActorLookRequest*q,GscActorLookReply*out,char*e,size_t n,int(*cur)(void*),void*p){abort();}
const GscActorLookHost *probeLook(void){
    static const GscActorLookHost h={NULL,check,apply};
    return &h;
}
void finish(void){
    assert(!cod1ActorXAnim[0].tree.live&&!cod1GenericActors[0].used&&!cod1ActorLookClocks[0].lease);
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}

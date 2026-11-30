/* The tested mutation dispatcher is extracted unchanged from GAME by the
 * runner. Asset and actor admission use a tiny real ATR topology; each test
 * explicitly sets the surrounding owner and provider conditions. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_xanim_commands.h"
#include "cod1_actor_generic_flagged14.h"
#include "../../src/game/cod1_gsc/gsc_fixture.h"

enum { C1GA_COUNT=4, COD1_ACTOR_CAPACITY=1 };
typedef struct {unsigned actorIndex, generation;} cod1ActorLease_t;
typedef struct {
    c1afl14State_t flags[C1GA_COUNT]; unsigned nameCount;
    uint64_t generation[C1GA_COUNT],pending[C1GA_COUNT],serial,ownerIdentity;
    int32_t pendingTick[C1GA_COUNT];
} C1GANotifyState;
typedef struct {unsigned ordinal; char text[64];} C1GANameEntry;
typedef struct {
    int used; cod1ActorLease_t lease; uint64_t revision;
    c1atl14Node_t *nodes; C1GANotifyState *notify; C1GANameEntry *names;
} C1GARecord;
static C1GARecord cod1GenericActors[1];
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT]={{0,1,0},{0,2,5},{1,0,0},{1,0,0}};
static c1agf14Topology_t cod1GenericTopology;
static uint64_t cod1EntityEpoch=7;
static struct {uint64_t revision; const c1anm14Metadata_t *metadata[C1GA_COUNT];} cod1LocoResources;
static struct {struct {int mounted;}turretMount;} cod1Actors[1];
static int ActorOverlap(const void*,size_t,const void*,size_t);
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
#include "../../src/game/gsc_host/g_cod1_actor_notify_names.inc"
static int ActorOverlap(const void*a,size_t an,const void*b,size_t bn) {
    if(!a || !b || !an || !bn)return 0;
    return (uintptr_t)a<=(uintptr_t)b ? (uintptr_t)b-(uintptr_t)a<an : (uintptr_t)a-(uintptr_t)b<bn;
}
static void G_Error(const char *text) { fprintf(stderr,"%s\n",text); exit(1); }
#include "../../src/game/gsc_host/g_cod1_actor_xanim.inc"
static struct {
    C1ActorXAnimCommand *command,*commandGuard;
    void *stage,*notifyStage,*nameStage;size_t bytes,notifyBytes,nameBytes;
} cod1GenericOperation;
static C1GARecord actorClonePool[2];
static unsigned cod1GenericMGMap,cod1GenericUnmountedBank,cod1GenericLookBusy,cod1GenericLookRevision;
static unsigned cod1GenericLookEpoch,cod1GenericSourceOrder,cod1GenericNames[C1GA_COUNT];
static unsigned cod1GenericEpoch,cod1GenericReceipt,cod1GenericNotifyIdentity;
static struct {uintptr_t lo,hi;}cod1GenericClipExtent;
static int unrelatedPrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
#define ActorLocomotionPrivate unrelatedPrivate
#define ActorFacePrivate unrelatedPrivate
#define ActorGoalPrivate unrelatedPrivate
#define ActorGenericClipRanges(p,n,unused) unrelatedPrivate(p,n)
#include "game-private-ranges.inc"
typedef int gentity_t;
enum {MAX_CLIENTS=4,MAX_GENTITIES=32,GT_SINGLE_PLAYER=2};
static int cod1EntityReady=1,cod1EntityActive=1;
static struct {int spawning,num_entities;}level={0,8};
static struct {int integer;}g_gametype={GT_SINGLE_PLAYER};
#define EntityCollectionOverlap ActorOverlap
static int G_Cod1MapEntities(void){return 1;}
static int EntityValidate(void *ctx,const GscEntityRef *ref){(void)ctx;(void)ref;return 0;}
static void EntityError(char *out,size_t cap,const char *text){if(out&&cap)snprintf(out,cap,"%s",text);}
#include "game-stale-predicate.inc"
static int resourceAvailable=1;
static c1ar14Root_t clipRoot;
static int ActorOrdinaryClockOwner(const C1GARecord *r){return r==cod1GenericActors;}
static int ActorJumperTreeLeaf(const C1GARecord *r,unsigned i){(void)r;(void)i;return 0;}
static const c1ar14Root_t*ActorLocomotionRoot(unsigned n){return resourceAvailable&&n>=2?&clipRoot:NULL;}
static int ActorLocomotionReady(uint64_t epoch) {return epoch==cod1EntityEpoch;}
static int ActorScriptedClockSelected(unsigned index) {return !index;}
static int ActorGenericBinding(const GscAnimationLengthRequest *a,uint64_t runtime) {
    return a->runtime_identity==runtime && a->ordinal<C1GA_COUNT;
}
static int ActorGenericNamedPending(const C1GARecord *r) {
    unsigned i;for(i=0;i<C1GA_COUNT;i++) if(r->notify->pending[i]) return 1;return 0;
}
static int ActorLocomotionClosure(const C1GARecord *r) {
    return resourceAvailable && C1AGT14_Valid(cod1GenericDefinitions,r->nodes,C1GA_COUNT);
}
#include "game-locomotion-command.inc"

static void check(int ok,const char *expr,int line) {
    if(!ok) {fprintf(stderr,"host line %d: %s\n",line,expr);exit(1);}
}
#define CHECK(x) check(!!(x),#x,__LINE__)

static int callbackProbe(void *ctx) {
    C1ActorXAnimCommand *command=ctx; c1XAnimTxn_t *tx=&command->tx;
    GscEntityRef expired={0}; const GscEntityPredicateHost *host=G_Cod1EntityPredicateHost();
    int external=123; int *destinations[3];unsigned i;
    CHECK(host->isalive(NULL,&expired,&external,NULL,0)==1 && external==0);
    CHECK(!cod1GenericOperation.command && cod1GenericOperation.commandGuard==command);
    destinations[0]=&command->direct;
    destinations[1]=(int*)(void*)&tx->changes[0].row.server.rate;
    destinations[2]=(int*)(void*)&tx->table[2*tx->capacity-2];
    for(i=0;i<3;i++){
        unsigned char before[4]; memcpy(before,destinations[i],4);
        CHECK(!host->isalive(NULL,&expired,destinations[i],NULL,0));
        CHECK(!host->issentient(NULL,NULL,&external,(char*)destinations[i],4));
        CHECK(!memcmp(before,destinations[i],4));
    }
    return 1;
}

static c1atl14Node_t clocks[2][C1GA_COUNT];
static C1GANotifyState receipts[2];
static C1GANameEntry names[2][C1GA_COUNT];
static c1anm14Metadata_t clip;

static void init(void) {
    C1GARecord *r=cod1GenericActors; unsigned i,order[]={0,1,2,3};
    CHECK(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    clip.magic=C1ANM14_MAGIC;clip.count=1;clip.frequency=1;clip.notes[0].token=1;
    clip.notes[0].phase=1;strcpy(clip.payload[0],"end");
    cod1LocoResources.metadata[2]=cod1LocoResources.metadata[3]=&clip;
    clipRoot.flags=1;cod1LocoResources.revision=9;
    r->nodes=clocks[0];r->notify=receipts;r->names=names[0];r->used=1;r->revision=12;r->lease.generation=9;
    r->notify->ownerIdentity=33;
    for(i=0;i<C1GA_COUNT;i++){r->nodes[i].rate=1;r->notify->flags[i].cursor=-1;}
    r->nodes[0].currentWeight=r->nodes[0].goalWeight=1;
    cod1NativeAnimEnabled=1;
}

static int direct;
static int invoke(unsigned target,unsigned method,const char *name,int stale) {
    C1GARecord *live=cod1GenericActors, stage=*live;
    C1ActorXAnimCommand command={0};
    GscActorAnimationRequest q={0};float scalar[]={1,.125f,1};
    int ok;
    stage.nodes=clocks[1]; stage.notify=receipts+1;stage.names=names[1];
    memcpy(stage.nodes,live->nodes,sizeof(clocks[0]));*stage.notify=*live->notify;
    memcpy(stage.names,live->names,sizeof(names[0]));
    q.method=method;q.runtime_identity=3;
    q.animation[0].runtime_identity=q.animation[1].runtime_identity=3;
    q.animation[0].ordinal=target;q.animation[1].ordinal=0;
    memcpy(q.scalar_bits,scalar,12);strcpy(q.notify,name);
    if(direct) {
        C1GARecord *old=live;const GscActorAnimationRequest *user=&q;
        int mutationOk;int (*mutate)(C1GARecord*,const GscActorAnimationRequest*)=ActorLocomotionMutate;
#include "game-direct-command-call.inc"
        ok=mutationOk;
    }else{
        command.stage=&stage;command.source=live;
        cod1GenericOperation.command=cod1GenericOperation.commandGuard=&command;
        ok=ActorLocomotionMutate(&stage,&q);cod1GenericOperation.command=NULL;
    }
    if(direct){
        int (*current)(void*)=callbackProbe;
        CHECK(!memcmp(stage.nodes,live->nodes,sizeof(clocks[0])));
        CHECK(!memcmp(stage.notify,live->notify,sizeof(*stage.notify)));
        CHECK(!memcmp(stage.names,live->names,sizeof(names[0])));
        if(ok){
            CHECK(current(&command));
            /* Exercise identical output endpoints after the real journal
             * allocator migrates the two inline ranges to separate heaps. */
            CHECK(C1XAnimGrowChanges(&command.tx));
            CHECK(command.tx.changes!=command.tx.local && command.tx.table!=command.tx.localTable);
            CHECK(current(&command));
        }
    }
    if(ok) {
        if(stale==1)live->revision++;
        if(stale==2)ActorXAnimRetire(0);
        ok=direct?(ActorLocomotionCommandClosure(live,&command)&&ActorXAnimPublishCommand(&command)):ActorXAnimCommitCommand(&command);
    }
    if(ok && !direct) {
        ++live->revision; memcpy(live->nodes,stage.nodes,sizeof(clocks[0]));
        *live->notify=*stage.notify;memcpy(live->names,stage.names,sizeof(names[0]));
        CHECK(cod1ActorXAnim[0].importedRevision==live->revision);
    }
#include "game-direct-command-release.inc"
    CHECK(!cod1GenericOperation.commandGuard && !cod1GenericOperation.command);
    return ok;
}

static void check_dispatch(void) {
    C1GARecord *r=cod1GenericActors; const c1XAnimRow_t *row; uint64_t rev,serial;
    init(); CHECK(invoke(2,GSC_ACTOR_ANIMATION_FLAGGED_ALL,"animdone",0));
    row=C1XAnimGet(&cod1ActorXAnim[0].tree,2);CHECK(row && row->flag.token==3);
    CHECK(row->registrationGeneration==1 && !strcmp(ActorGenericName(r,2),"animdone"));
    CHECK(invoke(2,GSC_ACTOR_ANIMATION_FLAGGED_ALL,"again",0));
    CHECK(C1XAnimGet(&cod1ActorXAnim[0].tree,2)->registrationGeneration==2);
    CHECK(invoke(3,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,"other",0));
    CHECK(!C1XAnimGet(&cod1ActorXAnim[0].tree,2)->registrationGeneration);
    CHECK(!*ActorGenericName(r,2) && !strcmp(ActorGenericName(r,3),"other"));
    serial=r->notify->serial;rev=cod1ActorXAnim[0].tree.revision;
    resourceAvailable=0;
    CHECK(!invoke(2,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,"lost",0));resourceAvailable=1;
    CHECK(r->notify->serial==serial && cod1ActorXAnim[0].tree.revision==rev);
    CHECK(!invoke(2,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,"stale",1));
    CHECK(r->notify->serial==serial && cod1ActorXAnim[0].tree.revision==rev);
    CHECK(invoke(3,GSC_ACTOR_ANIMATION_CLEAR,"",0));
    CHECK(!*ActorGenericName(r,3) && !C1XAnimGet(&cod1ActorXAnim[0].tree,3)->registrationGeneration);
    CHECK(!invoke(2,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,"retired",2));
    CHECK(!cod1ActorXAnim[0].tree.slots && r->notify->serial==serial);
}

int main(void) {
    check_dispatch();direct=1;
    memset(clocks,0,sizeof(clocks));memset(receipts,0,sizeof(receipts));memset(names,0,sizeof(names));
    memset(cod1GenericActors,0,sizeof(cod1GenericActors));check_dispatch();
    puts("GAME GSC staged and direct dispatch: same names, generation, cancellation and resource/revision/lifetime rejection; live read view unchanged until publish");
    return 0;
}

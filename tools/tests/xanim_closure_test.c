/* Use the real native owner import, traversal and both GAME predicates.
 * Stable provider answers isolate row coverage from resource installation.
 * Ordinals 2/3 are faces, 9 is a look leaf, 31 is an unrelated active leaf. */
#include <assert.h>
#include <stdio.h>
#include "cod1_xanim_instance.h"

enum {C1GA_COUNT=2078,COD1_ACTOR_CAPACITY=1};
typedef struct {unsigned generation, actorIndex;struct {unsigned slot;} entity;} cod1ActorLease_t;
typedef struct {unsigned ordinal;char text[64];} TestName;
typedef struct {unsigned nameCount;int pendingTick[C1GA_COUNT];uint64_t ownerIdentity,pending[C1GA_COUNT],generation[C1GA_COUNT];c1afl14State_t flags[C1GA_COUNT];} Notify;
typedef struct {int used;cod1ActorLease_t lease;uint64_t revision;c1atl14Node_t *nodes;Notify *notify;TestName *names;} C1GARecord;
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
static c1agf14Topology_t cod1GenericTopology;
static C1GARecord cod1GenericActors[1];
static c1atl14Node_t clocks[C1GA_COUNT];
static Notify receipts;
static TestName names[C1GA_COUNT];
static const uint64_t cod1EntityEpoch=1;
static struct {struct {int mounted;} turretMount;struct {int assigned;} goal;struct {int active;} motion;
               struct {int resumed4,selectionSerial;} scriptedController;} cod1Actors[1];
typedef struct {unsigned count;} TestMetadata;
static TestMetadata metadata={2};
static struct {const TestMetadata *metadata[C1GA_COUNT];unsigned char clockClass[C1GA_COUNT];} cod1LocoResources;
static struct {const char *name;} cod1GenericNames[C1GA_COUNT];
static const char *tokenName="animscript faceanim";
static int denseChecks,ready=1,scripted=1,loco=1,jumper=0,standing=0;

static int ActorOverlap(const void *a,size_t na,const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return x<=y?y-x<na:x-y<nb;
}
#include "instance_owner.inc"
#include "cod1_actor_look_tree14_defs.h"
#include "game_pose_projection.inc"
static int ActorLocomotionReady(uint64_t epoch){return ready && epoch==cod1EntityEpoch;}
static int ActorScriptedClockSelected(unsigned index){return !index && scripted;}
static int ActorFaceTreeValid(const c1atl14Node_t *n){++denseChecks;return C1AGT14_ValidScalar(cod1GenericDefinitions,n,C1GA_COUNT);}
static int ActorLocomotionFourInactive(const C1GARecord *r,unsigned i){(void)r;(void)i;return 0;}
static int ActorJumperTreeLeaf(const C1GARecord *r,unsigned i){(void)r;return jumper && i==892;}
static const char *ActorGenericName(const C1GARecord *r,unsigned i){(void)r;(void)i;return tokenName;}
static int ActorGeneralClockActiveView(const C1GARecord *r,const C1ActorXAnimView *v){(void)v;return r && loco;}
static int ActorFaceReady(uint64_t epoch){return ActorLocomotionReady(epoch);}
/* Exercise actual GAME classification independently of the closure's controlled
 * choice of normal locomotion versus facial domain. */
static int ActorOrdinaryClockOwner(const C1GARecord *r){(void)r;return 0;}
static int ActorLocomotionActive(const C1GARecord *r){(void)r;return 0;}
#define ActorGeneralClockActiveView TestedGeneralClockActiveView
#include "game_classification.inc"
#undef ActorGeneralClockActiveView
#include "named_active.inc"
static int ActorStandingBody(const C1GARecord *r){(void)r;return standing;}
static int Never(const C1GARecord *r){(void)r;return 0;}
#define MoodyStopped Never
#define MoodyNamedIdle Never
#define MoodyQueuedIdle Never
#define MoodyIdleTree Never
#define FoleyNormalIdleOwner Never
#define ActorRunnerFaceOwner Never
#define ActorFaceFourDormant ActorLocomotionFourInactive
static int ActorScriptedIndex(unsigned i){return i==31?7:-1;}
static int ActorFaceLeafIndex(unsigned i){return i==2?2:i==3?3:-1;}
static int C1AL14_Index(const char *s){return s && !strcmp(s,"look")?0:-1;}
static int ActorGenericShuffleIndex(const char *s){(void)s;return -1;}
#define ActorScriptedReady ActorFaceReady
#define TrainingJumperAllocation(e) (jumper)
#define ActorHasNormalRecord(i) (0)
#define C1ASB14_Standing(i) ((i)==31)
#define C1ASB14_Body(i) ((i)==7)
#include "game_closures.inc"

static C1GARecord *live=cod1GenericActors;
static unsigned comparisons;
static void Setup(void) {
    unsigned i,order[C1GA_COUNT];
    for(i=0;i<C1GA_COUNT;i++){
        order[i]=C1GA_COUNT-1-i;
        if(i){unsigned p=(i==2||i==3||i==9)?1:0;cod1GenericDefinitions[i].parent=p;++cod1GenericDefinitions[p].children;}
        cod1LocoResources.metadata[i]=&metadata;cod1LocoResources.clockClass[i]=ActorLocoClockClass(i);clocks[i].rate=1;
        receipts.flags[i].cursor=-1;cod1GenericNames[i].name=i==9?"look":"other";
    }
    assert(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    live->nodes=clocks;live->notify=&receipts;live->names=names;live->used=1;live->revision=5;
    live->lease.generation=6;receipts.ownerIdentity=7;cod1NativeAnimEnabled=1;
}

static C1ActorXAnim *Import(void) {
    C1ActorXAnim *owner;
    ++live->revision;owner=ActorXAnimAcquire(live);assert(owner);return owner;
}

static void Compare(int expected,int trustworthy) {
    C1ActorXAnimView v;
    assert(ActorXAnimClosureView(live,NULL,&v)==trustworthy);
    assert(ActorFaceFrameClosureInner(live)==expected);
    assert(ActorFaceFrameClosureNative(live,NULL)==expected);
    if(loco){assert(ActorLocomotionClosureView(live,NULL)==expected);assert(ActorLocomotionClosure(live)==expected);}
    ++comparisons;
}

static void Token(unsigned i,unsigned id) {
    receipts.flags[i].token=(uint16_t)id;
    receipts.generation[i]=id?1:0;
}

static void Admission(void) {
    C1ActorXAnimView view;
    C1GARecord clone;
    unsigned i,count=0;
    static const unsigned expected[]={0,31,1,2};
    Import();Compare(1,1);
    assert(ActorXAnimClosureView(live,NULL,&view)&&ActorXAnimClosureFirst(&view)==C1XANIM_NONE);
    clocks[2].goalWeight=1;clocks[31].currentWeight=1;Import();Compare(1,1);
    assert(ActorXAnimClosureView(live,NULL,&view));
    for(i=ActorXAnimClosureFirst(&view);i<C1GA_COUNT;i=ActorXAnimClosureNext(&view,i))
        assert(count<4 && i==expected[count++]);
    assert(count==4);
    denseChecks=0;
    for(i=0;i<3;i++)assert(ActorFaceFrameClosureNative(live,NULL) && ActorLocomotionClosure(live));
    assert(!denseChecks);
    clone=*live;
    assert(!ActorXAnimClosureView(&clone,NULL,&view) && ActorLocomotionClosure(&clone) && denseChecks==1);
    ++live->revision;Compare(1,0);Import();Compare(1,1);
    cod1Actors[0].turretMount.mounted=1;Compare(0,1);cod1Actors[0].turretMount.mounted=0;
    ready=0;Compare(0,1);ready=1;
    cod1LocoResources.metadata[2]=NULL;Compare(0,1);cod1LocoResources.metadata[2]=&metadata;
    receipts.pending[350]=19;Import();Compare(0,0);
    receipts.pending[350]=0;clocks[356].oldPhase=2;Import();Compare(0,0);
    clocks[356].oldPhase=0;Import();Compare(1,1);
    Token(1,2);receipts.flags[1].descendant=2;Import();Compare(1,1);
    receipts.flags[1].descendant=31;Import();Compare(0,1);
    receipts.flags[1].descendant=2;receipts.flags[1].cursor=2;Import();Compare(0,1);
    receipts.flags[1].cursor=1;Import();Compare(1,1);
    tokenName="";Compare(0,1);tokenName="animscript faceanim";
    receipts.generation[1]=0;Import();Compare(0,1);
    Token(1,0);receipts.flags[1].cursor=-1;clocks[892].goalWeight=.5f;Import();Compare(0,1);
    jumper=1;Compare(1,1);jumper=0;clocks[892].goalWeight=0;Import();Compare(1,1);
}

static void Face(void) {
    loco=0;standing=1;
    Token(2,3);Import();Compare(1,1);
    Token(31,32);Import();Compare(1,1);
    standing=0;Compare(0,1);standing=1;
    Token(3,4);Import();Compare(0,1);Token(3,0);
    clocks[9].goalWeight=.25f;clocks[9].phase=.5f;Import();Compare(0,1);
    clocks[9].phase=0;Import();Compare(1,1);
    clocks[1].rate=.75f;Import();Compare(0,1);
    clocks[1].rate=1;Token(2,0);Token(31,0);clocks[31].currentWeight=0;Import();
    scripted=0;Compare(1,1);scripted=1;loco=1;
}

static void Classify(void) {
    static const unsigned ordinals[]={10,13,16,40,65,75,84,120,137,226,230,255,280,319,892,1619,1902};
    unsigned i,kind,mode,before,compared=0;
    C1ActorXAnimView view;
    ActorXAnimRetire(0);
    memset(clocks,0,sizeof(clocks));memset(&receipts,0,sizeof(receipts));
    receipts.ownerIdentity=42;
    for(i=0;i<C1GA_COUNT;i++){clocks[i].rate=1;receipts.flags[i].cursor=-1;}
    for(i=0;i<sizeof(ordinals)/sizeof(*ordinals);i++){
        unsigned n=ordinals[i];
        for(kind=0;kind<3;kind++){
            clocks[n].currentWeight=kind==0 ? 1.f : 0;
            clocks[n].goalWeight=kind==1 ? .2f : 0;
            Token(n,kind==2 ? n+1 : 0);
            Import();assert(ActorXAnimClosureView(live,NULL,&view));
            assert(ActorGenericNamedActive(live)==(kind==2));
            assert(!ActorGenericNamedPending(live));
            assert(ActorXAnimNextWeightedLeaf(live,&view,C1XANIM_NONE)==
                   ActorXAnimNextWeightedLeaf(live,NULL,C1XANIM_NONE));
            for(mode=0;mode<4;mode++){
                ready=mode!=1;scripted=mode!=2;cod1Actors[0].turretMount.mounted=mode==3;
                before=TestedGeneralClockActiveView(live,NULL);
                assert(before==(unsigned)TestedGeneralClockActiveView(live,&view));++compared;
            }
            ready=scripted=1;cod1Actors[0].turretMount.mounted=0;
        }
        Token(n,0);clocks[n].currentWeight=clocks[n].goalWeight=0;
    }
    receipts.pending[124]=7;Import();assert(ActorGenericNamedPending(live));
    receipts.pending[124]=0;Import();
    /* The live dense cells already contain the clock proposal in the
     * callback-free postcondition window. Selection must use this transaction
     * as well, since its server weights are still unpublished. */
    {
        c1XAnimTxn_t tx;
        c1XAnimRow_t *row;
        c1atl14Node_t beforeClock=clocks[319];
        C1ActorXAnimView proposal;
        C1ActorXAnim *owner=ActorXAnimAcquire(live);
        assert(owner && C1XAnimStart(&tx,&owner->tree));
        row=C1XAnimEnsure(&tx,319,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(row);
        row->server.goalWeight=1;clocks[319]=row->server;
        assert(ActorXAnimClosureView(live,&tx,&proposal) && ActorXAnimClosureView(live,NULL,&view));
        assert(TestedGeneralClockActiveView(live,NULL) && TestedGeneralClockActiveView(live,&proposal));
        assert(!TestedGeneralClockActiveView(live,&view));
        clocks[319]=beforeClock;C1XAnimDiscard(&tx);
    }
    printf("GAME activity: %u dense/native pairs, named and weighted leaf queries passed\n",compared);
}
static void Transaction(void) {
    C1ActorXAnimView v;
    c1XAnimTxn_t tx,stale;
    c1XAnimRow_t *row;
    C1ActorXAnim *owner=Import();
    assert(!C1XAnimGet(&owner->tree,450));
    assert(C1XAnimStart(&tx,&owner->tree) && C1XAnimStart(&stale,&owner->tree));
    row=C1XAnimEnsure(&tx,450,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(row);
    row->server.goalWeight=.75f;clocks[450]=row->server;
    cod1LocoResources.metadata[450]=NULL;
    assert(!ActorFaceFrameClosureInner(live));
    assert(!ActorFaceFrameClosureNative(live,&tx));
    cod1LocoResources.metadata[450]=&metadata;
    assert(ActorFaceFrameClosureInner(live) && ActorFaceFrameClosureNative(live,&tx));
    assert(C1XAnimCommit(&tx));
    assert(!ActorXAnimClosureView(live,&stale,&v));
    C1XAnimDiscard(&stale);
    assert(ActorXAnimClosureView(live,NULL,&v));
    cod1NativeAnimEnabled=0;assert(!ActorXAnimClosureView(live,NULL,&v));
    cod1NativeAnimEnabled=1;++receipts.ownerIdentity;
    assert(!ActorXAnimClosureView(live,NULL,&v));
    Import();assert(ActorXAnimClosureView(live,NULL,&v));
    ++live->lease.generation;assert(!ActorXAnimClosureView(live,NULL,&v));
}

/* Compare the projected 98 weights and every unsupported live leaf with
 * the former dense GAME loop, including repeated turret overwrites. */
static void ProjectWeights(void) {
    static const float steps[]={0,.001f,.05f,.25f};
    const uint32_t minusZero=0x80000000u;
    unsigned trial,step,i,j;
    memset(&receipts,0,sizeof(receipts));
    receipts.ownerIdentity=21;
    for(trial=0;trial<20;trial++){
        C1ActorXAnimView view;
        memset(clocks,0,sizeof(clocks));
        for(i=0;i<C1GA_COUNT;i++){
            unsigned seed=i*17+trial*23;
            clocks[i].rate=1;
            if(seed%47==0 || (i>=1609 && i<=1613)){
                clocks[i].currentWeight=seed%4*.25f;
                clocks[i].goalWeight=seed%3*.375f;
                clocks[i].remaining=seed%7*.035f;
            }
        }
        if(!trial)memcpy(&clocks[2077].goalWeight,&minusZero,sizeof(minusZero));
        Import();
        assert(ActorXAnimClosureView(live,NULL,&view));
        for(step=0;step<sizeof(steps)/sizeof(*steps);step++){
            float expected[98],actual[98];
            unsigned char leaves[C1GA_COUNT];
            unsigned col=0,count=0;
            C1ActorSampleCoverage covered={0};
            for(i=0;i<C1GA_COUNT;i++){
                c1atl14Node_t clock=clocks[i];
                assert(C1ATL14_AdvanceWeight(&clock,steps[step]));
                leaves[i]=!cod1GenericDefinitions[i].children && (clock.currentWeight||clock.goalWeight);
                if(col<C1ALT14_NODES && c1alt14Definitions[col].ordinal==i)expected[col++]=clock.currentWeight;
            }
            assert(col==C1ALT14_NODES && ActorSampleGenericWeights(live,&view,steps[step],actual,&covered));
            assert(!memcmp(actual,expected,sizeof(actual)));
            /* Covered leaves are removed by GAME after the two MG banks.
             * Overwrite some unrelated and representable ordinals twice. */
            for(j=0;j<50;j++){
                unsigned ordinal=(j%25)*43+1,active=(j+trial)%4!=0;
                if(j%5==0)ordinal=1610+j%4;
                ActorSampleSetLeaf(&covered,ordinal,active);
                leaves[ordinal]=(unsigned char)active;
            }
            for(j=0;j<C1ALT14_NODES;j++){
                unsigned ordinal=c1alt14Definitions[j].ordinal;
                assert(ActorSampleColumn(ordinal)==(int)j);
                if(c1alt14Definitions[j].leaf<0)continue;
                leaves[ordinal]=0;ActorSampleSetLeaf(&covered,ordinal,0);
            }
            for(i=0;i<C1GA_COUNT;i++){
                assert(!!(covered.leaves[i/32]&((uint32_t)1<<(i%32)))==!!leaves[i]);
                count+=!!leaves[i];
            }
            assert(count==covered.count);
        }
    }
    printf("GAME MG/Look projection: 80 dense/native pairs, 7840 bit-exact weights and all leaf masks passed\n");
}

int main(void) {
    Setup();Admission();Face();Classify();Transaction();ActorXAnimRetire(0);ProjectWeights();ActorXAnimRetire(0);
    printf("GAME XAnim closure: %u dense/native result pairs, live/foreign/stale views, proposed rows and cold import fences passed\n",comparisons);
    return 0;
}

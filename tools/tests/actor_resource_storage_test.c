/* Real GAME storage predicates/layouts, real v14 decoder, real body packing,
 * clone allocation and selected Generic/Bank reset functions. Synthetic clips
 * do not certify original catalog admission. Other nested storage predicates
 * are range fixtures; this is address classification, never input probing. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "../../src/game/bg_cod1_turret_resources.h"
#include "resource_storage_layout.inc"

enum { RF_UNMOUNTED,RF_IMMEDIATE,RF_COMMAND,RF_LOCOMOTION,RF_FACE,RF_LOOK,
    RF_TAG,RF_SHOT,RF_PUBLISHER,RF_MOUNTED,RF_FIT,RF_ANIMATION,RF_MOUNT,RF_COUNT };
typedef struct { const void *p; size_t n; } ResourceRange;
static ResourceRange resourceLeaves[RF_COUNT];
static unsigned resourceObserve=1,resourceCases,resourceGenericScans,resourceBankScans,resourceTrace[64],resourceTraceLength;
typedef struct { uint64_t overlap,inputBytes,ownerBytes,clipRange,bodyRanges,bankData,bankPrivate,
    genericRanges,genericPrivate,turretPrivate,xanim,names,leaves; } ResourceCounters;
static ResourceCounters resourceCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define RESOURCECOUNT(field,amount) ((void)0)
#else
#define RESOURCECOUNT(field,amount) (resourceCounts.field+=(uint64_t)(amount))
#endif
static int ResourceLeaf(unsigned which,const void *p,size_t n) {
    RESOURCECOUNT(leaves,1);
    if(resourceObserve){CHECK(resourceTraceLength<64);resourceTrace[resourceTraceLength++]=which;}
    return ActorOverlap(p,n,resourceLeaves[which].p,resourceLeaves[which].n);
}
#define RESOURCE_LEAF(name,id) static int name(const void *p,size_t n){return ResourceLeaf(id,p,n);}
RESOURCE_LEAF(ActorUnmountedTagPrivate,RF_UNMOUNTED)
RESOURCE_LEAF(ActorImmediatePrivate,RF_IMMEDIATE)
RESOURCE_LEAF(ActorLocomotionPrivate,RF_LOCOMOTION)
RESOURCE_LEAF(ActorFacePrivate,RF_FACE)
RESOURCE_LEAF(ActorLookPrivate,RF_LOOK)
RESOURCE_LEAF(TurretActorTagPrivate,RF_TAG)
RESOURCE_LEAF(TurretShotPrivate,RF_SHOT)
RESOURCE_LEAF(TurretActorPublisherPrivate,RF_PUBLISHER)
RESOURCE_LEAF(TurretMountedPrivate,RF_MOUNTED)
RESOURCE_LEAF(TurretFitPrivate,RF_FIT)
RESOURCE_LEAF(TurretAnimationPrivate,RF_ANIMATION)
RESOURCE_LEAF(TurretMountPrivate,RF_MOUNT)
static int ActorXAnimCommandPrivate(const struct C1ActorXAnimCommand *edit,const void *p,size_t n){(void)edit;return ResourceLeaf(RF_COMMAND,p,n);}
#undef RESOURCE_LEAF
static const GscTurretHost resourceHost={0};
const GscTurretHost *G_Cod1TurretControlHost(void){return &resourceHost;}
static void ActorSharedDObjReset(void){}
static void ActorLocomotionReset(void){}
static void ActorFaceReset(void){}
static int ResourceOverlap(const void *p,size_t n,const void *owner,size_t bytes){
    RESOURCECOUNT(overlap,1);RESOURCECOUNT(inputBytes,n);RESOURCECOUNT(ownerBytes,bytes);
    return ActorOverlap(p,n,owner,bytes);
}
#define ActorOverlap ResourceOverlap
#define TurretClipRange ProductionClipRange
#include "resource_storage_clip_range.inc"
#undef TurretClipRange
static int TurretClipRange(const void *p,size_t n,const void *owner,size_t bytes,TurretClipExtent *build){RESOURCECOUNT(clipRange,1);return ProductionClipRange(p,n,owner,bytes,build);}
#define TurretBodyRanges ProductionBodyRanges
#include "resource_storage_body_ranges.inc"
#undef TurretBodyRanges
static int TurretBodyRanges(const void *p,size_t n,const c1ab14Clip_t *c,TurretClipExtent *build){RESOURCECOUNT(bodyRanges,1);return ProductionBodyRanges(p,n,c,build);}
#define TurretBankData ProductionBankData
#include "resource_storage_bank_data.inc"
#undef TurretBankData
static int TurretBankData(const void *p,size_t n,TurretClipExtent *build){RESOURCECOUNT(bankData,1);if(resourceObserve)++resourceBankScans;return ProductionBankData(p,n,build);}
#define TurretBankPrivate ProductionBankPrivate
#include "resource_storage_bank_private.inc"
#undef TurretBankPrivate
static int TurretBankPrivate(const void *p,size_t n){RESOURCECOUNT(bankPrivate,1);return ProductionBankPrivate(p,n);}
#define ActorGenericNamesPrivate ProductionNamesPrivate
#include "resource_storage_names.inc"
#undef ActorGenericNamesPrivate
static int ActorGenericNamesPrivate(const void *p,size_t n,const C1GARecord *r){RESOURCECOUNT(names,1);return ProductionNamesPrivate(p,n,r);}
#define ActorXAnimStoragePrivate ProductionXAnimPrivate
#include "resource_storage_xanim.inc"
#undef ActorXAnimStoragePrivate
static int ActorXAnimStoragePrivate(unsigned i,const void *p,size_t n){RESOURCECOUNT(xanim,1);return ProductionXAnimPrivate(i,p,n);}
#define ActorGenericClipRanges ProductionGenericRanges
#include "resource_storage_generic_ranges.inc"
#undef ActorGenericClipRanges
static int ActorGenericClipRanges(const void *p,size_t n,TurretClipExtent *build){RESOURCECOUNT(genericRanges,1);if(resourceObserve)++resourceGenericScans;return ProductionGenericRanges(p,n,build);}
#define ActorGenericPrivate ProductionGenericPrivate
#include "resource_storage_generic_private.inc"
#undef ActorGenericPrivate
static int ActorGenericPrivate(const void *p,size_t n){RESOURCECOUNT(genericPrivate,1);return ProductionGenericPrivate(p,n);}
#define TurretStoragePrivate ProductionTurretPrivate
#include "resource_storage_turret_private.inc"
#undef TurretStoragePrivate
static int TurretStoragePrivate(const void *p,size_t n){RESOURCECOUNT(turretPrivate,1);return ProductionTurretPrivate(p,n);}
#undef ActorOverlap
#include "resource_storage_pack.inc"
#include "resource_storage_bank_reset.inc"
#include "resource_storage_clone_reset.inc"

typedef struct {uintptr_t lo,hi;} ResourceInterval;
static ResourceInterval genericIntervals[300],turretIntervals[320];
static unsigned genericIntervalCount,turretIntervalCount;
static unsigned char sourceClip[128];static size_t sourceBytes;
static void SourceU16(unsigned value){sourceClip[sourceBytes++]=(unsigned char)value;sourceClip[sourceBytes++]=(unsigned char)(value>>8);}
static void SourceFloat(float value){memcpy(sourceClip+sourceBytes,&value,4);sourceBytes+=4;}
static void ResourceSource(void){unsigned i;sourceBytes=0;
    SourceU16(14);SourceU16(3);SourceU16(1);sourceClip[sourceBytes++]=0;SourceU16(20);
    sourceClip[sourceBytes++]=0;sourceClip[sourceBytes++]=0;
    memcpy(sourceClip+sourceBytes,"tag_origin",11);sourceBytes+=11;
    SourceU16(3);for(i=0;i<9;++i)SourceU16(0);
    SourceU16(3);for(i=0;i<9;++i)SourceFloat((float)i*.125f);
    sourceClip[sourceBytes++]=0;CHECK(sourceBytes<=sizeof(sourceClip));
}
static void ResourceIntervalAdd(ResourceInterval *ranges,unsigned *count,const void *p,size_t n){
    if(p&&n){CHECK(*count<300);ranges[*count].lo=(uintptr_t)p;ranges[*count].hi=(uintptr_t)p+n-1;++*count;}
}
static void ResourceClip(c1ar14Root_t **root,c1ab14Clip_t **body,int packed,ResourceInterval *ranges,unsigned *count){
    unsigned i;CHECK(C1AB14_DecodePair(sourceClip,sourceBytes,root,body));
    if(packed)TurretPackDecodedBody(body);
    CHECK((*body)->bones==1&&(*body)->magic==C1AB14_MAGIC&&!!(*body)->packedBytes==packed);
    ResourceIntervalAdd(ranges,count,*root,sizeof(**root));
    ResourceIntervalAdd(ranges,count,*body,(*body)->packedBytes?(*body)->packedBytes:sizeof(**body));
    if(!packed)for(i=0;i<(*body)->bones;++i){c1ab14Bone_t *b=(*body)->bone+i;
        ResourceIntervalAdd(ranges,count,b->qi,b->nq*sizeof(*b->qi));ResourceIntervalAdd(ranges,count,b->q,b->nq*sizeof(*b->q));
        ResourceIntervalAdd(ranges,count,b->ti,b->nt*sizeof(*b->ti));ResourceIntervalAdd(ranges,count,b->t,b->nt*sizeof(*b->t));}
}
static void ResourceCleanup(void){
    ActorGenericReset();TurretBankReset();
    memset(&cod1GenericOperation,0,sizeof(cod1GenericOperation));
    memset(resourceLeaves,0,sizeof(resourceLeaves));cod1TurretResourceEpoch=0;
    genericIntervalCount=turretIntervalCount=0;resourceTraceLength=0;
}
static void ResourceSetup(unsigned actors,int loaded,int packed){unsigned i,g;C1GARecord temporary={0};
    ResourceCleanup();ResourceSource();cod1NativeAnimEnabled=1;
    for(i=0;i<actors;++i){C1GARecord *r=cod1GenericActors+i;c1XAnimTree_t *t=&cod1ActorXAnim[i].tree;
        CHECK(ActorGenericAllocateBlock45(r,1));r->used=1;r->notify->ownerIdentity=i+1;
        t->count=C1GA_COUNT;t->capacity=3;t->slots=calloc(t->count,sizeof(*t->slots));t->rows=calloc(t->capacity+1,sizeof(*t->rows));
        CHECK(t->slots&&t->rows);t->live=t->high=1;t->slots[0]=1;t->rows[1].ordinal=0;t->rows[1].slot=1;
    }
    for(i=0;i<2;++i){CHECK(ActorGenericAllocateBlock45(&temporary,1));ActorGenericFreeOwned(&temporary);}
    if(loaded){
        for(i=0;i<C1AL14_COUNT;++i)ResourceClip(&cod1GenericLookBank.root[i],&cod1GenericLookBank.body[i],packed,genericIntervals,&genericIntervalCount);
        for(i=0;i<2;++i)ResourceClip(&cod1GenericUnmountedBank.root[i],&cod1GenericUnmountedBank.body[i],packed,genericIntervals,&genericIntervalCount);
        for(g=0;g<2;++g){for(i=0;i<21;++i)ResourceClip(&cod1TurretRoots[g][i],&cod1TurretBodies[g][i],packed,turretIntervals,&turretIntervalCount);
            ResourceClip(&cod1TurretGunRoots[g],&cod1TurretGunBodies[g],packed,turretIntervals,&turretIntervalCount);}
        cod1GenericClipExtent.lo=UINTPTR_MAX;cod1GenericClipExtent.hi=0;ActorGenericClipRanges(NULL,0,&cod1GenericClipExtent);cod1GenericLookEpoch=77;
        cod1TurretExtent.lo=UINTPTR_MAX;cod1TurretExtent.hi=0;TurretBankData(NULL,0,&cod1TurretExtent);cod1TurretBankEpoch=77;
    }
    resourceTraceLength=0;
}
static void ResourceExpect(const void *p,size_t n,int wanted,int route){int actual;
    resourceGenericScans=resourceBankScans=resourceTraceLength=0;
    actual=route==0?ActorGenericPrivate(p,n):route==1?TurretStoragePrivate(p,n):TurretBankPrivate(p,n);
    if(actual!=wanted)fprintf(stderr,"resource case=%u route=%d n=%zu expected=%d actual=%d\n",resourceCases,route,n,wanted,actual);
    CHECK(actual==wanted);++resourceCases;
}
static int IntervalCompare(const void *a,const void *b){uintptr_t x=((const ResourceInterval*)a)->lo,y=((const ResourceInterval*)b)->lo;return x<y?-1:x>y;}
static const void *ResourceHole(int turret){ResourceInterval ranges[320];unsigned count=turret?turretIntervalCount:genericIntervalCount,i;uintptr_t hi;
    memcpy(ranges,turret?turretIntervals:genericIntervals,count*sizeof(*ranges));qsort(ranges,count,sizeof(*ranges),IntervalCompare);
    CHECK(count);hi=ranges[0].hi;
    for(i=1;i<count;++i){if(hi<UINTPTR_MAX&&ranges[i].lo>hi+1){const void *p=(const void *)(hi+1);
            resourceTraceLength=0;if(!TurretStoragePrivate(p,1))return p;}
        if(ranges[i].hi>hi)hi=ranges[i].hi;}
    fprintf(stderr,"No public registered-allocation gap for bank=%d\n",turret);exit(1);
}
static void ResourceActorCases(void){unsigned i;C1GARecord *r;uint16_t *slots;c1XAnimTree_t *t;unsigned char stage[64];
    ResourceSetup(32,0,0);
    for(i=0;i<COD1_ACTOR_CAPACITY;++i){r=cod1GenericActors+i;r->used=0;
        ResourceExpect(r->nodes,1,1,1);ResourceExpect((char *)r->notify+sizeof(*r->notify)-1,1,1,1);
        ResourceExpect((char *)r->names+C1GA_COUNT*sizeof(*r->names)-1,1,1,1);
        t=&cod1ActorXAnim[i].tree;ResourceExpect(t->slots+t->count-1,sizeof(*t->slots),1,1);
        ResourceExpect(t->rows+t->capacity,sizeof(*t->rows),1,1);
    }
    t=&cod1ActorXAnim[0].tree;slots=t->slots;t->slots=NULL;
    ResourceExpect(t->rows,1,0,0);t->slots=slots;cod1NativeAnimEnabled=0;
    ResourceExpect(t->rows,1,0,0);cod1NativeAnimEnabled=1;
    for(i=0;i<2;++i){ResourceExpect(actorClonePool[i].nodes,1,1,1);ResourceExpect((char *)actorClonePool[i].names+C1GA_COUNT*sizeof(C1GANameEntry)-1,1,1,1);}
    for(i=0;i<RF_COUNT;++i){resourceLeaves[i].p=stage;resourceLeaves[i].n=sizeof(stage);
        ResourceExpect(stage,1,1,1);resourceLeaves[i].p=NULL;resourceLeaves[i].n=0;}
    cod1GenericOperation.stage=stage;cod1GenericOperation.bytes=sizeof(stage);ResourceExpect(stage,1,1,1);
    cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;
    cod1GenericOperation.nameStage=stage;cod1GenericOperation.nameBytes=sizeof(stage);ResourceExpect(stage,1,1,1);
    cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;
    cod1GenericOperation.notifyStage=stage;cod1GenericOperation.notifyBytes=sizeof(stage);ResourceExpect(stage,1,1,1);
    cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;
}
static void ResourceBankCases(int packed){unsigned i;uintptr_t lo,hi;const void *hole;TurretClipExtent extent={UINTPTR_MAX,0};
    ResourceSetup(1,1,packed);lo=cod1GenericClipExtent.lo;hi=cod1GenericClipExtent.hi;
    ResourceExpect((void *)1,1,0,0);CHECK(resourceGenericScans==0);
    ResourceExpect((void *)(lo-1),1,0,0);CHECK(resourceGenericScans==0);
    ResourceExpect((void *)(lo-1),2,1,0);CHECK(resourceGenericScans==1);
    ResourceExpect((void *)hi,1,1,0);ResourceExpect((void *)(hi+1),1,0,0);CHECK(resourceGenericScans==0);
    hole=ResourceHole(0);ResourceExpect(hole,1,0,1);CHECK(resourceGenericScans==1);
    hole=ResourceHole(1);ResourceExpect(hole,1,0,2);CHECK(resourceBankScans==1);
    for(i=0;i<genericIntervalCount;++i){ResourceExpect((void *)genericIntervals[i].lo,1,1,1);ResourceExpect((void *)genericIntervals[i].hi,1,1,1);}
    for(i=0;i<turretIntervalCount;++i){ResourceExpect((void *)turretIntervals[i].lo,1,1,2);ResourceExpect((void *)turretIntervals[i].hi,1,1,2);}
    cod1GenericLookEpoch=0;ResourceExpect((void *)1,1,0,0);CHECK(resourceGenericScans==1);cod1GenericLookEpoch=77;
    cod1TurretBankEpoch=0;ResourceExpect((void *)1,1,0,2);CHECK(resourceBankScans==1);cod1TurretBankEpoch=77;
    TurretClipRange(NULL,0,(void *)(uintptr_t)(UINTPTR_MAX-3),8,&extent);CHECK(extent.lo==UINTPTR_MAX-3&&extent.hi==UINTPTR_MAX);++resourceCases;
    TurretClipRange(NULL,0,NULL,8,&extent);CHECK(extent.lo==UINTPTR_MAX-3&&extent.hi==UINTPTR_MAX);++resourceCases;
    /* Check reset postconditions; sealed and split branches free in different order. */
    lo=(uintptr_t)cod1TurretBodies[0][0];TurretBankReset();ResourceExpect((void *)lo,1,0,2);
    CHECK(!cod1TurretBankEpoch&&!cod1TurretBankBusyEpoch&&!cod1SealedTurretClips&&cod1TurretExtent.lo==UINTPTR_MAX&&!cod1TurretExtent.hi);++resourceCases;
}
static void ResourceSealedCases(void){Cod1SealedTurretClips *sealed;uintptr_t old;const void *gap;
    ResourceSetup(1,1,1);gap=ResourceHole(1);(void)gap;
    sealed=TurretClipStorageCreate(&cod1TurretClips,77);CHECK(sealed);TurretBankReset();
    cod1SealedTurretClips=sealed;cod1TurretClips=sealed->clips;cod1TurretBankEpoch=77;
    CHECK(TurretClipSealedCurrent(sealed,&cod1TurretClips,77));++resourceCases;
    ResourceExpect(sealed,sealed->bytes,1,2);ResourceExpect((char *)sealed+sealed->bytes-1,1,1,2);
    /* Table/alignment padding is protected too, not a public hole. */
    ResourceExpect((char *)sealed+sizeof(*sealed)-1,1,1,2);
    old=(uintptr_t)sealed;TurretBankReset();ResourceExpect((void *)old,1,0,2);
}
static void ResourceGenericResetCases(void){uintptr_t old;uint64_t revision;unsigned char stage[32];
    ResourceSetup(1,1,1);old=(uintptr_t)cod1GenericLookBank.body[0];revision=cod1GenericLookRevision=9;
    cod1GenericOperation.busy=1;cod1GenericOperation.stage=stage;cod1GenericOperation.bytes=sizeof(stage);
    ActorGenericReset();CHECK(!cod1GenericLookEpoch&&cod1GenericLookRevision==revision+1&&cod1GenericOperation.cancelled);++resourceCases;
    ResourceExpect((void *)old,1,0,0);ResourceExpect(stage,1,1,0);
    CHECK(cod1GenericOperation.stage==stage&&cod1GenericOperation.bytes==sizeof(stage));++resourceCases;
    memset(&cod1GenericOperation,0,sizeof(cod1GenericOperation));
}
static void ResourcePrintCounters(void){
    printf("RESOURCE_STORAGE_COUNTERS {\"overlap_calls\":%" PRIu64 ",\"input_requested_bytes\":%" PRIu64 ",\"owner_requested_bytes\":%" PRIu64
        ",\"clip_range_calls\":%" PRIu64 ",\"body_range_calls\":%" PRIu64 ",\"bank_data_calls\":%" PRIu64 ",\"bank_private_calls\":%" PRIu64
        ",\"generic_range_calls\":%" PRIu64 ",\"generic_private_calls\":%" PRIu64 ",\"turret_private_calls\":%" PRIu64
        ",\"xanim_checks\":%" PRIu64 ",\"names_checks\":%" PRIu64 ",\"fixture_leaf_calls\":%" PRIu64 "}\n",
        resourceCounts.overlap,resourceCounts.inputBytes,resourceCounts.ownerBytes,resourceCounts.clipRange,resourceCounts.bodyRanges,resourceCounts.bankData,
        resourceCounts.bankPrivate,resourceCounts.genericRanges,resourceCounts.genericPrivate,resourceCounts.turretPrivate,resourceCounts.xanim,resourceCounts.names,resourceCounts.leaves);
}
static int ResourceBenchmark(int argc,char **argv){unsigned iterations,actors=1,mode,i;int packed,loaded,genericInside,turretInside;const void *input=(void *)1;uint64_t accepted=0,checksum=0;
    int (*volatile query)(const void *,size_t)=TurretStoragePrivate;
    static const char *modes[]={"empty","packed-outside","packed-hole","split-outside","split-hole"};
    if(argc<4||argc>5||!(iterations=Positive(argv[2],100000000)))return 2;
    for(mode=0;mode<5&&strcmp(argv[3],modes[mode]);++mode);if(mode==5)return 2;
    if(argc==5&&!(actors=Positive(argv[4],COD1_ACTOR_CAPACITY)))return 2;
    resourceObserve=traceEnabled=0;loaded=mode!=0;packed=mode==1||mode==2;ResourceSetup(actors,loaded,packed);
    if(mode==2||mode==4)input=ResourceHole(0);
    genericInside=loaded&&(uintptr_t)input>=cod1GenericClipExtent.lo&&(uintptr_t)input<=cod1GenericClipExtent.hi;
    turretInside=loaded&&(uintptr_t)input>=cod1TurretExtent.lo&&(uintptr_t)input<=cod1TurretExtent.hi;
    CHECK(genericInside==(mode==2||mode==4));
    CHECK(!TurretStoragePrivate(input,1));memset(&resourceCounts,0,sizeof(resourceCounts));
    for(i=0;i<iterations;++i){int value=query(input,1);accepted+=value==0;checksum=checksum*UINT64_C(16777619)^(unsigned)(value+1);}
    CHECK(accepted==iterations);
    printf("RESOURCE_STORAGE_BENCHMARK {\"iterations\":%u,\"mode\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"generic_pairs\":%u,\"turret_pairs\":%u,\"bones_per_clip\":1,\"generic_epoch\":%" PRIu64 ",\"turret_epoch\":%" PRIu64 ",\"sealed\":false,\"input_bytes\":1,\"generic_extent_contains_input\":%s,\"turret_extent_contains_input\":%s,\"native_anim_enabled\":%d,\"clone_pool_entries\":%u}\n",
        iterations,mode,actors,accepted,checksum,loaded?42:0,loaded?44:0,cod1GenericLookEpoch,cod1TurretBankEpoch,
        genericInside?"true":"false",turretInside?"true":"false",cod1NativeAnimEnabled,
        (unsigned)(actorClonePool[0].nodes!=NULL)+(unsigned)(actorClonePool[1].nodes!=NULL));
    ResourcePrintCounters();ResourceCleanup();return 0;
}
int main(int argc,char **argv){
    printf("RESOURCE_STORAGE_LAYOUT {\"actor_capacity\":%u,\"generic_count\":%u,\"generic_header\":%zu,\"clone_block\":%zu,\"xanim_owner\":%zu,\"xanim_row\":%zu,\"root\":%zu,\"body\":%zu,\"turret_record\":%zu,\"turret_mask\":%zu,\"generic_pairs\":42,\"turret_pairs\":44,\"bones_per_clip\":1}\n",
        COD1_ACTOR_CAPACITY,C1GA_COUNT,sizeof(C1GARecord),sizeof(ActorCloneBlock45),sizeof(C1ActorXAnim),sizeof(c1XAnimRow_t),sizeof(c1ar14Root_t),sizeof(c1ab14Clip_t),sizeof(C1TRecord),sizeof(C1TMaskRecord));
    if(argc>1)return !strcmp(argv[1],"benchmark")?ResourceBenchmark(argc,argv):2;
    ResourceSetup(0,0,0);ResourceExpect((void *)1,1,0,1);ResourceExpect(NULL,0,0,1);
    ResourceActorCases();ResourceBankCases(0);ResourceBankCases(1);ResourceSealedCases();ResourceGenericResetCases();ResourceCleanup();
    printf("PASS actor resource storage cases=%u\n",resourceCases);ResourcePrintCounters();return 0;
}

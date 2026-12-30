/* Fixture-only, same-thread sampled wall attribution. No GAME interfaces.
 * Transition bookkeeping between the two clock reads is charged to other;
 * clock call/return edges belong to the adjacent interval. The raw partition
 * therefore describes instrumented wall time, never an estimate of CPU time. */
#ifndef ACTOR_SETANIM_PROFILE_H
#define ACTOR_SETANIM_PROFILE_H
#include "setanim_profile_build.inc"
#ifdef SETANIM_PROFILE_ENABLED
#pragma push_macro("INFINITE")
#undef INFINITE
#include <windows.h>
#pragma pop_macro("INFINITE")
#endif
enum {SAP_GOAL,SAP_PRIVATE,SAP_REQUEST,SAP_ACTOR_ENTITY,SAP_JOURNAL,SAP_COMMIT,SAP_CURRENT,SAP_OTHER,SAP_CATEGORIES};
static const char *saProfileNames[SAP_CATEGORIES]={"goal_buffers","private_ranges","capture_request","capture_actor_entity","journal_stage","commit","current","other"};
typedef struct {
    uint64_t ticks[SAP_CATEGORIES],entries[SAP_CATEGORIES],owners[32];
    uint64_t samples,total,bookkeeping,reads,frequency,first,last,start,stamp,priorSum,priorRead;
    unsigned period,offset,iterations,actors,ordinal,owner,pending,active,depth,maxDepth,stack[32],failures;
    int balanced,monotonic;
} SAProfileState;
static SAProfileState saProfile;
enum {SAD_ENTRY,SAD_FENCE,SAD_MG_PREPARE,SAD_MG_ROWS,SAD_CLOSURE,SAD_CLEANUP,SAD_BOOKKEEPING,SAD_RESIDUAL,SAD_CATEGORIES};
static const char *saDetailNames[SAD_CATEGORIES]={"entry_dispatch","fence_guards","mg_prepare","mg_row_guard","ordinary_closure","cleanup","bookkeeping","residual"};
typedef struct {
    uint64_t ticks[SAD_CATEGORIES],entries[SAD_CATEGORIES],owners[32];
    uint64_t samples,first,last,extraReads,priorOther,priorSum;
    unsigned depth,maxDepth,stack[16];int balanced;
} SADetailState;
static SADetailState saDetail;
static uint64_t SADetailSum(void){unsigned i;uint64_t total=0;for(i=0;i<SAD_CATEGORIES;++i)total+=saDetail.ticks[i];return total;}
#ifdef SETANIM_DETAIL_ENABLED
static void SADetailCharge(unsigned top,uint64_t ticks){
    saProfile.ticks[top]+=ticks;
    if(top==SAP_OTHER){CHECK(saDetail.depth&&saDetail.depth<=16);saDetail.ticks[saDetail.stack[saDetail.depth-1]]+=ticks;}
}
static void SADetailBookkeeping(uint64_t ticks){saProfile.ticks[SAP_OTHER]+=ticks;saProfile.bookkeeping+=ticks;
    saDetail.ticks[SAD_BOOKKEEPING]+=ticks;++saDetail.entries[SAD_BOOKKEEPING];}
static void SADetailRootBegin(void){CHECK(!saDetail.depth);saDetail.priorOther=saProfile.ticks[SAP_OTHER];saDetail.priorSum=SADetailSum();
    saDetail.depth=1;saDetail.stack[0]=SAD_ENTRY;++saDetail.entries[SAD_ENTRY];if(saDetail.maxDepth<1)saDetail.maxDepth=1;}
static void SADetailRootClose(void){if(saDetail.depth!=1||saDetail.stack[0]!=SAD_ENTRY)saDetail.balanced=0;saDetail.depth=0;}
static void SADetailRootFinish(void){if(SADetailSum()-saDetail.priorSum!=saProfile.ticks[SAP_OTHER]-saDetail.priorOther)saDetail.balanced=0;
    if(!saDetail.samples)saDetail.first=saProfile.ordinal;saDetail.last=saProfile.ordinal;++saDetail.samples;++saDetail.owners[saProfile.owner];}
#define SAP_CHARGE(category,ticks) SADetailCharge(category,ticks)
#define SAP_BOOKKEEP(ticks) SADetailBookkeeping(ticks)
#define SAD_ROOT_BEGIN() SADetailRootBegin()
#define SAD_ROOT_CLOSE() SADetailRootClose()
#define SAD_ROOT_FINISH() SADetailRootFinish()
#else
#define SAP_CHARGE(category,delta) (saProfile.ticks[category]+=(delta))
#define SAP_BOOKKEEP(delta) (saProfile.ticks[SAP_OTHER]+=(delta),saProfile.bookkeeping+=(delta))
#define SAD_ROOT_BEGIN() ((void)0)
#define SAD_ROOT_CLOSE() ((void)0)
#define SAD_ROOT_FINISH() ((void)0)
#endif
static uint64_t SAProfileSum(void){unsigned i;uint64_t n=0;for(i=0;i<SAP_CATEGORIES;++i)n+=saProfile.ticks[i];return n;}
static void SAProfileConfigure(unsigned iterations,unsigned actors,unsigned period,unsigned offset){
    memset(&saDetail,0,sizeof(saDetail));saDetail.balanced=1;
    memset(&saProfile,0,sizeof(saProfile));saProfile.iterations=iterations;saProfile.actors=actors;
    saProfile.period=period;saProfile.offset=offset;saProfile.balanced=saProfile.monotonic=1;
#ifdef SETANIM_PROFILE_ENABLED
    {LARGE_INTEGER frequency;CHECK(QueryPerformanceFrequency(&frequency)&&frequency.QuadPart>0);saProfile.frequency=(uint64_t)frequency.QuadPart;}
#endif
}
#ifdef SETANIM_PROFILE_ENABLED
static uint64_t SAProfileClock(void){LARGE_INTEGER t;uint64_t now;++saProfile.reads;
    if(!QueryPerformanceCounter(&t)||t.QuadPart<0){++saProfile.failures;return saProfile.priorRead;}
    now=(uint64_t)t.QuadPart;if(now<saProfile.priorRead){saProfile.monotonic=0;++saProfile.failures;return saProfile.priorRead;}
    saProfile.priorRead=now;return now;
}
static void SAProfileSelect(unsigned ordinal,unsigned owner){
    if(ordinal%saProfile.period==saProfile.offset){CHECK(!saProfile.pending&&!saProfile.active&&owner<saProfile.actors);
        saProfile.pending=1;saProfile.ordinal=ordinal;saProfile.owner=owner;}
}
static int SAProfileBegin(void){uint64_t now;if(!saProfile.pending)return 0;
    CHECK(!saProfile.active&&!saProfile.depth);saProfile.pending=0;
    saProfile.priorSum=SAProfileSum();saProfile.start=SAProfileClock();
    SAD_ROOT_BEGIN();saProfile.active=1;saProfile.depth=1;saProfile.stack[0]=SAP_OTHER;++saProfile.entries[SAP_OTHER];
    if(saProfile.maxDepth<1)saProfile.maxDepth=1;
    now=SAProfileClock();SAP_BOOKKEEP(now-saProfile.start);saProfile.stamp=now;
    return 1;
}
static void SAProfileEnter(unsigned category){uint64_t before,after;if(!saProfile.active)return;
    CHECK(category<SAP_CATEGORIES&&saProfile.depth&&saProfile.depth<32);
    before=SAProfileClock();SAP_CHARGE(saProfile.stack[saProfile.depth-1],before-saProfile.stamp);
    saProfile.stack[saProfile.depth++]=category;++saProfile.entries[category];
    if(saProfile.depth>saProfile.maxDepth)saProfile.maxDepth=saProfile.depth;
    after=SAProfileClock();SAP_BOOKKEEP(after-before);saProfile.stamp=after;
}
static void SAProfileLeave(unsigned category){uint64_t before,after;if(!saProfile.active)return;
    CHECK(saProfile.depth>1&&saProfile.stack[saProfile.depth-1]==category);
    before=SAProfileClock();SAP_CHARGE(category,before-saProfile.stamp);--saProfile.depth;
    after=SAProfileClock();SAP_BOOKKEEP(after-before);saProfile.stamp=after;
}
static void SAProfileEnd(int selected){uint64_t before,after,elapsed;if(!selected)return;
    CHECK(saProfile.active);before=SAProfileClock();
    if(saProfile.depth!=1||saProfile.stack[0]!=SAP_OTHER)saProfile.balanced=0;
    CHECK(saProfile.depth&&saProfile.depth<=32);
    SAP_CHARGE(saProfile.stack[saProfile.depth-1],before-saProfile.stamp);
    SAD_ROOT_CLOSE();saProfile.depth=0;saProfile.active=0;
    after=SAProfileClock();SAP_BOOKKEEP(after-before);elapsed=after-saProfile.start;
    saProfile.total+=elapsed;if(SAProfileSum()-saProfile.priorSum!=elapsed)saProfile.balanced=0;
    if(!saProfile.samples)saProfile.first=saProfile.ordinal;saProfile.last=saProfile.ordinal;
    ++saProfile.samples;++saProfile.owners[saProfile.owner];SAD_ROOT_FINISH();
}
#ifdef SETANIM_DETAIL_ENABLED
/* Each explicit detail enter/leave uses two physical clock reads. Top-level
 * categories keep their original entries, and all deltas still flow through
 * exactly one top category. Detail only partitions OTHER. */
static void SADetailEnter(unsigned category){uint64_t before,after;
    CHECK(saProfile.active&&saProfile.depth&&saDetail.depth&&saDetail.depth<16&&category<SAD_CATEGORIES);
    before=SAProfileClock();SAP_CHARGE(saProfile.stack[saProfile.depth-1],before-saProfile.stamp);
    saDetail.stack[saDetail.depth++]=category;++saDetail.entries[category];
    if(saDetail.depth>saDetail.maxDepth)saDetail.maxDepth=saDetail.depth;
    after=SAProfileClock();SAP_BOOKKEEP(after-before);saProfile.stamp=after;saDetail.extraReads+=2;
}
static void SADetailLeave(unsigned category){uint64_t before,after;
    CHECK(saProfile.active&&saProfile.depth&&saDetail.depth>1&&saDetail.stack[saDetail.depth-1]==category);
    before=SAProfileClock();SAP_CHARGE(saProfile.stack[saProfile.depth-1],before-saProfile.stamp);--saDetail.depth;
    after=SAProfileClock();SAP_BOOKKEEP(after-before);saProfile.stamp=after;saDetail.extraReads+=2;
}
#define SAD_ENTER(category) (saProfile.active?SADetailEnter(category):(void)0)
#define SAD_LEAVE(category) (saProfile.active?SADetailLeave(category):(void)0)
#else
#define SAD_ENTER(category) ((void)0)
#define SAD_LEAVE(category) ((void)0)
#endif
static int SAProfileCurrent(int(*current)(void*),void *ctx){int result;SAProfileEnter(SAP_CURRENT);result=current(ctx);SAProfileLeave(SAP_CURRENT);return result;}
#define SAP_ENTER(category) (saProfile.active?SAProfileEnter(category):(void)0)
#define SAP_LEAVE(category) (saProfile.active?SAProfileLeave(category):(void)0)
/* Only used with the constant 0 in the verified allocation-failure anchor. */
#define SAP_RETURN(category,value) (SAP_LEAVE(category),(value))
#define SAP_CURRENT_CALL(current,ctx) (saProfile.active?SAProfileCurrent(current,ctx):current(ctx))
#define SAP_SELECT(ordinal,owner) ((ordinal)%saProfile.period==saProfile.offset?SAProfileSelect(ordinal,owner):(void)0)
#define SAP_BEGIN() (saProfile.pending?SAProfileBegin():0)
#define SAP_END(selected) ((selected)?SAProfileEnd(1):(void)0)
#else
#define SAD_ENTER(category) ((void)0)
#define SAD_LEAVE(category) ((void)0)
#define SAP_ENTER(category) ((void)0)
#define SAP_LEAVE(category) ((void)0)
#define SAP_RETURN(category,value) (value)
#define SAP_CURRENT_CALL(current,ctx) current(ctx)
#define SAP_SELECT(ordinal,owner) ((void)0)
#define SAP_BEGIN() 0
#define SAP_END(selected) ((void)0)
#endif
static void SAProfileCheck(void){CHECK(saDetail.balanced&&!saDetail.depth);
#ifdef SETANIM_DETAIL_ENABLED
    {unsigned i;uint64_t topEntries=0,detailEntries=0;
    for(i=0;i<SAP_CATEGORIES;++i)topEntries+=saProfile.entries[i];
    for(i=0;i<SAD_CATEGORIES;++i)if(i!=SAD_ENTRY&&i!=SAD_BOOKKEEPING)detailEntries+=saDetail.entries[i];
    CHECK(SADetailSum()==saProfile.ticks[SAP_OTHER]&&saDetail.ticks[SAD_BOOKKEEPING]==saProfile.bookkeeping&&saDetail.samples==saProfile.samples);
    CHECK(saDetail.extraReads==4*detailEntries&&saProfile.reads==4*topEntries+saDetail.extraReads&&saDetail.entries[SAD_BOOKKEEPING]*2==saProfile.reads);}
#endif
    CHECK(saProfile.balanced&&saProfile.monotonic&&!saProfile.failures&&!saProfile.depth&&!saProfile.active&&!saProfile.pending&&SAProfileSum()==saProfile.total);}
static void SAProfilePrint(void){unsigned i;SAProfileCheck();
    printf("SETANIM_PROFILE {\"schema\":1,\"enabled\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"period\":%u,\"offset\":%u,\"iterations\":%u,\"actors\":%u,\"samples\":%" PRIu64 ",\"per_owner_counts\":[",
#ifdef SETANIM_PROFILE_ENABLED
        "true",
#else
        "false",
#endif
        SETANIM_PROFILE_CONFIGURATION,SETANIM_PROFILE_BUILD_ID,saProfile.period,saProfile.offset,saProfile.iterations,saProfile.actors,saProfile.samples);
    for(i=0;i<saProfile.actors;++i)printf("%s%" PRIu64,i?",":"",saProfile.owners[i]);
    printf("],\"first_sampled_ordinal\":");if(saProfile.samples)printf("%" PRIu64,saProfile.first);else printf("null");
    printf(",\"last_sampled_ordinal\":");if(saProfile.samples)printf("%" PRIu64,saProfile.last);else printf("null");
    printf(",\"frequency\":%" PRIu64 ",\"category_ticks\":{",saProfile.frequency);
    for(i=0;i<SAP_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",saProfileNames[i],saProfile.ticks[i]);
    printf("},\"entry_counts\":{");for(i=0;i<SAP_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",saProfileNames[i],saProfile.entries[i]);
    printf("},\"total_ticks\":%" PRIu64 ",\"bookkeeping_ticks\":%" PRIu64 ",\"qpc_reads\":%" PRIu64 ",\"balanced\":true,\"monotonic\":true,\"final_depth\":%u,\"max_depth\":%u,\"clock_failures\":%u}\n",
        saProfile.total,saProfile.bookkeeping,saProfile.reads,saProfile.depth,saProfile.maxDepth,saProfile.failures);
}
static void SADetailPrint(void){unsigned i;SAProfileCheck();
    printf("SETANIM_DETAIL {\"schema\":1,\"enabled\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"period\":%u,\"offset\":%u,\"iterations\":%u,\"actors\":%u,\"samples\":%" PRIu64 ",\"per_owner_counts\":[",
#ifdef SETANIM_DETAIL_ENABLED
        "true",
#else
        "false",
#endif
        SETANIM_PROFILE_CONFIGURATION,SETANIM_PROFILE_BUILD_ID,saProfile.period,saProfile.offset,saProfile.iterations,saProfile.actors,saDetail.samples);
    for(i=0;i<saProfile.actors;++i)printf("%s%" PRIu64,i?",":"",saDetail.owners[i]);
    printf("],\"first_sampled_ordinal\":");if(saDetail.samples)printf("%" PRIu64,saDetail.first);else printf("null");
    printf(",\"last_sampled_ordinal\":");if(saDetail.samples)printf("%" PRIu64,saDetail.last);else printf("null");
    printf(",\"frequency\":%" PRIu64 ",\"category_ticks\":{",
#ifdef SETANIM_DETAIL_ENABLED
        saProfile.frequency
#else
        UINT64_C(0)
#endif
    );
    for(i=0;i<SAD_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",saDetailNames[i],saDetail.ticks[i]);
    printf("},\"entry_counts\":{");for(i=0;i<SAD_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",saDetailNames[i],saDetail.entries[i]);
    printf("},\"total_ticks\":%" PRIu64 ",\"top_other_ticks\":%" PRIu64 ",\"bookkeeping_ticks\":%" PRIu64 ",\"extra_qpc_reads\":%" PRIu64 ",\"qpc_reads\":%" PRIu64 ",\"balanced\":true,\"monotonic\":true,\"final_depth\":%u,\"max_depth\":%u,\"clock_failures\":%u}\n",
        SADetailSum(),
#ifdef SETANIM_DETAIL_ENABLED
        saProfile.ticks[SAP_OTHER],saProfile.bookkeeping,saDetail.extraReads,saProfile.reads,
#else
        UINT64_C(0),UINT64_C(0),UINT64_C(0),UINT64_C(0),
#endif
        saDetail.depth,saDetail.maxDepth,0u);
}
#endif

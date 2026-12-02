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
static uint64_t SAProfileSum(void){unsigned i;uint64_t n=0;for(i=0;i<SAP_CATEGORIES;++i)n+=saProfile.ticks[i];return n;}
static void SAProfileConfigure(unsigned iterations,unsigned actors,unsigned period,unsigned offset){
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
    saProfile.active=1;saProfile.depth=1;saProfile.stack[0]=SAP_OTHER;++saProfile.entries[SAP_OTHER];
    if(saProfile.maxDepth<1)saProfile.maxDepth=1;
    now=SAProfileClock();saProfile.ticks[SAP_OTHER]+=now-saProfile.start;saProfile.bookkeeping+=now-saProfile.start;saProfile.stamp=now;
    return 1;
}
static void SAProfileEnter(unsigned category){uint64_t before,after;if(!saProfile.active)return;
    CHECK(category<SAP_CATEGORIES&&saProfile.depth&&saProfile.depth<32);
    before=SAProfileClock();saProfile.ticks[saProfile.stack[saProfile.depth-1]]+=before-saProfile.stamp;
    saProfile.stack[saProfile.depth++]=category;++saProfile.entries[category];
    if(saProfile.depth>saProfile.maxDepth)saProfile.maxDepth=saProfile.depth;
    after=SAProfileClock();saProfile.ticks[SAP_OTHER]+=after-before;saProfile.bookkeeping+=after-before;saProfile.stamp=after;
}
static void SAProfileLeave(unsigned category){uint64_t before,after;if(!saProfile.active)return;
    CHECK(saProfile.depth>1&&saProfile.stack[saProfile.depth-1]==category);
    before=SAProfileClock();saProfile.ticks[category]+=before-saProfile.stamp;--saProfile.depth;
    after=SAProfileClock();saProfile.ticks[SAP_OTHER]+=after-before;saProfile.bookkeeping+=after-before;saProfile.stamp=after;
}
static void SAProfileEnd(int selected){uint64_t before,after,elapsed;if(!selected)return;
    CHECK(saProfile.active);before=SAProfileClock();
    if(saProfile.depth!=1||saProfile.stack[0]!=SAP_OTHER)saProfile.balanced=0;
    CHECK(saProfile.depth&&saProfile.depth<=32);
    saProfile.ticks[saProfile.stack[saProfile.depth-1]]+=before-saProfile.stamp;
    saProfile.depth=0;saProfile.active=0;
    after=SAProfileClock();saProfile.ticks[SAP_OTHER]+=after-before;saProfile.bookkeeping+=after-before;elapsed=after-saProfile.start;
    saProfile.total+=elapsed;if(SAProfileSum()-saProfile.priorSum!=elapsed)saProfile.balanced=0;
    if(!saProfile.samples)saProfile.first=saProfile.ordinal;saProfile.last=saProfile.ordinal;
    ++saProfile.samples;++saProfile.owners[saProfile.owner];
}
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
#define SAP_ENTER(category) ((void)0)
#define SAP_LEAVE(category) ((void)0)
#define SAP_RETURN(category,value) (value)
#define SAP_CURRENT_CALL(current,ctx) current(ctx)
#define SAP_SELECT(ordinal,owner) ((void)0)
#define SAP_BEGIN() 0
#define SAP_END(selected) ((void)0)
#endif
static void SAProfileCheck(void){CHECK(saProfile.balanced&&saProfile.monotonic&&!saProfile.failures&&!saProfile.depth&&!saProfile.active&&!saProfile.pending&&SAProfileSum()==saProfile.total);}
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
#endif

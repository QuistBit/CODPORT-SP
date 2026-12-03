#include "../../src/game/cod1_gsc/gsc_session.h"
#define STANCE_NATIVE_PROFILE_IMPLEMENTATION
#include "actor_stance_native_profile.h"
static int NPAdvance(GscSession*s,uint64_t id,int64_t now,char*error,size_t cap){int selected=0,result;
#ifdef STANCE_NATIVE_PROFILING
    unsigned batch=(unsigned)((now-1000)/50);
    selected=batch>0&&batch<np.n/64-1&&batch%np.period==np.offset;
    if(selected)NPRootBegin(batch);
#endif
    result=gsc_session_advance(s,id,now,error,cap);
    if(selected)NPRootEnd();return result;
}
/* This is generated from frozen E21 with only main naming, include paths and
 * the single public advance observer changed, all independently reversed. */
#include "stance_native_bench.inc"
static int NativeRun(unsigned n,unsigned mode,unsigned actors,unsigned stack,unsigned period,unsigned offset){int ok;NPConfigure(n,actors,period,offset);
    ok=BenchRun(n,mode,actors,stack);NPCheck();if(!ok)return 0;NPPrint(mode?"setter":"read",stack?"stack":"legacy");return 1;}
static void NativeSelfTest(void){char*args[]={"semantic-stance",NULL};int result;unsigned entries=0,i;
    /* A separate whole-test accounting interval, never a steady cost sample.
     * Real early refusals and busy reentry execute with the actual hooks live. */
    NPConfigure(0,1,1,0);NPRootBegin(0);result=StanceSessionSemanticMain(1,args);NPRootEnd();NPCheck();NP_CHECK(result==0);
    for(i=0;i<NP_BOOKKEEPING;++i)entries+=(unsigned)np.entries[i];
#ifdef STANCE_NATIVE_PROFILING
    NP_CHECK(np.samples==1&&np.entries[NP_CURRENT]&&np.entries[NP_GAME]&&np.entries[NP_INVOKE]&&np.maxDepth>=4);
#else
    NP_CHECK(!np.samples&&!np.reads&&!entries&&!np.total);
#endif
    printf("STANCE_NATIVE_SELFTEST {\"schema\":1,\"kind\":\"functional_whole22\",\"enabled\":%s,\"samples\":%u,\"current_entries\":%" PRIu64 ",\"game_entries\":%" PRIu64 ",\"invoke_entries\":%" PRIu64 ",\"total_ticks\":%" PRIu64 ",\"qpc_reads\":%" PRIu64 ",\"nonbook_entries\":%u,\"balanced\":true,\"final_depth\":%u}\n",
#ifdef STANCE_NATIVE_PROFILING
        "true",
#else
        "false",
#endif
        np.samples,np.entries[NP_CURRENT],np.entries[NP_GAME],np.entries[NP_INVOKE],np.total,np.reads,entries,np.depth);
}
static void NativeClockTest(void){NPConfigure(0,1,1,0);
#ifdef STANCE_NATIVE_PROFILING
    /* Pure clock-result classification, not a replacement measurement clock. */
    NP_CHECK(NPObserveTime(1,100)==100&&np.lastRead==100&&!np.failures&&np.monotonic);
    NP_CHECK(NPObserveTime(1,99)==100&&np.failures==1&&!np.monotonic);
    NP_CHECK(NPObserveTime(0,0)==100&&np.failures==2);
    NP_CHECK(NPObserveTime(1,-1)==100&&np.failures==3&&!np.reads);
    puts("STANCE_NATIVE_CLOCK_TEST {\"schema\":1,\"enabled\":true,\"cases\":4,\"actual_qpc_reads\":0,\"passed\":true}");
#else
    NP_CHECK(!np.reads&&!np.samples&&!NPSum());
    puts("STANCE_NATIVE_CLOCK_TEST {\"schema\":1,\"enabled\":false,\"cases\":0,\"actual_qpc_reads\":0,\"passed\":true}");
#endif
    NPConfigure(0,1,1,0);NPCheck();
}
static unsigned NativeUnsigned(const char*s,unsigned max,unsigned*out){char*end;unsigned long value;if(!s||!*s||strspn(s,"0123456789")!=strlen(s))return 0;errno=0;value=strtoul(s,&end,10);if(errno||*end||value>max)return 0;*out=(unsigned)value;return 1;}
int main(int argc,char**argv){unsigned n,actors,mode,stack,period,offset;if(argc==1){for(stack=0;stack<2;++stack)for(mode=0;mode<2;++mode)for(actors=1;actors<=32;actors*=32)NP_CHECK(NativeRun(256,mode,actors,stack,127,1));NativeSelfTest();NativeClockTest();puts("PASS actor stance native profile cells=8 semantic=22");return 0;}
    if(argc!=8||strcmp(argv[1],"benchmark")||!(n=BenchPositive(argv[2]))||n%128||!(actors=BenchPositive(argv[4]))||(actors!=1&&actors!=32)||!NativeUnsigned(argv[6],1000000,&period)||!period||!NativeUnsigned(argv[7],1000000,&offset)||offset>=period)return 2;
    if(!strcmp(argv[3],"read"))mode=0;else if(!strcmp(argv[3],"setter"))mode=1;else return 2;
    if(!strcmp(argv[5],"legacy"))stack=0;else if(!strcmp(argv[5],"stack"))stack=1;else return 2;
    return NativeRun(n,mode,actors,stack,period,offset)?0:1;}

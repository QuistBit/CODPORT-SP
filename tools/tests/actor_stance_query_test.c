/* Whole production stance GAME adapter over actual records/registry/lease.
 * VM/Session admission and graph flags below are controlled fixture leaves.
 * Direct callback writes are defensive fault injection, not public retirement. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "../../src/game/cod1_gsc/stance-profile.h"
#include "stance_build.inc"
static R243StanceRequest sq,ss;
static R243StanceReply so,*stanceOut=&so;
static unsigned stanceCases,readCases,setterCases,readAccepted,readAllowed,readRefused;
static unsigned stCallbacks,stAt,stFault,stObserve=1,stNested,stFlagsAt,stFlagsFault;
static uint64_t stQueries,stAccepted,stFlags;
static int stScope=1;
vmCvar_t g_debugMove;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define STCOUNT(n) ((void)0)
#else
#define STCOUNT(n) (++(n))
#endif
static int StCurrent(void*);
int R243StanceValidationRefCurrent(const GscEntityRef *q){return q==&sq.entity&&stScope;}
int R243StanceSessionHostTimeCurrent(const R243StanceRequest*q,int now){COUNT(hostTimeChecks,1);return q&&q->now==now&&now>=0&&stScope;}
int R243StanceExactCallCurrent(const R243StanceRequest*q,int(*current)(void*),void*ctx){COUNT(exactCallChecks,1);
    return q&&current==StCurrent&&ctx==&sq&&!memcmp(q,&ss,sizeof(ss))&&current(ctx)==1&&!memcmp(q,&ss,sizeof(ss));}
int R243StanceNativeBuffersCurrent(const R243StanceRequest*q,const R243StanceReply*out,const char*error,size_t n,int(*current)(void*),void*ctx){COUNT(bufferChecks,1);
    return q==&sq&&out==stanceOut&&error==errorText&&n==sizeof(errorText)&&R243StanceExactCallCurrent(q,current,ctx);}
int G_Cod1TrainingJumperPathFlags(const GscEntityRef*e,const GscNodeRef*node,const float points[6][3],uint16_t out[6],uint64_t*receipt){unsigned i;(void)node;(void)points;
    STCOUNT(stFlags);if(stObserve)++stFlagsAt;
    if(!G_Cod1EntitySameAllocation(e)||stFlagsFault==1)return 0;
    for(i=0;i<6;++i)out[i]=(uint16_t)(stFlagsFault==2&&stFlagsAt==2?8:16); /* masks5 or3 */
    *receipt=19+(stFlagsFault==3&&stFlagsAt==2);return 1;}
#define malloc QueryMalloc
#define free QueryFree
#define memcpy QueryCopy
#define memset QueryZero
#define ActorLeaseValid QueryLease
#define R242ExactATRBytesEqual QueryExact
#include "actor_stance_query.inc"
#undef R242ExactATRBytesEqual
#undef ActorLeaseValid
#undef memset
#undef memcpy
#undef free
#undef malloc

enum {ST_ACTOR=1,ST_ENTITY,ST_SENTIENT,ST_DELETE,ST_REUSE,ST_EPOCH,ST_MAP,ST_TIME,ST_SPAWN,ST_RESTART,ST_REQUEST,ST_REFUSE,ST_REENTER,ST_FAULTS};
static int StCurrent(void*ctx){COUNT(currentCalls,1);if(stObserve){++stCallbacks;if(stCallbacks==stAt){switch(stFault){
    case ST_ACTOR:cod1Actors[0].defaults.lifeWords[0]^=1;break;
    case ST_ENTITY:++g_entities[MAX_CLIENTS].health;break;
    case ST_SENTIENT:cod1Sentients[0].defaults.team^=1;break;
    case ST_DELETE:g_entities[MAX_CLIENTS].inuse=qfalse;break;
    case ST_REUSE:++cod1EntityGeneration[MAX_CLIENTS];++cod1Actors[0].serial;break;
    case ST_EPOCH:++cod1EntityEpoch;break;case ST_MAP:mapAuthority=0;break;case ST_TIME:++level.time;break;
    case ST_SPAWN:level.spawning=qtrue;break;case ST_RESTART:level.restarted=qtrue;break;
    case ST_REQUEST:sq.bit^=4;break;case ST_REFUSE:return 0;
    case ST_REENTER:{R243StanceReply nested={123};CHECK(!r243_stance_game_query(NULL,&sq,&nested,errorText,sizeof(errorText),StCurrent,&sq)&&nested.allowed==123);++stNested;break;}
    }}}return ctx==&sq&&stScope;}
static void StRequest(unsigned actor,unsigned bit,unsigned write){static const char*names[]={"stand","crouch","prone"};unsigned i=bit==1?0:bit==2?1:2;
    memset(&sq,0,sizeof(sq));sq.entity=cod1Actors[actor].owner;sq.program=11;sq.runtime=13;sq.catalog=17;sq.task=19;sq.call=23;sq.now=level.time;sq.bit=bit;sq.writeMask=write;strcpy(sq.stance,names[i]);ss=sq;
    so.allowed=123;stanceOut=&so;if(stObserve)stCallbacks=0;}
static void StWorld(unsigned actors){Setup(actors,0,R243_ACTOR_FLOAT_PATH);r243StanceGameActive=NULL;r243StanceGameNonce=0;stScope=1;stAt=stFault=stNested=stFlagsAt=stFlagsFault=0;g_debugMove.integer=0;}
static int StInvoke(void){int ok;STCOUNT(stQueries);ok=r243_stance_game_query(NULL,&sq,stanceOut,errorText,sizeof(errorText),StCurrent,&sq);if(ok)STCOUNT(stAccepted);CHECK(!r243StanceGameActive&&!counts.live);return ok;}
static void StExpect(int accepted,int allowed){int ok=StInvoke();CHECK(ok==accepted);CHECK(so.allowed==(accepted?allowed:123));++stanceCases;}
static void Matrix(void){static const int clear[8][3]={{0,0,0},{1,0,0},{0,1,0},{1,1,0},{0,0,1},{1,0,1},{0,1,1},{1,1,1}};
    static const int blocked[8][3]={{0,0,0},{1,0,0},{0,1,0},{-1,-1,0},{0,0,1},{-1,0,-1},{0,-1,-1},{-1,-1,-1}};
    unsigned init,physical,mask,bit;for(init=0;init<2;++init)for(physical=0;physical<4;++physical)for(mask=0;mask<8;++mask)for(bit=0;bit<3;++bit){int want=(physical==1||physical==2)?blocked[mask][bit]:clear[mask][bit];
        StWorld(1);cod1Actors[0].initialized=init;cod1Actors[0].nativeData.actor.cell0234=mask;
        cod1Actors[0].defaults.pathWords[(0x6f4-0x374)/4]=physical==1?1:physical==3?0x10000:0;cod1Sentients[0].rawGoal.node0040=physical==2?1:0;
        StRequest(0,1u<<bit,0);StExpect(want>=0,want);++readCases;if(want<0)++readRefused;else{++readAccepted;readAllowed+=want;}}
    for(mask=1;mask<8;++mask)for(bit=0;bit<3;++bit)if(mask&(1u<<bit)){cod1ActorRecord_t expected;cod1SentientRecord_t sentient;gentity_t entity;StWorld(1);cod1Actors[0].nativeData.actor.cell0234=6;expected=cod1Actors[0];sentient=cod1Sentients[0];entity=g_entities[MAX_CLIENTS];expected.nativeData.actor.cell0234=mask;StRequest(0,1u<<bit,mask);StExpect(1,1);CHECK(!memcmp(&expected,cod1Actors,sizeof(expected))&&!memcmp(&sentient,cod1Sentients,sizeof(sentient))&&!memcmp(&entity,g_entities+MAX_CLIENTS,sizeof(entity)));++setterCases;}
    CHECK(readCases==192&&readAccepted==156&&readAllowed==60&&readRefused==36&&setterCases==12);
}
static void Boundaries(void){unsigned write,at,fault,i;for(write=0;write<2;++write)for(at=3;at<=4;++at)for(fault=1;fault<ST_FAULTS;++fault){
    StWorld(1);cod1Actors[0].nativeData.actor.cell0234=3;StRequest(0,1,write?5:0);stAt=at;stFault=fault;StExpect(fault==ST_REENTER,1);if(fault==ST_REENTER)CHECK(stNested==1);
    if(write&&fault!=ST_REENTER)CHECK(cod1Actors[0].nativeData.actor.cell0234==3);
    StWorld(1);StRequest(0,1,0);StExpect(1,0);}
    for(i=0;i<18;++i){StWorld(1);StRequest(0,1,0);switch(i){case 0:sq.program=0;break;case 1:sq.runtime=0;break;case 2:sq.catalog=0;break;case 3:sq.call=0;break;
        case 4:sq.now--;break;case 5:sq.bit=8;break;case 6:sq.bit=2;break;case 7:memset(sq.stance,'x',sizeof(sq.stance));break;case 8:sq.stance[0]=0;break;
        case 9:sq.writeMask=8;break;case 10:sq.writeMask=2;break;case 11:r243StanceGameNonce=UINT64_MAX;break;case 12:failAllocation=1;break;
        case 13:cod1Actors[0].nativeDataInitialized=0;break;case 14:cod1Actors[0].alive=0;break;case 15:cod1Actors[0].spatial.busy=1;break;case 16:cod1Actors[0].dobj.busy=1;break;case 17:stScope=0;break;}
        ss=sq;StExpect(0,0);}
    /* A last read buffer callback is outside the GAME snapshot recheck. The
     * fixture admits this injected write; no full Session/VM claim follows. */
    StWorld(1);cod1Actors[0].nativeData.actor.cell0234=1;StRequest(0,1,0);stAt=5;stFault=ST_ACTOR;StExpect(1,1);CHECK(stCallbacks==5);
    StWorld(1);cod1Actors[0].nativeData.actor.cell0234=8;StRequest(0,1,0);StExpect(1,0);
    StWorld(1);StRequest(0,1,0);stanceOut=(R243StanceReply*)&r243StanceGameNonce;{uint64_t before=r243StanceGameNonce;StExpect(0,0);CHECK(r243StanceGameNonce==before);}
    for(i=0;i<3;++i){uint64_t before;StWorld(1);StRequest(0,1,0);before=counts.allocations;STCOUNT(stQueries);
        CHECK(!r243_stance_game_query(NULL,i==0?NULL:&sq,i==1?NULL:&so,errorText,sizeof(errorText),i==2?0:StCurrent,&sq));
        CHECK(so.allowed==123&&!r243StanceGameActive&&!counts.live&&counts.allocations==before);++stanceCases;}
}
static void PathCases(void){unsigned fault;for(fault=0;fault<4;++fault){cod1ActorMotion_t*m;StWorld(1);factoryJumper=1;
    cod1Actors[0].nativeData.actor.cell0234=7;cod1Actors[0].goal.assigned=1;cod1Actors[0].goal.assignment=7;m=&cod1Actors[0].motion;m->active=1;m->assignment=7;m->route.phase=1;m->route.tower.length=1;m->route.cursor=0;
    stFlagsFault=fault;StRequest(0,4,0);StExpect(fault==0,0);if(!fault)CHECK(stFlagsAt==2);}
}
static void StCounters(void){printf("STANCE_COUNTERS {\"allocation_failures\":%" PRIu64 ",\"live\":%" PRIu64 ",\"zero_calls\":%" PRIu64 ",\"zero_bytes\":%" PRIu64 ",\"frame_zero_bytes\":%" PRIu64 ",\"allocations\":%" PRIu64 ",\"frees\":%" PRIu64 ",\"allocated_bytes\":%" PRIu64 ",\"copy_calls\":%" PRIu64 ",\"copy_bytes\":%" PRIu64 ",\"lease_checks\":%" PRIu64 ",\"current_calls\":%" PRIu64 ",\"buffer_checks\":%" PRIu64 ",\"exact_calls\":%" PRIu64 ",\"exact_bytes\":%" PRIu64 ",\"flag_calls\":%" PRIu64 ",\"queries\":%" PRIu64 ",\"accepted\":%" PRIu64 "}\n",counts.allocationFailures,counts.live,counts.zeroCalls,counts.zeroBytes,counts.frameZeroBytes,counts.allocations,counts.frees,counts.allocatedBytes,counts.copyCalls,counts.copyBytes,counts.leaseChecks,counts.currentCalls,counts.bufferChecks,counts.exactCalls,counts.exactBytes,stFlags,stQueries,stAccepted);}
static void Layout(void){printf("STANCE_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"sentient\":%zu,\"lease\":%zu,\"request\":%zu,\"reply\":%zu,\"frame\":%zu,\"actors\":32}\n",sizeof(cod1ActorRecord_t),sizeof(gentity_t),sizeof(cod1SentientRecord_t),sizeof(cod1ActorLease_t),sizeof(sq),sizeof(so),sizeof(R243StanceGameFrame));}
static int StBenchmark(int argc,char**argv){unsigned n,actors,mode,i;uint64_t accepted=0,allowed=0,checksum=0;static const unsigned masks[2][4]={{0,1,3,7},{1,3,7,5}};int(*volatile invoke)(void)=StInvoke;
    if(argc!=5||!(n=Positive(argv[2],10000000))||!(actors=Positive(argv[4],32))||(actors!=1&&actors!=32))return 2;
    if(!strcmp(argv[3],"read"))mode=0;else if(!strcmp(argv[3],"setter"))mode=1;else return 2;
    stObserve=traceEnabled=0;StWorld(actors);memset(&counts,0,sizeof(counts));stQueries=stAccepted=stFlags=0;
    for(i=0;i<n;++i){unsigned actor=i%actors,mask=masks[mode][(i/actors)%4];int ok;if(!mode)cod1Actors[actor].nativeData.actor.cell0234=mask;StRequest(actor,1,mode?mask:0);ok=invoke();accepted+=ok==1;allowed+=so.allowed==1;CHECK(ok==1&&so.allowed==(mode?1:mask!=0)&&cod1Actors[actor].nativeData.actor.cell0234==mask);
        checksum=checksum*UINT64_C(16777619)^(uint64_t)(so.allowed|(mask<<8)|(ok<<16));}
    printf("STANCE_BENCHMARK {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"iterations\":%u,\"mode\":\"%s\",\"actors\":%u,\"accepted\":%" PRIu64 ",\"allowed\":%" PRIu64 ",\"checksum\":%" PRIu64 "}\n",STANCE_CONFIGURATION,STANCE_BUILD_ID,n,argv[3],actors,accepted,allowed,checksum);StCounters();return 0;}
int main(int argc,char**argv){Layout();if(argc>1)return !strcmp(argv[1],"benchmark")?StBenchmark(argc,argv):2;Matrix();Boundaries();PathCases();
    printf("STANCE_RESULT {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"read_cases\":%u,\"read_accepted\":%u,\"read_allowed\":%u,\"read_refused\":%u,\"setter_cases\":%u}\n",STANCE_CONFIGURATION,STANCE_BUILD_ID,stanceCases,readCases,readAccepted,readAllowed,readRefused,setterCases);StCounters();puts("PASS actor stance query");return 0;}

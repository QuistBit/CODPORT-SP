/* Separate CPU baseline. Frozen E20 still owns its semantic --timing mode.
 * This translation unit reuses its actual GAME/registry/public bootstrap, then
 * selects separate counted or CPU-quiet leaf bindings. No authority rewrites. */
#define main StanceSessionSemanticMain
#include "actor_stance_session_test.c"
#undef main
#include "stance_session_bench_build.inc"
#include <errno.h>
#include <stdarg.h>
typedef struct {uint64_t queries,accepted,allowed,certificates,validations,entities,lookups,owners[32];} BenchCounts;
static BenchCounts benchCounts;
static unsigned benchActors,benchQueries,benchMode,benchMarkerCalls;
static uint32_t benchChecksum;
static char benchNames[32][32];
static cod1ActorRecord_t benchBeforeActors[32];
static cod1SentientRecord_t benchBeforeSentients[32];
static gentity_t benchBeforeEntities[32];
#ifdef STANCE_SESSION_CPU_QUIET
#define BCOUNT(field,n) ((void)0)
#else
#define BCOUNT(field,n) (benchCounts.field+=(uint64_t)(n))
#endif
static int BenchPureMap(uint64_t receipt){return receipt==77&&mapLive&&cod1EntityEpoch==77&&cod1EntityReady;}
static int BenchCountedMap(uint64_t receipt){BCOUNT(certificates,1);return BenchPureMap(receipt);}
static int BenchEntity(void*u,const GscEntityRef*e){BCOUNT(entities,1);return EntityValid(u,e);}
static int BenchValidate(void*u,const GscEntityRef*e){const R243StanceHost*h=R243GameStanceHost();(void)u;BCOUNT(validations,1);return h->validate(h->user,e);}
static int BenchQuery(void*u,const R243StanceRequest*q,R243StanceReply*out,char*e,size_t cap,int(*current)(void*),void*ctx){const R243StanceHost*h=R243GameStanceHost();int result;(void)u;
    CHECK(q&&q->entity.slot>=MAX_CLIENTS&&q->entity.slot<MAX_CLIENTS+benchActors);
    CHECK(q->now==(int)(50*(benchCounts.queries/64))&&q->entity.slot==MAX_CLIENTS+benchCounts.queries%benchActors);
    BCOUNT(queries,1);BCOUNT(owners[q->entity.slot-MAX_CLIENTS],1);
    result=h->query(h->user,q,out,e,cap,current,ctx);if(result==1){BCOUNT(accepted,1);if(out->allowed==1)BCOUNT(allowed,1);}return result;}
static int BenchLookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*e,size_t n){unsigned i;(void)u;(void)e;(void)n;BCOUNT(lookups,1);*found=0;
    if(strcmp(field,"targetname"))return 0;for(i=0;i<benchActors;++i)if(!strcmp(name,benchNames[i])){*out=cod1Actors[i].owner;*found=1;return 1;}return 1;}
static int BenchMarker(void*u,const GscEntityRef*e,const float p[3],char*error,size_t n){(void)u;(void)error;(void)n;
    CHECK(EntityValid(NULL,e)&&e->slot==MAX_CLIENTS&&p[0]==(float)benchChecksum&&p[1]==(float)benchQueries&&p[2]==(float)(benchQueries/benchActors));++benchMarkerCalls;return 1;}
static void BenchWorld(unsigned actors){unsigned i;World(1);benchActors=actors;
    for(i=0;i<actors;++i){unsigned slot=MAX_CLIENTS+i;GscEntityRef e=owner;e.slot=slot;
        if(i){cod1Actors[i]=cod1Actors[0];cod1Sentients[i]=cod1Sentients[0];g_entities[slot]=g_entities[MAX_CLIENTS];}
        snprintf(benchNames[i],sizeof(benchNames[i]),"stance_actor_%u",i);g_entities[slot].targetname=benchNames[i];g_entities[slot].s.number=slot;
        cod1EntityGeneration[slot]=1;cod1Actors[i].owner=e;cod1Actors[i].serial=i+1;cod1Actors[i].sentientIndex=i;
        cod1Sentients[i].owner=e;cod1Sentients[i].serial=i+1;cod1Sentients[i].actorIndex=i;
        cod1ActorByEntity[slot]=cod1SentientByEntity[slot]=(unsigned char)(i+1);
    }
    level.num_entities=MAX_CLIENTS+actors;cod1ActorSerial=actors;memcpy(benchBeforeActors,cod1Actors,sizeof(benchBeforeActors));memcpy(benchBeforeSentients,cod1Sentients,sizeof(benchBeforeSentients));
    for(i=0;i<actors;++i)benchBeforeEntities[i]=g_entities[MAX_CLIENTS+i];memset(&benchCounts,0,sizeof(benchCounts));benchMarkerCalls=0;
}
static void Append(char*out,size_t cap,size_t*used,const char*fmt,...){int written;va_list args;va_start(args,fmt);written=vsnprintf(out+*used,cap-*used,fmt,args);va_end(args);CHECK(written>=0&&(size_t)written<cap-*used);*used+=(size_t)written;}
static void BenchScript(char*out,size_t cap,unsigned n,unsigned actors,unsigned mode){unsigned i;size_t used=0;
    Append(out,cap,&used,"main(){a=[];");for(i=0;i<actors;++i)Append(out,cap,&used,"a[%u]=getent(\"stance_actor_%u\",\"targetname\");",i,i);
    Append(out,cap,&used,"sum=0;i=0;o=0;turn=0;batch=0;while(i<%u){end=i+64;while(i<end){",n);
    if(!mode)Append(out,cap,&used,"if(turn%%2==0){v=a[o] isstanceallowed(\"stand\");}else{v=a[o] isstanceallowed(\"prone\");}sum=(sum+v*(o+1))%%65521;");
    else Append(out,cap,&used,"if(turn%%2==0){a[o] allowedstances(\"stand\",\"prone\");v=5;}else{a[o] allowedstances(\"stand\",\"crouch\");v=3;}sum=(sum+v*(o+1))%%65521;");
    Append(out,cap,&used,"i++;o++;if(o==%u){o=0;turn++;}}batch++;if(i<%u){wait 0.05;}}a[0] setorigin((sum,i,turn));}",actors,n);
}
static void BenchCounters(void){unsigned i;printf("STANCE_SESSION_BENCH_COUNTERS {\"queries\":%" PRIu64 ",\"accepted\":%" PRIu64 ",\"allowed\":%" PRIu64 ",\"certificate_calls\":%" PRIu64 ",\"provider_validate_calls\":%" PRIu64 ",\"entity_validate_calls\":%" PRIu64 ",\"lookups\":%" PRIu64 ",\"per_owner_counts\":[",benchCounts.queries,benchCounts.accepted,benchCounts.allowed,benchCounts.certificates,benchCounts.validations,benchCounts.entities,benchCounts.lookups);
    for(i=0;i<benchActors;++i)printf("%s%" PRIu64,i?",":"",benchCounts.owners[i]);puts("]}");}
static int BenchRun(unsigned n,unsigned mode,unsigned actors,unsigned stack){static const char*names[]={"generic_human.atr","animation_rig_gear_trainingjump.atr","animation_rig_wire_trainingjump.atr"};
    GscSessionHost host={1,NULL,Read,Release,Fog};GscEntityHost entities={0};GscEntityAccessHost access={0};GscEntityControlHost controls={0};GscSessionAnimationNamespaceSelection ns={0};R243StanceHost stance;
    GscSession*s=NULL;GscSessionSnapshot view;uint64_t id=0;unsigned i,advances=n/64-1;unsigned char*raw[3]={0};char error[512]={0},source[8192];const char*stage="world";int ok=0;
    BenchWorld(actors);benchQueries=n;benchMode=mode;benchChecksum=(uint32_t)((uint64_t)(n/(2*actors))*(actors*(actors+1)/2)*(mode?8:1)%65521);BenchScript(source,sizeof(source),n,actors,mode);script=source;
    entities.lookup=BenchLookup;entities.setorigin=BenchMarker;controls.setorigin=BenchMarker;stance=*R243GameStanceHost();
#ifdef STANCE_SESSION_CPU_QUIET
    entities.validate=EntityValid;ns.map_certificate.current=BenchPureMap;
#else
    entities.validate=BenchEntity;ns.map_certificate.current=BenchCountedMap;stance.validate=BenchValidate;stance.query=BenchQuery;
#endif
    ns.map_certificate.receipt=77;
#define BSTEP(name,expression) do{stage=name;if(!(expression))goto done;}while(0)
    for(i=0;i<3;++i){raw[i]=Load(names[i],&ns.catalogs[i].atr_size);ns.catalogs[i].atr_bytes=raw[i];}
    stage="create";s=FixtureCreate(&host,&entities,&access,&controls,error,sizeof(error));if(!s)goto done;
    BSTEP("namespace",gsc_session_select_r211_animation_namespace(s,&ns,error,sizeof(error)));for(i=0;i<3;++i){free(raw[i]);raw[i]=NULL;}
    BSTEP("stance",gsc_session_select_r243_stance(s,&stance,error,sizeof(error)));
    BSTEP("program",gsc_session_prepare_program(s,"stance_session.gsc",1,&id,error,sizeof(error)));
    BSTEP("runtime",gsc_session_prepare_runtime(s,id,error,sizeof(error)));if(stack)BSTEP("stack",gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    BSTEP("start",gsc_session_start(s,id,level.time,error,sizeof(error)));
    for(i=0;i<advances;++i){level.time=1000+(int)((i+1)*50);BSTEP("advance",gsc_session_advance(s,id,level.time,error,sizeof(error)));}
    BSTEP("snapshot",gsc_session_snapshot(s,&view));CHECK(view.state==GSC_SESSION_COMPLETED&&!view.error[0]&&!view.active_threads&&view.logical_ms==(int)(50*advances)&&benchMarkerCalls==1&&!r243StanceGameActive);
    for(i=0;i<actors;++i){benchBeforeActors[i].nativeData.actor.cell0234=mode?3:1;
        CHECK(!memcmp(benchBeforeActors+i,cod1Actors+i,sizeof(*cod1Actors))&&!memcmp(benchBeforeSentients+i,cod1Sentients+i,sizeof(*cod1Sentients))&&!memcmp(benchBeforeEntities+i,g_entities+MAX_CLIENTS+i,sizeof(*g_entities)));}
#ifndef STANCE_SESSION_CPU_QUIET
    CHECK(benchCounts.queries==n&&benchCounts.accepted==n&&benchCounts.allowed==(mode?n:n/2)&&benchCounts.lookups==actors&&benchCounts.certificates&&benchCounts.entities&&benchCounts.validations);
    for(i=0;i<actors;++i)CHECK(benchCounts.owners[i]==n/actors);
#endif
    ok=1;
done:
    if(!ok)fprintf(stderr,"stance Session benchmark stage=%s: %s\n",stage,error);
    for(i=0;i<3;++i)free(raw[i]);if(s){char why[384]={0};CHECK(gsc_session_destroy(s,why,sizeof(why)));}CHECK(!r243StanceGameActive);
    if(!ok)return 0;
    printf("STANCE_SESSION_BENCHMARK {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"iterations\":%u,\"mode\":\"%s\",\"actors\":%u,\"vm\":\"%s\",\"accepted\":%u,\"allowed\":%u,\"checksum\":%u,\"owner_turns\":%u,\"advances\":%u,\"logical_ms\":%u,\"marker_calls\":1,\"final_masks\":[",STANCE_BENCH_CONFIGURATION,STANCE_BENCH_BUILD_ID,n,mode?"setter":"read",actors,stack?"stack":"legacy",n,mode?n:n/2,benchChecksum,n/actors,advances,50*advances);
    for(i=0;i<actors;++i)printf("%s%u",i?",":"",cod1Actors[i].nativeData.actor.cell0234);puts("]}");BenchCounters();return 1;
#undef BSTEP
}
static unsigned BenchPositive(const char*s){char*end;unsigned long n;if(!s||!*s||strspn(s,"0123456789")!=strlen(s))return 0;errno=0;n=strtoul(s,&end,10);return !errno&&!*end&&n&&n<=1000000?(unsigned)n:0;}
int main(int argc,char**argv){unsigned n,actors,mode,stack;if(argc==1){for(stack=0;stack<2;++stack)for(mode=0;mode<2;++mode)for(actors=1;actors<=32;actors*=32)CHECK(BenchRun(128,mode,actors,stack));puts("PASS actor stance Session benchmark cells=8");return 0;}
    if(argc!=6||strcmp(argv[1],"benchmark")||!(n=BenchPositive(argv[2]))||n%128||!(actors=BenchPositive(argv[4]))||(actors!=1&&actors!=32))return 2;
    if(!strcmp(argv[3],"read"))mode=0;else if(!strcmp(argv[3],"setter"))mode=1;else return 2;
    if(!strcmp(argv[5],"legacy"))stack=0;else if(!strcmp(argv[5],"stack"))stack=1;else return 2;
    return BenchRun(n,mode,actors,stack)?0:1;}

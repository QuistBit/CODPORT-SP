#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
static int backend,part,reads,releases;
static char source[4096],error[512];
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int observed,active_map,validations;
static const char *path,*extra;
static char answers[512];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 abort();
}
static int EntityValidate(void*u,const GscEntityRef*r){abort();}
static int record(void*u,const GscEntityRef*r,const float*xyz,char*e,size_t cap){abort();}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
static int read_source(void*u,const char*name,GscSessionSource*out,char*e,size_t cap){
    if(!strcmp(name,path))out->data=source;
    else {CHECK(extra&&!strcmp(name,"maps/another.gsc"));out->data=extra;}
    out->size=strlen(out->data);out->token=(void*)out->data;reads++;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==s->data);++releases;}
static int fog(void*u,uint64_t i,int now,const GscFogEvent*v){return 0;}
static int query(void*u,uint64_t i,int now,GscNativeQuery*q,char*e,size_t cap){return 0;}
static int gate(void*u,uint64_t i,int now,int k,int ph,int*enabled,char*e,size_t cap){*enabled=1;return 1;}
static int emit(void*u,uint64_t i,int now,const GscConsoleEvent*v,char*e,size_t cap){
    CHECK(v->kind==GSC_CONSOLE_PRINT&&v->phase==GSC_CONSOLE_ARGUMENT);
    CHECK(v->length==strlen(v->text)&&v->length+observed+2<sizeof(answers));
    memcpy(answers+observed,v->text,v->length);observed+=v->length;
    answers[observed++]=',';answers[observed]=0;return 1;
}
static int draw(void*u,uint64_t i,int now,GscRandomFloatRequest*q,char*e,size_t cap){return 0;}
static int noPose(void*u,const GscEntityRef*r,float*out,char*e,size_t cap){abort();return 0;}
static int noTurn(void*u,const GscEntityRef*r,const float*in,char*e,size_t cap){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*r,const char*n,char*e,size_t c){abort();}

static int prepare(void*u,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){abort();}
static int finish(void*u,const GscActorSpawnTicket*t,int pub,char*e,size_t size){abort();}
static GscSession *running;
static int startup_calls,publish_calls,action;
static char trace[128];
static int startup(void*u,uint64_t id,int now){
    CHECK(running&&id&&now==0&&gsc_session_precache_string_startup(running,id,now));
    CHECK(!gsc_session_precache_string_startup(running,id+1,now));
    CHECK(!gsc_session_precache_string_startup(running,id,now+1));
    ++startup_calls;
    if(action==3)active_map=0;
    return action!=1;
}
static int publish(void*u,uint64_t id,int now,const GscPrecacheStringEvent*v,char*msg,size_t cap){
    CHECK(gsc_session_precache_string_startup(running,id,now));
    CHECK(!now&&v->operation_id==++publish_calls);
    CHECK(v->name[0]&&strlen(v->name)+strlen(trace)+2<sizeof(trace));
    strcat(trace,v->name);strcat(trace,",");
    if(action==4)active_map=0;
    if(action==5)((GscPrecacheStringEvent*)v)->name[0]='!';
    return action!=2;
}
static GscSession *make(void){
 GscSessionPrecacheStringHost strings={NULL,startup,publish};
 GscActorSpawnHost factory={NULL,prepare,finish};

 GscEntityHost entities={NULL,lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,&factory,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    &native,&strings,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int match(uint64_t stamp){++validations;return stamp==77&&active_map;}
extern void compare_cells(void);

static const char* closed="precacheString must be called before any wait";
#define SIB "main(){thread first();thread next();precacheString(\"R\");}" \
    "first(){wait 0.05;print(\"wake\");}next(){precacheString(&\"C\");}"
#define ONE "main(){precacheString(\"X\");}"
#define NEST "main(){thread branch();precacheString(\"D\");}" \
    "branch(){precacheString(\"A\");thread sleep();sync();}" \
    "sync(){precacheString(&\"C\");}sleep(){precacheString(\"B\");wait 0.05;print(\"wake\");}"
static const struct Case {
    const char*src;
    int legacy,action,frames,calls;
    const char*names,*prints,*failure;
} cases[]={
    {ONE,1,0,0,1,"X,","",""},
    {ONE,0,0,0,1,"X,","",""},
    {SIB,1,0,0,0,"","","closed"},
    {SIB,0,0,2,2,"C,R,","wake,",""},
    {NEST,1,0,0,2,"A,B,","","closed"},
    {NEST,0,0,2,4,"A,B,C,D,","wake,",""},
    {"main(){thread first();precacheString(\"R\");}first(){level waittill(\"go\");}",0,0,0,1,"R,","",""},
    {"main(){precacheString(\"X\");wait 0.05;precacheString(\"Y\");}",0,0,2,1,"X,","","closed"},
    {"main(){thread branch();}branch(){wait 0.05;precacheString(\"Y\");}",0,0,2,0,"","","closed"},
    {"main(){thread branch();wait 0.05;}branch(){wait 0.05;precacheString(\"\");}",0,0,2,0,"","","closed"},
    {"main(){precacheString(\"\");precacheString(\"Y\");}",0,0,0,2,"Y,","",""},
    {"main(){thread first();maps\\another::more();}first(){wait 0.05;}",0,0,0,1,"MODULE,","",""},
    {ONE,0,1,0,1,"","","closed"},
    {ONE,0,2,0,1,"X,","","pool host refused"},
    {ONE,0,3,0,1,"","","closed"},
    {ONE,0,4,0,1,"X,","","lease"},
    {ONE,0,5,0,1,"X,","","intent"}
};
static void run(void){
    const struct Case *c=cases+part;
    int legacy=c->legacy;
    uint64_t id=0;
    action=c->action;startup_calls=publish_calls=0;*trace=0;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path="maps/start_test.gsc";extra="more(){precacheString(&\"MODULE\");}";
    strcpy(source,c->src);
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={77,match};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(!gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(!gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(gsc_session_select_sparse_numeric_arrays(s,error,sizeof(error)));
    CHECK(gsc_session_select_r238_array_value_cow(s,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(!gsc_session_select_configured_precache_interval(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    if(!legacy){
        CHECK(gsc_session_select_configured_precache_interval(s,error,sizeof(error)));
        CHECK(!gsc_session_select_configured_precache_interval(s,error,sizeof(error)));
    }
    CHECK(gsc_session_prepare_program(s,path,1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    CHECK(!gsc_session_select_configured_precache_interval(s,error,sizeof(error)));
    CHECK(!gsc_session_precache_string_startup(s,id,0));
    *error=0;running=s;
    int rc=gsc_session_start(s,id,5000,error,sizeof(error));
    for(int j=1;j<=c->frames;j++){
        CHECK(rc);
        uint64_t gen=0;int now=5000+j*50;
        CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
        rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
           gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
    }
    GscSessionTiming t;
    CHECK(!gsc_session_precache_string_startup(s,id,0));
    CHECK(gsc_session_timing(s,&t));
    printf("vm %d case %d old %d status %d state %d checks %d files %d gates %d sends %d names [%s] output [%s] err [%s]\n",
        backend,part,legacy,rc,t.state,validations,reads,startup_calls,publish_calls,trace,answers,error);
    CHECK(!t.busy&&validations&&reads==releases);
    running=NULL;CHECK(gsc_session_destroy(s,NULL,0));
    CHECK(startup_calls==c->calls&&!strcmp(trace,c->names)&&!strcmp(answers,c->prints));
    if(*c->failure)CHECK(!rc&&strstr(error,!strcmp(c->failure,"closed")?closed:c->failure));
    else CHECK(rc);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    compare_cells();
    for(backend=0;backend<2;backend++)
        for(part=0;part<sizeof(cases)/sizeof(cases[0]);part++)run();
    printf("PASS %u\n",(unsigned)(2*sizeof(cases)/sizeof(cases[0])));return 0;
}

int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t e,const void*p,char*b,size_t n){abort();}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t e,const void*p){abort();}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t e,const void*p,int b){abort();}
void G_Printf(const char*f,...){abort();}

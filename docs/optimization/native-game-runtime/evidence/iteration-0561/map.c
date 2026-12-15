#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
int route,limit,burst,passes;
extern void observe(const char*);
extern void audit(int,int,int);
static int backend,part,reads,releases;
static char source[4096],error[512];
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int observed,active_map,validations;
static const char *path,*extra;
static char answers[32768];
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
    observe(v->text);
    memcpy(answers+observed,v->text,v->length);observed+=v->length;
    answers[observed++]=',';answers[observed]=0;return 1;
}
static int draw(void*u,uint64_t i,int now,GscRandomFloatRequest*q,char*e,size_t cap){return 0;}
static int noPose(void*u,const GscEntityRef*r,float*out,char*e,size_t cap){abort();return 0;}
static int noTurn(void*u,const GscEntityRef*r,const float*in,char*e,size_t cap){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*r,const char*n,char*e,size_t c){abort();}

static int prepare(void*u,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){abort();}
static int finish(void*u,const GscActorSpawnTicket*t,int pub,char*e,size_t size){abort();}
static int resource(void*u,uint64_t id,int t,const GscResourceEvent*v,char*e,size_t cap){abort();}
static int item(void*u,uint64_t id,int t,const GscPrecacheItemEvent*v,char*e,size_t cap){abort();}
static GscSession *make(void){
 GscActorSpawnHost factory={NULL,prepare,finish};
 GscSessionResourceHost resources={NULL,resource,resource};
 GscSessionPrecacheItemHost items={NULL,item};

 GscEntityHost entities={NULL,lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,&factory,NULL,&resources,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,&items,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int match(uint64_t stamp){++validations;return stamp==77&&active_map;}



struct Test{int mode,n,timers,waves;const char*error;};
static const struct Test cases[]={
 {2,3,1,1,""},{2,127,0,1,""},{2,128,0,1,""},{2,141,49,1,""},
 {2,255,255,1,""},{2,256,7,1,""},{2,300,49,2,""},
 {1,127,0,1,""},{1,128,0,1,"task limit"},{1,141,49,1,"task limit"},
 {0,127,0,1,""},{0,128,0,1,"task limit"},{3,128,0,1,"task limit"},
 {4,141,49,1,"task directory allocation failed"},
 {5,300,49,1,"task directory allocation failed"},
 {6,3,1,1,"configured main bootstrap map retired"},{1,97,49,1,""},{2,97,49,1,""}
};
static void run(void){
    const struct Test*t=cases+part;
    uint64_t id=0;
    route=t->mode;limit=t->n;burst=t->timers;passes=t->waves;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path="maps/bounds.gsc";extra=NULL;
    sprintf(source,"main(){for(k=0;k<%d;k++){"
        "for(i=0;i<%d;i++)thread worker(i);"
        "print(\"ready\");level notify(\"open\");wait 0.15;}"
        "print(\"done\");}"
        "worker(n){print(\"enter\");if(n<%d)wait 0.05;else level waittill(\"open\");print(\"wake\");}"
        "begin(){}",passes,limit,burst);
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
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,path,1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    int rc=gsc_session_start(s,id,5000,error,sizeof(error));
    for(int j=1;j<=4*passes+1&&rc;j++){
        GscSessionTiming v;CHECK(gsc_session_timing(s,&v));
        if(v.state!=GSC_SESSION_RUNNING)break;
        uint64_t gen=0;int now=5000+j*50;
        CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
        rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
           gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
    }
    GscSessionTiming phase;
    CHECK(gsc_session_timing(s,&phase)&&!phase.busy&&validations&&reads==releases);
    if(*t->error)CHECK(!rc&&strstr(error,t->error)&&phase.state==GSC_SESSION_FAILED);
    else CHECK(rc&&strstr(answers,"done,")&&phase.state!=GSC_SESSION_RUNNING);
    audit(backend,part,rc);
    CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    for(backend=0;backend<2;backend++)
        for(part=0;part<sizeof(cases)/sizeof(cases[0]);part++)run();
    printf("PASS %u\n",(unsigned)(2*sizeof(cases)/sizeof(cases[0])));return 0;
}

int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t e,const void*p,char*b,size_t n){abort();}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t e,const void*p){abort();}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t e,const void*p,int b){abort();}
void G_Printf(const char*f,...){abort();}

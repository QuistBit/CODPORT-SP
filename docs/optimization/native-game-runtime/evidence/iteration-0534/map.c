#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
#include "samples.inc"
static int backend,part,reads,releases;
static char source[4096],error[512];
static const Sample *test;
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int generation,observed,idchecks;
static GscSession *active;
static uint64_t owner;
static int prepares;
extern int validate(const GscEntityRef*);
extern void setup(const Sample*);
extern void step(int);
extern int invoke(GscSession*,uint64_t,const GscActorSpawnRequest*,GscActorSpawnTicket*,int*,char*,size_t);
extern void ledger(void);
extern void verify(void);
static char answers[512];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 CHECK(!strcmp(n,"other")&&!strcmp(k,"targetname"));*found=1;*r=(GscEntityRef){77,144,generation};return 1;
}
static int EntityValidate(void*u,const GscEntityRef*r){idchecks++;return validate(r);}
static int record(void*u,const GscEntityRef*r,const float*xyz,char*e,size_t cap){abort();}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){
    CHECK(!strcmp(path,"maps/session_probe.gsc"));out->data=source;out->size=strlen(source);
    out->token=source;reads++;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==source);++releases;}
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

static int prepare(void*u,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    prepares++;
    CHECK(prepares==1&&q->arg_count==test->argc&&q->wrapper==test->forced);
    return invoke(active,owner,q,t,created,e,size);
}
static int finish(void*u,const GscActorSpawnTicket*t,int pub,char*e,size_t size){abort();}
static GscSession *make(void){
 GscActorSpawnHost factory={NULL,prepare,finish};

 GscEntityHost entities={NULL,lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,&factory,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int match(uint64_t stamp){return stamp==77;}
static void run(void){
    uint64_t id=0;
    test=samples+part;*error=0;reads=releases=0;observed=0;*answers=0;generation=3;idchecks=0;
    int n=snprintf(source,sizeof(source),"%s",test->cmd);
    CHECK(n>0&&n<sizeof(source));
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={77,match};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    prepares=0;active=s;owner=id;
    setup(test);
    int now=5000-50*test->frames;
    int rc=gsc_session_start(s,id,now,error,sizeof(error));
    for(int j=1;j<=test->frames;j++){
        uint64_t gen=0;now+=50;
        CHECK(rc&&!*answers&&!prepares);step(now);
        CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
        rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
            gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
    }
    GscSessionTiming t;
    CHECK(gsc_session_timing(s,&t));
    printf("vm=%d id=%d original=%d frames=%d fault=%d admission=%d status=%d state=%d checks=%d prepared=%d seen=%s ",
        backend,part,test->original,test->frames,test->fault,test->decision,rc,t.state,idchecks,prepares,answers);
    ledger();printf(" reason=%s\n",error);
    CHECK(!t.busy&&prepares==1&&idchecks&&reads==1&&reads==releases);
    if(test->fault)CHECK(!rc&&!*answers&&t.state==GSC_SESSION_FAILED&&*error);
    else if(!test->decision)CHECK(rc&&!strcmp(answers,"null,")&&!*error&&t.state==GSC_SESSION_RUNNING);
    else CHECK(!rc&&!*answers&&t.state==GSC_SESSION_FAILED&&strstr(error,test->decision==2?"optional value":"aitype"));
    verify();
    CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    for(backend=0;backend<2;backend++)for(part=0;part<SAMPLE_COUNT;part++)run();
    printf("PASS %u\n",2*(unsigned)SAMPLE_COUNT);
    return 0;
}

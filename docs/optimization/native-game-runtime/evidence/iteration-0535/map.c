#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
#include "sample.h"
static int backend,part,reads,releases;
static char source[4096],error[512];
static const Sample *test;
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int generation,observed,idchecks;
static uint64_t epoch;
static GscSession *active;
static uint64_t owner;
static int prepares;
extern int validate(const GscEntityRef*);
extern uint64_t setup(const Sample*);
extern void step(int);
extern int invoke(GscSession*,uint64_t,const GscActorSpawnRequest*,GscActorSpawnTicket*,int*,char*,size_t);
extern void bind_actors(GscSessionActorBootstrapHost*);
extern void ledger(void);
extern void verify(void);
static char answers[512];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 CHECK(!strcmp(n,"other")&&!strcmp(k,"targetname"));*found=1;*r=(GscEntityRef){epoch,144,generation};return 1;
}
static int EntityValidate(void*u,const GscEntityRef*r){idchecks++;return validate(r);}
static int record(void*u,const GscEntityRef*r,const float*xyz,char*e,size_t cap){abort();}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){
    static const char module[]="main(){print(\"a\");} precache(){} spawner(){}";
    if(!strcmp(path,"maps/session_probe.gsc"))out->data=source;
    else if(!strcmp(path,"aitype/probe.gsc"))out->data=module;
    else {fprintf(stderr,"unexpected %s\n",path);abort();}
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

static int prepare(void*u,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    prepares++;
    CHECK(prepares==1&&q->arg_count==test->argc&&q->wrapper==test->forced);
    return invoke(active,owner,q,t,created,e,size);
}
extern int finish_ticket(GscSession*,uint64_t,const GscActorSpawnTicket*,int,char*,size_t);
static int finish(void*u,const GscActorSpawnTicket*t,int pub,char*e,size_t size){
    return finish_ticket(active,owner,t,pub,e,size);
}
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
static void run(Sample v){
    uint64_t id=0;
    test=&v;*error=0;reads=releases=0;observed=0;*answers=0;generation=3;idchecks=0;
    int n=snprintf(source,sizeof(source),
        "main(){s=getent(\"other\",\"targetname\");v=s %s(%s);if(isdefined(v)){print(\"born\");}"
        "else{print(\"null\");} wait 0.05;}",v.forced?"stalingradspawn":"dospawn",v.argc?"\"fresh\"":"");
    CHECK(n>0&&n<sizeof(source));
    epoch=setup(test);
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};GscSessionActorBootstrapHost a;
    bind_actors(&a);
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_r203_actor_bootstrap(s,&a,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    prepares=0;active=s;owner=id;
    int rc=gsc_session_start(s,id,5000,error,sizeof(error));
    GscSessionTiming t;
    CHECK(gsc_session_timing(s,&t));
    printf("vm=%d id=%d kind=%d wrapper=%d arg=%d bit8=%d solid=%d flag2=%d rc=%d state=%d prepared=%d seen=%s ",
        backend,part,v.kind,v.forced,v.argc,v.bit8,v.solid,v.evict,rc,t.state,prepares,answers);
    ledger();printf(" reason=%s\n",error);
    CHECK(!t.busy&&prepares==1&&idchecks&&reads==2&&reads==releases);
    if(v.kind==DISABLED||v.kind==FULL_A||v.kind==FULL_S)
        CHECK(rc&&!strcmp(answers,"a,null,")&&!*error&&t.state==GSC_SESSION_RUNNING);
    else {
        CHECK(!rc&&t.state==GSC_SESSION_FAILED&&*error);
        if(v.kind==NORMAL)CHECK(!strcmp(answers,"a,a,"));
        else CHECK(!strcmp(answers,"a,"));
    }
    verify();
    CHECK(gsc_session_destroy(s,NULL,0));
    ++part;
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);setbuf(stderr,NULL);
    for(backend=0;backend<2;backend++){
        for(int m=0;m<2;m++)for(int k=0;k<CASE_COUNT;k++){
            int n=(k<=FORCED_FULL?8:1);
            for(int i=0;i<n;++i){
                Sample v={k,m,i&1,i>>1&1,i>>2&1,k==FORCED_FULL||(k==FULL_S&&(i&1))};
                run(v);
            }
        }
    }
    printf("PASS %u\n",(unsigned)part);
    return 0;
}

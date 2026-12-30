#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
int composed,calls,edges[12],remaining[12];
extern void observe(void);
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
    observe();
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
extern void compare_cells(void);

#define LOAD "x=0;for(i=0;i<8000;i++){x=x+1;}if(x==8000)print(\"ok\");"
#define NEST "main(){print(\"a\");thread branch();print(\"b\");}" \
 "branch(){for(i=0;i<3;i++){thread leaf();}print(\"c\");wait 0.05;print(\"d\");}" \
 "leaf(){i=0;while(i<5){i++;}print(\"k\");}"
#define TIME "main(){print(\"t\");wait 0.05;" LOAD "}"
struct Test{const char*script;int selected,frames;const char*names,*bad;};
static const struct Test cases[]={
    {"main(){print(\"a\");}",0,0,"a,",""},
    {"main(){print(\"a\");}",1,0,"a,",""},
    {"main(){" LOAD "}",0,0,"","instruction budget exceeded"},
    {"main(){" LOAD "}",1,0,"ok,",""},
    {NEST,1,2,"a,k,k,k,c,b,d,",""},
    {"main(){i=0;do{i++;}while(i<3);print(\"x\");}",1,0,"x,",""},
    {"main(){for(i=0;i<8;i++){if(i==2)continue;if(i==6)break;}print(\"x\");}",1,0,"x,",""},
    {TIME,1,2,"t,","instruction budget exceeded"},
    {"main(){thread worker();print(\"r\");}worker(){" LOAD "}",1,0,"ok,r,",""},
    {"main(){for(;;){} }",1,0,"","map initial loop budget exceeded"},
    {"main(){while(1){}}",1,0,"","map initial loop budget exceeded"},
    {"main(){thread work();print(\"done\");}work(){x=0;while(1){x=x+1;}}",1,0,"","instruction budget exceeded"},
    {"main(){for(i=0;i<6;i++)thread worker();print(\"done\");}worker(){" LOAD "}",1,0,NULL,"instruction budget exceeded"},
    {"main(){while(1){}}",0,0,"","instruction budget exceeded"},
};
static void run(void){
    const struct Test*t=cases+part;
    uint64_t id=0;
    calls=0;composed=t->selected;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path="maps/bounds.gsc";extra=NULL;
    sprintf(source,"%s begin(){}",t->script);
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
    for(int j=1;j<=t->frames;j++){
        CHECK(rc);
        uint64_t gen=0;int now=5000+j*50;
        CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
        rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
           gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
    }
    GscSessionTiming phase;
    CHECK(gsc_session_timing(s,&phase));
    printf("vm %d case %d composed %d status %d state %d callbacks %d [%s] err [%s]",
        backend,part,composed,rc,phase.state,validations,answers,error);
    for(int j=0;j<calls;j++)printf(" %d/%d",edges[j],remaining[j]);
    puts("");
    CHECK(!phase.busy&&validations&&reads==releases);
    CHECK(gsc_session_destroy(s,NULL,0));
    if(t->names)CHECK(!strcmp(answers,t->names));
    else CHECK(calls>0&&calls<6&&!strstr(answers,"done"));
    if(*t->bad)CHECK(!rc&&strstr(error,t->bad));
    else CHECK(rc);
    if(part==3)CHECK(edges[0]==8000&&524288-remaining[0]>100000);
    if(part==4){
        int expected[]={0,5,11,17,18,18,-1};
        CHECK(calls==7&&!memcmp(edges,expected,sizeof(expected)));
        for(int j=1;j<6;j++)CHECK(remaining[j]<remaining[j-1]);
    }
    if(part==5)CHECK(edges[0]==2);
    if(part==6)CHECK(edges[0]==6);
    if(part==8)CHECK(edges[0]==8000&&edges[1]==8000&&remaining[1]<remaining[0]);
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

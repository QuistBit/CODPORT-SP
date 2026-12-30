#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
int route;
static int backend,part,reads,releases;
static char source[32768],error[512];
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
#include "grid.inc"
struct Test{int mode,n,hints,timed,copy;const char*error;};
static const struct Test cases[]={
 {0,49,6,1,1,""},{1,49,6,0,1,""},{2,49,6,1,1,""},
 {0,78,5,1,0,""},{1,78,5,0,0,""},{2,78,5,1,0,""},
 {0,78,6,0,0,"R238 array COW container capacity"},{1,78,6,0,0,"R238 array COW container capacity"},
 {2,78,6,0,1,""},{2,95,6,1,1,""},{2,141,6,0,1,""},
 {2,300,6,1,1,""},{2,300,6,0,1,""},{6,49,6,1,1,"configured main bootstrap map retired"}
};
static void run(void){
    const struct Test*t=cases+part;uint64_t id=0;
    route=t->mode;int total=t->n;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path="maps/bounds.gsc";extra=NULL;
    int n=sprintf(source,"main(){");
    for(int k=0;k<total;k++){
        int w=sizes[k%49][0],h=sizes[k%49][1];
        n+=sprintf(source+n,"thread child(%d,%d);",w,h);
    }
    for(int k=0;k<t->hints;k++)
        n+=sprintf(source+n,"level.hints[\"g%d\"][\"label\"]=%d;",k,k);
    if(t->copy)n+=sprintf(source+n,"b=level.hints;b[\"g4\"][\"label\"]=777;"
        "if(b[\"g4\"][\"label\"]!=777)return;");
    n+=sprintf(source+n,"if(level.hints[\"g4\"][\"label\"]!=4)return;"
        "print(\"done\");%s}"
        "child(w,h){a=[];for(i=0;i<w;i++){for(j=0;j<h;j++){a[i][j]=(i,j,3);}}"
        "%s v=a[w-1][h-1];if(v[2]==3)print(\"r\");}begin(){}",
        t->timed?"":"level notify(\"open\");",t->timed?"wait 0.05;":"level waittill(\"open\");");
    CHECK(n>0&&n<sizeof(source));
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
    for(int j=1;j<=5&&rc;j++){
        GscSessionTiming v;CHECK(gsc_session_timing(s,&v));
        if(v.state!=GSC_SESSION_RUNNING)break;
        uint64_t gen=0;int now=5000+j*50;
        CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
        rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
           gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
    }
    GscSessionTiming phase;
    CHECK(gsc_session_timing(s,&phase)&&!phase.busy&&validations&&reads==releases);
    printf("vm %d case %d route %d tasks %d hints %d timer %d copy %d status %d state %d checks %d files %d seen %d err [%s]\n",
        backend,part,route,total,t->hints,t->timed,t->copy,rc,phase.state,validations,reads,observed,error);
    if(*t->error)CHECK(!rc&&!observed&&strstr(error,t->error)&&phase.state==GSC_SESSION_FAILED);
    else{
        CHECK(rc&&!strncmp(answers,"done,",5)&&phase.state!=GSC_SESSION_RUNNING);
        CHECK(observed==5+2*total);
        for(int k=0;k<total;k++)CHECK(!strncmp(answers+5+k*2,"r,",2));
    }
    CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    compare_cells();
    for(backend=0;backend<2;backend++)
        for(part=0;part<sizeof(cases)/sizeof(cases[0]);part++)run();
    puts("PASS 28");return 0;
}
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t e,const void*p,char*b,size_t n){abort();}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t e,const void*p){abort();}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t e,const void*p,int b){abort();}
void G_Printf(const char*f,...){abort();}

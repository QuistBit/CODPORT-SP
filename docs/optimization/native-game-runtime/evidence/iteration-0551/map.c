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
static int match(uint64_t stamp){++validations;return stamp==77&&active_map;}
extern void compare_cells(void);
#include "grid.inc"
static int previous;
static void run(void){
    static const int loads[]={0,128,131,156,184,208,0,131};
    uint64_t id=0;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path="maps/grid_test.gsc";extra=NULL;
    int total=part>=6?95:49;
    int pressured=part>=1&&part<=4;
    int expect=part<6&&(!previous||!pressured);
    int n=sprintf(source,"main(){");
    if(loads[part]){
        n+=sprintf(source+n,
          "for(i=0;i<32;i++){discard=[];discard[0]=i;}"
          "seed=[];seed[0]=41;box=[];box[0]=seed;level.cache=box;thread guard(box);"
          "for(i=32;i<%d;i++){discard=[];discard[0]=i;}"
          "box[0][0]=42;"
          "if(box[0][0]!=42||level.cache[0][0]!=41||seed[0]!=41)print(\"lost\");",
          loads[part]);
    }
    n+=sprintf(source+n,"thread cohort();print(\"done\");}"
        "guard(saved){wait 0.05;if(saved[0][0]==41&&level.cache[0][0]==41)print(\"g\");}"
        "cohort(){");
    for(int k=0;k<total;k++){
        int w=sizes[k%49][0],h=sizes[k%49][1];
        n+=sprintf(source+n,"thread child(%d,%d);",w,h);
    }
    n+=sprintf(source+n,"}child(w,h){a=[];for(i=0;i<w;i++){for(j=0;j<h;j++){a[i][j]=(i,j,3);}}"
        "wait 0.05;v=a[w-1][h-1];if(v[2]==3)print(\"r\");}");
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
    if(rc){
        CHECK(!strcmp(answers,"done,"));
        for(int j=1;j<=2&&rc;j++){
            uint64_t gen=0;int now=5000+j*50;
            CHECK(gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen);
            rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
               gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
            if(j==1)CHECK(rc&&!strcmp(answers,"done,"));
        }
    }
    GscSessionTiming t;
    CHECK(gsc_session_timing(s,&t));
    printf("vm %d case %d load %d grid %d status %d state %d checks %d files %d seen %d err [%s]\n",
        backend,part,loads[part],total,rc,t.state,validations,reads,observed,error);
    CHECK(!t.busy&&validations&&reads==releases);
    CHECK(gsc_session_destroy(s,NULL,0));
    if(expect){
        int offset=loads[part]?7:5;
        CHECK(rc&&observed==offset+2*total);
        if(loads[part]){
            const char *q=strstr(answers,"g,");
            CHECK(q);
            printf("guard %d\n",(int)(q-answers));
        }
        for(int k=0;k<total+!!loads[part];k++){
            const char *q=answers+5+k*2;
            CHECK(!strncmp(q,"r,",2)||!strncmp(q,"g,",2));
        }
    }else CHECK(!rc&&!observed&&(strstr(error,"array container limit")||strstr(error,"R238 array COW container capacity")));
}
int main(int argc,char**argv){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    previous=argc==2&&!strcmp(argv[1],"previous");
    if(!previous)compare_cells();
    for(backend=0;backend<2;backend++)
        for(part=0;part<8;part++)run();
    puts("PASS 16");return 0;
}
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t e,const void*p,char*b,size_t n){abort();}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t e,const void*p){abort();}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t e,const void*p,int b){abort();}
void G_Printf(const char*f,...){abort();}

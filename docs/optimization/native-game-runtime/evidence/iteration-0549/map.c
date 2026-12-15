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
static const char *tests[]={
 "main(){x=3.75;y=0.25;if((int)x==3&&(int)(y-x)==-3&&(int)y==0)print(\"value\");}",
 "main(){x=(55.5,-11.75,7.25);d=(6.0,12.5,2.1);a=(int)(x[0]-d[0])/24;"
 "b=(int)(x[1]-d[1])/24;c=(int)(x[0]-d[0])/24.0;if(a==2&&b==-1&&c>2&&c<2.1)print(\"grid\");}",
 "main(){if((int)7==7&&(int)0==0&&(int)(0-23)==-23)print(\"tag\");}",
 "main(){v=maps\\another::pick(-23.999);if(v==-23)print(\"module\");}",
 "main(){thread child(24.75);print(\"parent\");}"
 "child(v){if((int)v==24)print(\"entry\");wait 0.05;if((int)(0-v)==-24)print(\"resume\");}",
 "main(){v=8.9;wait 0.05;if((int)v==8)print(\"retired\");}",
 "main(){v=\"12\";k=(int)v;print(\"string\");}",
 "main(){v=(1,2,3);k=(int)v;print(\"vector\");}",
 "main(){v=16777218.0;k=(int)v;print(\"range\");}"
};
static const char *expected[]={"value,","grid,","tag,","module,","entry,parent,resume,","","","",""};
static void run(void){
    uint64_t id=0;
    *error=0;reads=releases=0;observed=0;*answers=0;validations=0;active_map=1;
    path=(part&1)?"maps/session_probe.gsc":"maps/different.gsc";
    extra=part==3?"pick(a){return (int)a;}":NULL;
    strcpy(source,tests[part]);
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={77,match};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(!gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(!gsc_session_select_map_source_float(s,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,path,1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    int rc=gsc_session_start(s,id,5000,error,sizeof(error));
    if(part==4||part==5){
        if(!rc||strcmp(answers,part==4?"entry,parent,":""))fprintf(stderr,"early %d %d %s %s\n",part,rc,answers,error);
        CHECK(rc&&!strcmp(answers,part==4?"entry,parent,":""));
        for(int j=1;j<=2&&rc;j++){
            uint64_t gen=0;int now=5000+j*50;if(j==2&&part==5)active_map=0;
            rc=gsc_session_r237_frame_begin(s,id,now,&gen,error,sizeof(error))&&gen&&
                gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
                gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
            if(j==1)CHECK(rc&&!strcmp(answers,part==4?"entry,parent,":""));
        }
    }
    GscSessionTiming t;
    CHECK(gsc_session_timing(s,&t));
    printf("vm %d case %d status %d state %d checks %d files %d seen %s err %s\n",
        backend,part,rc,t.state,validations,reads,answers,error);
    CHECK(!t.busy&&validations&&reads==releases);
    CHECK(gsc_session_destroy(s,NULL,0));
    CHECK(!strcmp(answers,expected[part]));
    if(part<5)CHECK(rc);
    else if(part>5)CHECK(!rc);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    compare_cells();
    for(backend=0;backend<2;backend++)
        for(part=0;part<sizeof(tests)/sizeof(*tests);part++)run();
    puts("PASS 18");return 0;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
#include "sample.h"
static int backend,part,reads,releases;
static char source[4096],error[512];
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int generation,observed,idchecks;
static uint64_t epoch;

extern const GscEntityCollectionHost* collection(void);
extern const GscThreadEntityAuthorityHost* authority(void);
extern void census(void);
extern int load_map(int idx,int mode);
extern int compare_group(int);
extern int validate(const GscEntityRef*);
extern void put_time(int);
extern void change_owner(int);
extern void end_run(void);
extern void counts(void);
static char answers[8192];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 CHECK(!strcmp(n,"player")&&!strcmp(k,"classname"));*found=1;*r=(GscEntityRef){epoch,0,1};return 1;
}
static int EntityValidate(void*u,const GscEntityRef*r){idchecks++;return validate(r);}
static int record(void*u,const GscEntityRef*r,const float*xyz,char*e,size_t cap){abort();}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
int nentities,resources,malformed,firstslot,replay,emitted,boot_ok;
static char modules[32][160],roots[32][128],expected[8192];
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){
    static const char bare[]="main(){}";
    static const char scripted[]="main(){} init(){}";
    if(!strcmp(path,"maps/session_probe.gsc"))out->data=source;
    else if(!strcmp(path,"animscripts/scripted.gsc"))out->data=scripted;
    else if(!strncmp(path,"animscripts/",12))out->data=bare;
    else {
        int i;for(i=0;i<resources;i++)if(!strcmp(roots[i],path))break;
        CHECK(i<resources);out->data=modules[i];
    }
    out->size=strlen(out->data);out->token=(void*)out->data;reads++;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==s->data);++releases;}
static int fog(void*u,uint64_t i,int now,const GscFogEvent*v){return 0;}
static int query(void*u,uint64_t i,int now,GscNativeQuery*q,char*e,size_t cap){return 0;}
static int gate(void*u,uint64_t i,int now,int k,int ph,int*enabled,char*e,size_t cap){*enabled=1;return 1;}
static int emit(void*u,uint64_t i,int now,const GscConsoleEvent*v,char*e,size_t cap){
    CHECK(v->kind==GSC_CONSOLE_PRINT&&v->phase==GSC_CONSOLE_ARGUMENT);
    CHECK(v->length==strlen(v->text)&&v->length+observed+2<sizeof(answers));
    if(v->text[0]=='s'||v->text[0]=='p')++emitted;
    CHECK(now==(!strcmp(v->text,"after")?100:0));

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
    collection(),NULL,&factory,NULL,&resources,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,&items,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}

extern uint64_t G_Cod1EntityMapEpoch(void);
static int map_active(uint64_t n){return n&&n==G_Cod1EntityMapEpoch();}
static int unused_query(void*u,const GscStartOriginRequest*q,GscStartOriginReply*r,char*err,size_t cap,int(*cur)(void*),void*c){abort();}
static void select_map(GscSession*s){
    static unsigned char atr[1024*1024];static size_t size;
    if(!size){
        FILE*f=fopen("../iteration-0418/human.atr","rb");CHECK(f);
        size=fread(atr,1,sizeof(atr),f);CHECK(size&&feof(f)&&!ferror(f));fclose(f);
    }
    GscSessionStartOriginSelection a={0};
    a.generic_human_atr=atr;a.generic_human_atr_size=size;
    a.map_certificate.receipt=G_Cod1EntityMapEpoch();a.map_certificate.current=map_active;
    a.host.query=unused_query;
    CHECK(gsc_session_select_r209_start_origin(s,&a,error,sizeof(error)));
}
static int frame(GscSession*s,uint64_t id,int ms){
    uint64_t gen;put_time(ms);
    CHECK(gsc_session_r237_frame_begin(s,id,ms,&gen,error,sizeof(error)));
    if(!gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error)))return 0;
    return gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
}
static void execute(int j,int mode,int action){
    const Group*g=groups+j;uint64_t id;
    int got,rc;
    error[0]=answers[0]=observed=reads=releases=idchecks=0;
    load_map(g->map,mode);
    got=compare_group(j);
    sprintf(source,"main(){a=getentarray(\"c%d\",\"targetname\");"
        "for(i=0;i<a.size;i++){a[i] thread begin();} print(\"parent\");}"
        "begin(){print(\"before\");wait 0.05; print(\"after\");}",g->group);
    printf("test %d %d %d %d %d\n",backend,j,mode,action,got);
    GscSession*s=make();CHECK(s);select_map(s);
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_entities(s,authority(),error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    CHECK(gsc_session_start(s,id,5000,error,sizeof(error)));
    expected[0]=0;
    for(int k=0;k<got;k++)strcat(expected,"before,");
    strcat(expected,"parent,");
    if(strcmp(answers,expected))fprintf(stderr,"seen %s vs %s\n",answers,expected);
    CHECK(!strcmp(answers,expected));
    CHECK(frame(s,id,5050));
    CHECK(!strcmp(answers,expected));
    change_owner(action);
    rc=frame(s,id,5100);
    if(!action||action==4){
        for(int k=0;k<got;k++)strcat(expected,"after,");
        CHECK(rc&&!strcmp(answers,expected));
    }else{
        CHECK(rc&&got==1&&!strcmp(answers,expected));
    }
    CHECK(!error[0]);
    printf("done %d %d %d %d %d %d %d %d %d\n",backend,j,mode,action,got,rc,idchecks,reads,releases);
    CHECK(reads==releases&&gsc_session_destroy(s,NULL,0));end_run();
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    census();
    int one=-1;
    for(int j=0;j<NGROUP;j++)if(groups[j].count==1)one=j;
    CHECK(one>=0);
    for(backend=0;backend<2;backend++){
        for(int j=0;j<NGROUP;j++){
            execute(j,1,0);++part;
            if(groups[j].windows){execute(j,0,0);++part;}
        }
        for(int a=1;a<=4;a++){execute(one,1,a);++part;}
    }
    counts();printf("PASS %d\n",part);return 0;
}

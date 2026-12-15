#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
static int backend,part,reads,releases;
static char source[4096],error[512];
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
static int generation,observed,idchecks;
static uint64_t epoch;
extern const GscEntityCollectionHost* collection(void);
extern const GscThreadEntityAuthorityHost* authority(void);
extern void put_time(int);
static char answers[8192];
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
    CHECK(now==(!strcmp(v->text,"after")?100:0));

    memcpy(answers+observed,v->text,v->length);observed+=v->length;
    answers[observed++]=',';answers[observed]=0;return 1;
}
static int draw(void*u,uint64_t i,int now,GscRandomFloatRequest*q,char*e,size_t cap){return 0;}
extern const GscEntityHost* entity(void);
extern const GscEntityAccessHost* accessors(void);
extern const GscSpatialNativeHost* spatial(void);
extern void exercise(void);
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int unused(void*u,const GscEntityRef*r,const float*xyz,char*e,size_t cap){abort();}
static int prepare(void*u,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){abort();}
static int finish(void*u,const GscActorSpawnTicket*t,int pub,char*e,size_t size){abort();}
static int resource(void*u,uint64_t id,int t,const GscResourceEvent*v,char*e,size_t cap){abort();}
static int item(void*u,uint64_t id,int t,const GscPrecacheItemEvent*v,char*e,size_t cap){abort();}
static GscSession *make(void){
 GscActorSpawnHost factory={NULL,prepare,finish};
 GscSessionResourceHost resources={NULL,resource,resource};
 GscSessionPrecacheItemHost items={NULL,item};

 GscEntityControlHost controls={0};controls.setorigin=unused;
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 return gsc_session_create_with_dynamic_randomfloat(&host,entity(),accessors(),&controls,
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
void sessions(void){
    for(backend=0;backend<2;backend++){
        error[0]=answers[0]=observed=reads=releases=0;
        put_time(5000);
        strcpy(source,"main(){a=getent(\"sample\",\"targetname\");b=getent(\"probe\",\"targetname\");"
            "a thread child(b);print(\"parent\");}"
            "child(b){if(b istouching(self) && self istouching(b))print(\"before\");"
            "wait 0.05; if(self istouching(b))print(\"after\");}");
        GscSession*s=make();CHECK(s);uint64_t id;
        GscPlayerNativeHost p={NULL,player};
        CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
        CHECK(gsc_session_select_r198_spatial_natives(s,spatial(),error,sizeof(error)));
        select_map(s);
        CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
        CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
        CHECK(gsc_session_select_r243_thread_entities(s,authority(),error,sizeof(error)));
        CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
        CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
        if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
        CHECK(gsc_session_start(s,id,5000,error,sizeof(error)));
        CHECK(!strcmp(answers,"before,parent,"));
        CHECK(frame(s,id,5050)&&!strcmp(answers,"before,parent,"));
        CHECK(frame(s,id,5100)&&!strcmp(answers,"before,parent,after,"));
        CHECK(reads==releases&&gsc_session_destroy(s,NULL,0));++part;
    }
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);setvbuf(stderr,NULL,_IONBF,0);
    exercise();CHECK(part==30);printf("PASS %d\n",part);return 0;
}

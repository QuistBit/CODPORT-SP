#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.h"
#include "samples.inc"
static int backend,part,reads,releases;
static char source[2048],error[512];
static const Sample *test;
#define CHECK(b) do{if(!(b)){fprintf(stderr,"vm=%d case=%d line=%d %s %s\n",backend,part,__LINE__,#b,error);exit(2);}}while(0)
int get_id(int,GscEntityRef*);
int current_id(const GscEntityRef*);
int choose(GscSession *,char *,size_t);
void begin(int);
void verify(int);
void retirement(void);

int actual_lookup(const char*,const char*,GscEntityRef*,int*,char*,size_t);
int exposed_id(const GscEntityRef*);
void tick(int);
static int flow;
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
    CHECK(!strcmp(k,"targetname")||!strcmp(k,"classname"));
    if(!strcmp(n,"other")){*found=1;return get_id(145,r);}
    if(!strcmp(n,"car")||!strcmp(n,"script_vehicle_corpse")){
        int rc=actual_lookup(n,k,r,found,e,cap);
        CHECK(rc&&*found&&r->slot==144&&r->generation==4&&r->epoch==77&&exposed_id(r)&&!current_id(r));
        return 1;
    }
    CHECK(n[0]=='s'&&strlen(n)==2&&n[1]>='0'&&n[1]<='9');
    flow=10*flow+(n[1]-'0');*found=0;memset(r,0,sizeof(*r));return 1;
}
static int EntityValidate(void*u,const GscEntityRef*r){return exposed_id(r);}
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
static int gate(void*u,uint64_t i,int now,int k,int ph,int*enabled,char*e,size_t cap){return 0;}
static int emit(void*u,uint64_t i,int now,const GscConsoleEvent*v,char*e,size_t cap){return 0;}
static int draw(void*u,uint64_t i,int now,GscRandomFloatRequest*q,char*e,size_t cap){return 0;}
static int noPose(void*u,const GscEntityRef*r,float*out,char*e,size_t cap){abort();return 0;}
static int noTurn(void*u,const GscEntityRef*r,const float*in,char*e,size_t cap){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*r,const char*n,char*e,size_t c){abort();}

static GscSession *make(void){

 GscEntityHost entities={NULL,lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int match(uint64_t stamp){return stamp==77;}
static void run(void){
    uint64_t id=0;
    test=samples+part;*error=0;reads=releases=0;
    flow=0;
    const char *entry=test->fault==11?"v delete();":test->remote?"o thread fire(v);":"v thread fire(v);";
    int n=snprintf(source,sizeof(source),
    "first(){self waittill(\"death\");x=getent(\"s1\",\"targetname\");}"
    "second(){self waittill(\"death\");x=getent(\"s2\",\"targetname\");}"
    "cancel(){self endon(\"death\");self waittill(\"death\");x=getent(\"s3\",\"targetname\");}"
    "other(v){v waittill(\"death\");x=getent(\"s6\",\"targetname\");}"
    "external(v){v waittill(\"other\");x=getent(\"s7\",\"targetname\");}"
    "fire(v){v endon(\"death\");v freevehicle();x=getent(\"s5\",\"targetname\");if(!isdefined(v))x=getent(\"s8\",\"targetname\");wait 0.05;x=getent(\"s9\",\"targetname\");}"
    "main(){v=spawnVehicle(\"xmodel/c47\",\"car\",\"C47\",(2,3,4),(1,2,3));o=getent(\"other\",\"targetname\");"
    "v thread first();v thread cancel();o thread other(v);o thread external(v);v thread second();%s"
    "%s%s wait 0.2;}",entry,test->fault==11?"":"b=getent(\"car\",\"targetname\");c=getent(\"script_vehicle_corpse\",\"classname\");",
    test->held?"d=spawnVehicle(\"xmodel/c47\",\"next\",\"C47\",(0,1,2),(4,5,6));":"");
    CHECK(n>0&&n<sizeof(source));
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={77,match};
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(choose(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    begin(part);
    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    if(rc)for(int frame=1;frame<=2;frame++){
        uint64_t gen=0;tick(17050+50*frame);
        CHECK(gsc_session_r237_frame_begin(s,id,17050+50*frame,&gen,error,sizeof(error)));
        CHECK(gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error)));
        CHECK(gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error)));
    }
    GscSessionTiming t;
    CHECK(gsc_session_timing(s,&t));
    printf("vm=%d id=%d status=%d ok=%d state=%d flow=%d reason=%s\n",backend,part,rc,test->ok,t.state,flow,error);
    CHECK(rc==test->ok&&!t.busy&&t.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
    CHECK(reads==1&&reads==releases);
    if(rc)CHECK(flow==(test->fault==11?6:(test->remote?5869:586)));
    verify(rc);CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    for(backend=0;backend<2;backend++)for(part=0;part<SAMPLE_COUNT;part++)run();
    retirement();
    printf("PASS %u\n",2*(unsigned)SAMPLE_COUNT);
    return 0;
}

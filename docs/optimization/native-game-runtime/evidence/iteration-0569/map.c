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
extern void check_name(const char*line);
extern int start_exact(GscSession*,uint64_t,char*,size_t);
static int exact;
extern int validate(const GscEntityRef*);
extern uint64_t setup(const Sample*);
extern void script_event(const char*);
extern void put_time(int);
extern int get_pin(GscSession*,uint64_t);
extern void released(void);
extern int invoke(GscSession*,uint64_t,const GscActorSpawnRequest*,GscActorSpawnTicket*,int*,char*,size_t);
extern void bind_actors(GscSessionActorBootstrapHost*);
extern void ledger(void);
extern void verify(void);
static char answers[8192];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 if(!strcmp(n,"first")||!strcmp(n,"second")){*found=1;*r=(GscEntityRef){epoch,!strcmp(n,"first")?154:155,4};return 1;}
 if(!strcmp(n,"subject")){*found=1;*r=(GscEntityRef){epoch,143,3};return 1;}
 if(!strcmp(n,"source")){*found=1;*r=(GscEntityRef){epoch,142,3};return 1;}
 if(!strcmp(n,"script_model")){CHECK(!strcmp(k,"classname"));*found=1;*r=(GscEntityRef){epoch,156,7};return 1;}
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
    if(exact){check_name(v->text);exact=0;return 1;}
    if(!strcmp(v->text,"anim"))exact=1;
    if(v->length==3&&(v->text[0]=='s'||v->text[0]=='p')&&
       v->text[1]>='0'&&v->text[1]<='9'&&v->text[2]>='0'&&v->text[2]<='9')++emitted;
    script_event(v->text);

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
static int same_map(uint64_t n){return epoch==n;}
static int same_root(void*u,uint64_t n,uint64_t r){return epoch==n&&r==epoch+10000;}
static int sparse;
static void run(int n,int nr,int from_bsp,int fault){
    uint64_t id=0;Sample v={0};v.split=1;
    test=&v;*error=0;reads=releases=0;observed=0;*answers=0;generation=3;idchecks=0;
    nentities=n;resources=nr;malformed=fault;replay=from_bsp;firstslot=142;
    emitted=boot_ok=0;
    int seen[32]={0},at=0;
    const char*body="";
    switch(fault){
    case UNSET_MAX:body="m=p.maxhealth;";break;
    case BAD_VALUE:body="p.maxhealth=\"88\";";break;
    case BAD_HEALTH:body="p.health=0;";break;
    case AS_ACTOR:body="m=p.accuracy;";break;
    case H_FLOAT:body="p.health=19.75; p.maxhealth=-4.5; if(p.health==19 && p.maxhealth==-4) print(\"yes\");";break;
    default:body="level.player=p; level.player.maxhealth=level.player.health; print(\"gate\"); if(level.player.maxhealth==33) print(\"yes\");";break;
    }
    sprintf(source,"main(){p=getent(\"player\",\"classname\"); %s print(\"done\"); wait 0.05;}",body);
    if(!fault){
        sprintf(source,"main(){p=getent(\"player\",\"classname\"); m=getent(\"script_model\",\"classname\"); "
            "a=getent(\"first\",\"targetname\");b=getent(\"second\",\"targetname\");c=getent(\"source\",\"targetname\");"
            "if(a.classname==\"trigger_multiple\"&&b.classname==\"trigger_multiple\"){print(\"anim\");print(a.script_animname);print(\"anim\");print(b.script_animname);}"
            "if(c.count==3){c.count=11;if(c.count==11)print(\"live\");}"
            "if(c.script_health==3&&c.script_delay==1.5&&c.script_friendname==\"CaseFriend\"){"
            "level.groups[c.script_health][0]=c;level.groups[c.script_health][0].drophealth=true;"
            "if(c.drophealth){c.script_health=4;if(c.script_health==4)print(\"declared\");}}"
            "t=getent(\"subject\",\"targetname\");"
            "if(!isdefined(t.script_noteworthy)&&t.export==\"82\")print(\"absent\");"
            "if(c.SCRIPT_NOTEWORTHY==\"CaseTag\"&&c.export==\"71\")print(\"captured\");"
            "if(isdefined(t.script_radius))t.goalradius=t.script_radius;else t.goalradius=512;"
            "if(isdefined(t.model)&&t.MODEL==\"xmodel/Case193\")print(\"actormodel\");"
            "if(!isdefined(t.anim_pose))print(\"unset\");"
            "t.anim_pose=\"stand\";if(t.ANIM_POSE==\"stand\")print(\"standing\");"
            "t.anim_Pose=\"crouch\";if(t.anim_pose==\"crouch\")print(\"seated\");"
            "p.threatbias=-150;t.threatbias=37.875;"
            "if(p.ThreatBias==-150&&t.threatbias==37)print(\"bias\");"
            "if(t.GoalRadius==512.0)print(\"default\");"
            "t.script_radius=0;if(isdefined(t.script_radius))t.goalradius=t.script_radius;else t.goalradius=512;"
            "if(t.goalradius==4.0)print(\"floor\");"
            "t.script_radius=16.25;t.goalradius=t.script_radius;"
            "if(t.goalradius==16.25)print(\"override\");"
            "if(isdefined(m.model)&&m.model==\"xmodel/Case156\")print(\"model\"); %s print(\"done\"); wait 0.05;}",body);
    }
    if(sparse)sprintf(source,"main(){c=getent(\"source\",\"targetname\");"
        "if(c.script_health==3)print(\"declared\");level.groups[c.script_health][0]=c;print(\"done\");}");
    for(int i=0;i<nr;i++){
        sprintf(roots[i],"aitype/probe%02d.gsc",i);
        sprintf(modules[i],"main(){print(\"a\");} precache(){print(\"p%02d\");} spawner(){print(\"s%02d\");%s}",i,i,
          "");
    }
    for(int i=0;i<n;i++){
        int r=asset_for(i);CHECK(r>=0&&r<nr);
        if(firstslot+i!=143)at+=sprintf(expected+at,"s%02d,",r);
        if(!seen[r]){at+=sprintf(expected+at,"p%02d,",r);seen[r]=1;}
    }
    CHECK(at+170<sizeof(expected));strcpy(expected+at,!fault?"a,anim,anim,live,declared,absent,captured,actormodel,unset,standing,seated,bias,default,floor,override,model,gate,yes,done,":fault==H_FLOAT?"a,yes,done,":"a,gate,yes,done,");
    printf("test %d %d %d %d %d\n",backend,n,nr,replay,fault);
    epoch=setup(test);
    GscSession *s=make();CHECK(s);
    GscPlayerNativeHost p={NULL,player};GscSessionActorBootstrapHost a;
    bind_actors(&a);
    if(!fault){extern void link_count(GscSession*,GscSessionActorBootstrapHost*);link_count(s,&a);}
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    if(!fault&&!sparse){
        CHECK(gsc_session_select_sparse_numeric_arrays(s,error,sizeof(error)));
        CHECK(gsc_session_select_r233_owned_numeric_delete(s,error,sizeof(error)));
        CHECK(gsc_session_select_r238_array_value_cow(s,error,sizeof(error)));
    }
    CHECK(gsc_session_select_r203_actor_bootstrap(s,&a,error,sizeof(error)));
    GscSessionNodeScriptSelection sel={0};
    sel.map_certificate.receipt=epoch;sel.map_certificate.current=same_map;
    sel.scripts.count=1;strcpy(sel.scripts.names[0],"step");
    CHECK(gsc_session_select_node_scripts(s,&sel,error,sizeof(error)));
    GscSessionScriptRootsPlan roots={0};
    roots.epoch=epoch;roots.receipt=epoch+10000;roots.current=same_root;
    strcpy(roots.mapname,"session_probe");
    CHECK(gsc_session_select_script_roots(s,&roots,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&id,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    prepares=0;active=s;owner=id;
    CHECK(get_pin(s,id));
    if(v.split)CHECK(gsc_session_construct_actors(s,id,error,sizeof(error)));
    put_time(5000-50*v.late);
    int rc=!fault?start_exact(s,id,error,sizeof(error)):gsc_session_start(s,id,5000-50*v.late,error,sizeof(error));
    GscSessionTiming t;CHECK(gsc_session_timing(s,&t));CHECK(!t.busy&&reads==releases);
    if(sparse){
        CHECK(boot_ok&&emitted==n+nr-1&&!rc&&t.state==GSC_SESSION_FAILED);
        CHECK(!strcmp(answers,"s00,p00,a,declared,")&&strstr(error,"sparse numeric array writes are unsupported"));
        printf("sparse %d refused index=3\n",backend);
        CHECK(gsc_session_destroy(s,NULL,0));released();++part;return;
    }
    if(!boot_ok||(!rc&&(!fault||fault==H_FLOAT)))fprintf(stderr,"failed fault=%d boot=%d rc=%d text=%.120s reason=%.250s\n",fault,boot_ok,rc,answers,error);
    CHECK(boot_ok&&emitted==n+nr-1);
    if(!fault||fault==H_FLOAT){
        CHECK(rc&&!strcmp(answers,expected));
        printf("ok %d %d %s\n",backend,fault,answers);
    }else{
        CHECK(!rc&&*error&&t.state==GSC_SESSION_FAILED);
        CHECK(!strstr(answers,"done,")&&!strstr(answers,"yes,"));
        printf("refused %d %d %s\n",backend,fault,answers);
    }
    snapshot_fields();
    if(fault==H_FLOAT){extern void bias_lifetime(int);bias_lifetime(backend);}
    if(!fault){extern void test_models(int);test_models(backend);test_fields(backend);}
    CHECK(gsc_session_destroy(s,NULL,0));released();
    if(!fault){extern void pose_retirement(int);pose_retirement(backend);}
    ++part;
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);setbuf(stderr,NULL);
    for(backend=0;backend<2;backend++)for(int i=0;i<H_LIMIT;i++)run(2,1,0,i);
    sparse=1;for(backend=0;backend<2;backend++)run(2,1,0,0);
    {extern void source_samples(void);source_samples();}
    printf("PASS registered=%d\n",part);return 0;
}

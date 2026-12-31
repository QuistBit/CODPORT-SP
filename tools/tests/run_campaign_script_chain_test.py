"""Run linked synthetic GSC modules against the actual campaign VM and event bridge."""
from pathlib import Path
import argparse
import subprocess
import tempfile

from run_campaign_vehicle_event_test import CAMPAIGN, stage

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
DISPLAY = r"""
/* Isolate the campaign console branch without booting the turret,
 * animation and random-number hosts of the full map profile. */
void campaign_display(GscProgram*g){g->r232_source_float_selected=1;}
"""
WORLD = r"""
#include "gsc_fixture.c"
#include <assert.h>
""" + DISPLAY + r"""

void check_world_fields(GscRuntime*r,uint64_t epoch){
    static const char *const registered[]={
        "Origin","Angles","Target","TargetName","Enemy","Grenade",
#include "gsc_entity_native_fields.inc"
    };
    Value old,next,v,wrong,clear={0};
    assert(sizeof(registered)/sizeof(registered[0])==90);
    assert(!r->executing_task&&!r->error[0]&&r->world_cached);
    assert(world_object(r,epoch,&old)&&!world_object(r,epoch+1,&next));
    assert(state_field_read(r,&old,"tally",1,&v)&&v.kind==V_NUMBER&&v.number==99);
    assert(state_field_index(r,&old,"spare")<0);
    world_directory_retire(r);
    assert(world_object(r,epoch,&next)&&old.object!=next.object);
    assert(state_field_read(r,&next,"tally",1,&v)&&v.kind==V_UNDEFINED);
    assert(state_field_write(r,&next,"tally",&old,1));
    assert(state_field_read(r,&next,"tally",1,&v)&&v.kind==V_STRUCT&&v.object==old.object);
    assert(state_field_read(r,&v,"tally",1,&wrong)&&wrong.kind==V_NUMBER&&wrong.number==99);
    assert(state_field_write(r,&next,"tally",&clear,1)&&state_field_index(r,&next,"tally")<0);
    assert(state_field_write(r,&next,"tally",&clear,1)&&state_field_index(r,&next,"tally")<0);
    /* Independent refusal checks after the final script bucket. */
    for(int i=0;i<90;i++){
        assert(!state_field_read(r,&old,registered[i],1,&v)&&strstr(r->error,"registered WORLD"));
        r->error[0]=0;
        assert(!state_field_write(r,&next,registered[i],&old,1)&&strstr(r->error,"registered WORLD"));
        r->error[0]=0;
        assert(state_field_index(r,&next,registered[i])<0);
    }
    wrong=old;wrong.object_token++;
    assert(!state_field_read(r,&wrong,"tally",1,&v)&&strstr(r->error,"token"));
    r->error[0]=0;
    assert(!state_field_write(r,&wrong,"tally",&clear,1)&&strstr(r->error,"token"));
    r->error[0]=0;
    assert(!state_receiver(r,&old,1)&&strstr(r->error,"class authority"));
    r->error[0]=0;
    assert(state_field_read(r,&old,"tally",1,&v)&&v.kind==V_NUMBER&&v.number==99);
}
"""

CHECK = r"""
/* Linked event and timed-wait tests for the active campaign VM. */
#include "gsc_fixture.h"
#include "gsc_world_event.h"
#include "gsc_damage_command.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    GscProgram *program;
    GscRuntime *vm;
    char why[1024];
    int calls[512], count;
    int gates, events;
    int reads,inline_origin,display;
} Trial;
void campaign_display(GscProgram*);

void __cdecl G_Printf(const char *fmt,...) { (void)fmt; }
static const GscEntityRef source = {44, 71, 3}, actor = {44, 541, 7}, truck = {44,649,7};
static int staleTruck;
static int same(const GscEntityRef *a,const GscEntityRef *b) {
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static void check(Trial *t, int ok, const char *what) {
    if (!ok) {
        fprintf(stderr,"%s: %s %s\n",what,t->why,t->vm?gsc_runtime_error(t->vm):"");
        exit(1);
    }
}
static int alive(void *context,const GscEntityRef *ref) {
    return same(ref,&source)||same(ref,&actor)||(!staleTruck&&same(ref,&truck));
}
static int fog(void *context,const GscFogEvent *value) { return 0; }
static int lookup(void *ctx,const char *name,const char *key,GscEntityRef *out,
                  int *found,char *why,size_t cap) {
    *found=!strcmp(key,"targetname")&&(!strcmp(name,"source")||!strcmp(name,"actor"));
    if(*found)*out=!strcmp(name,"source")?source:actor;
    if(!strcmp(key,"targetname")&&!strcmp(name,"truck")){*found=1;*out=truck;}
    return 1;
}
static int record(void *user,const GscEntityRef *target,const float xyz[3],char *why,size_t cap) {
    Trial *t=user;
    assert(same(target,&actor)&&t->count<512&&xyz[1]==0&&xyz[2]==0);
    t->calls[t->count++]=(int)xyz[0];
    return 1;
}
static int map_current(uint64_t id) {return id==91||id==actor.epoch;}
static int current(void *user) {return ((Trial*)user)->vm!=NULL;}
static int read_origin(void *user,const GscEntityRef *ref,float out[3],char *why,size_t cap){
    Trial *t=user;
    assert(same(ref,&actor)||same(ref,&source));
    t->reads++;
    out[0]=32;out[1]=0;out[2]=0;
    return 1;
}
static int command(void*,const GscDamageRequest*,GscDamageGate,uintptr_t);
static int shot_request(void*,const GscShotRequest*,GscShotGate,uintptr_t,char*,size_t);
static int shots,shared_formals;
static int no_query(void*u,const GscVehicleNodeQuery*q,GscVehicleNodeRef*r,size_t n,size_t*c,int*d,char*e,size_t s,int(*f)(void*),void*p){abort();return 0;}
static int no_node(void*u,const GscVehicleNodeRef*r,int t,int*l,char*e,size_t n,int(*f)(void*),void*p){abort();return 0;}
static int no_read(void*u,const GscVehicleNodeRef*r,const char*k,int t,GscVehicleNodeField*out,char*e,size_t n,int(*f)(void*),void*p){abort();return 0;}
static int no_control(void*u,const GscVehicleMethodRequest*q,char*e,size_t n,int(*f)(void*),void*p){abort();return 0;}
static int gate(void*u,int now,int kind,int phase,int*on,char*e,size_t size){
    Trial*t=u;
    check(t,kind==GSC_CONSOLE_PRINTLN&&phase==(t->gates%2?GSC_CONSOLE_GATE_ARGUMENTS:GSC_CONSOLE_GATE_ENTRY),"gate order");
    t->gates++;*on=1;return 1;
}
static int display_event(void*u,int now,const GscConsoleEvent*v,char*e,size_t size){
    Trial*t=u;
    int index=t->events%4, resumed=t->events>=4;
    if(t->display==2){
        const char*text=index==0?"lost [undefined]":index==1?"undefined":"\n";
        check(t,t->events<4&&v->kind==GSC_CONSOLE_PRINTLN&&t->gates==2,"diagnostic dispatch");
        check(t,v->argument_index==(index==3?-1:index),"argument order");
        if(index==2)check(t,v->phase==GSC_CONSOLE_ENTITY&&same(&v->entity,&actor),"live argument");
        else check(t,v->phase==(index==3?GSC_CONSOLE_NEWLINE:GSC_CONSOLE_ARGUMENT)&&
                   v->length==strlen(text)&&!strcmp(text,v->text),"missing argument text");
        t->events++;return 1;
    }
    check(t,t->events<8&&v->kind==GSC_CONSOLE_PRINTLN&&t->gates==(resumed?4:2),"println dispatch");
    if(!index){
        check(t,v->phase==GSC_CONSOLE_ENTITY&&v->argument_index==0&&same(&v->entity,&actor)&&
            !v->length&&!v->text[0],"entity event");
    }else{
        const char*text=index==3?"\n":index==2?"ready":resumed?" resumed ":" waiting ";
        check(t,v->phase==(index==3?GSC_CONSOLE_NEWLINE:GSC_CONSOLE_ARGUMENT)&&!v->entity.epoch&&
            v->argument_index==(index==3?-1:index)&&v->length==strlen(text)&&!strcmp(text,v->text),"text event");
    }
    t->events++;return 1;
}
static void start_case(Trial*t,int stack,int composed,const char*main,const char*listener,const char*helper,int display){
    GscConsoleHost console={t,gate,NULL,display_event};
    GscEntityHost entities={t,lookup,record,alive};
    GscEntityAccessHost access={0};
    GscDamageHost driver={t,command};
    GscShotHost shot={t,shot_request};
    GscEntityControlHost controls={0};
    GscMapExecutionCertificate map={44,map_current};
    memset(t,0,sizeof(*t));
    t->display=display;
    controls.user=t;controls.setorigin=record;
    access.user=t;access.getorigin=read_origin;
    t->program=gsc_program_create_with_structs();
    check(t,t->program!=NULL,"program");
    GscProgram*g=t->program;
    check(t,gsc_program_select_damage(g)&&gsc_program_select_endon(g)&&gsc_program_select_waittillmatch(g)&&
          gsc_program_select_owned_wait_delivery(g)&&gsc_program_select_r237_frame_buckets(g)&&
          gsc_program_select_r243_thread_start(g)&&gsc_program_select_r243_same_bucket_wait(g),"program options");
    if(display)check(t,gsc_program_select_console_int32_display(g),"console selector");
    if(shared_formals)check(t,!gsc_program_select_shared_entity_formals(g)&&
        gsc_program_select_local_identifier_case(g)&&gsc_program_select_shared_entity_formals(g)&&
        !gsc_program_select_shared_entity_formals(g),"shared formals");
    if(shots==2)check(t,gsc_program_select_vehicle_nodes(g)&&gsc_program_select_vehicle_methods(g),"vehicle selector");
    if(shots)check(t,gsc_program_select_magicbullet(g)&&!gsc_program_select_magicbullet(g),"shot selector");
    check(t,gsc_module_compile(g,"maps/caller",main,t->why,sizeof(t->why)),"caller");
    check(t,gsc_module_compile(g,"shared/listener",listener,t->why,sizeof(t->why)),"listener");
    check(t,gsc_module_compile(g,"shared/helper",helper,t->why,sizeof(t->why)),"helper");
    check(t,gsc_module_compile(g,"shared/record",
          "preload(){}emit(i){e=getent(\"actor\",\"targetname\");e setorigin((i,0,0));}",
          t->why,sizeof(t->why)),"record");
    check(t,gsc_program_link_with_structs(g,"maps/caller",t->why,sizeof(t->why)),"link");
    t->vm=gsc_runtime_new_with_structs(g,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,NULL,NULL,NULL,display?&console:NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,t->why,sizeof(t->why));
    check(t,t->vm!=NULL,"runtime");
    GscRuntime*r=t->vm;
    check(t,gsc_runtime_select_damage(r,&driver)&&gsc_runtime_select_endon(r)&&gsc_runtime_select_waittillmatch(r)&&
          gsc_runtime_select_owned_wait_delivery(r)&&gsc_runtime_select_r237_frame_buckets(r)&&
          gsc_runtime_select_r243_thread_start(r)&&gsc_runtime_select_r243_same_bucket_wait(r),"runtime options");
    if(shots==2){
        GscVehicleNodeHost nodes={NULL,no_query,no_node,no_read};
        GscVehicleMethodHost vehicle={NULL,no_control,NULL};
        check(t,gsc_runtime_select_vehicle_nodes(r,&nodes)&&gsc_runtime_select_vehicle_methods(r,&vehicle),"vehicle host");
    }
    if(shots)check(t,gsc_runtime_select_magicbullet(r,&shot)&&!gsc_runtime_select_magicbullet(r,&shot),"shot host");
    if(display)check(t,gsc_runtime_select_console_int32_display(r),"console host");
    if(stack)check(t,gsc_runtime_select_stack_vm(r,t->why,sizeof(t->why)),"stack");
    if(display==2||display==3)campaign_display(g);
    if(display>=3){
        check(t,!gsc_start_with_map(r,&map,current,t)&&gsc_runtime_error(r)[0]&&
              !t->events&&!t->gates&&!t->reads&&!t->count,"ordinary evaluation must fail");
        gsc_runtime_free(r);gsc_program_free(g);
        return;
    }
    if(composed){
        GscResourceBootstrapEntry entry={"shared/record","preload",map};
        GscResourceBootstrapResult result;
        check(t,gsc_start_resource_hooks(r,&entry,1,&result,t->why,sizeof(t->why))&&
              result.attempted==1,"resource bootstrap");
        check(t,gsc_start_composed_map_after_bootstrap(r,&map,current,t),"composed start");
    }else check(t,gsc_start_with_map(r,&map,current,t),"start");
}
static void start(Trial*t,int stack,int composed,const char*main,const char*listener,const char*helper){
    start_case(t,stack,composed,main,listener,helper,0);
}
static void expect(Trial*t,int n,int value) {
    if(t->count<=n||t->calls[n]!=value){
        fprintf(stderr,"mismatch at %d, wanted %d, got",n,value);
        for(int i=0;i<t->count;i++)fprintf(stderr," %d",t->calls[i]);
        fputc('\n',stderr);
        check(t,0,"trace");
    }
}
static void finish(Trial*t,int count) {
    check(t,t->count==count&&!gsc_active_threads(t->vm),"unexpected callbacks or live threads");
    gsc_runtime_free(t->vm);
    gsc_program_free(t->program);
}
static void bucket(Trial*t,int now) {
    uint64_t gen;
    check(t,gsc_r237_frame_begin(t->vm,now,&gen)&&gsc_r237_run_current_bucket(t->vm,gen)&&
          gsc_r237_advance_exclusive(t->vm,gen),"advance");
}
static void missing_display(int stack){
    Trial t;
    const char*main="main(){a=getent(\"absent\",\"targetname\");label=undefined;"
        "println(\"lost [\" + label + \"]\",a.origin,getent(\"actor\",\"targetname\"));"
        "if(!isdefined(a))shared\\record::emit(73);}";
    const char*bad[]={
        "main(){a=undefined;x=a.origin;}",
        "main(){a=undefined;a.origin=(1,2,3);}",
        "main(){a=undefined;x=\"outside\"+a;println(x);}",
        "main(){a=undefined;println(4+a);}",
        "main(){a=undefined;println(a.origin.x);}",
        "main(){a=1;println(a.origin);}"
    };
    start_case(&t,stack,0,main,"arm(){}","resume(){}",2);
    check(&t,t.gates==2&&t.events==4&&!t.reads,"absent owner not dereferenced");
    expect(&t,0,73);finish(&t,1);
    start_case(&t,stack,0,main,"arm(){}","resume(){}",4);
    for(size_t i=0;i<sizeof(bad)/sizeof(bad[0]);i++)
        start_case(&t,stack,0,bad[i],"arm(){}","resume(){}",3);
}
static void console_wait(int stack){
    Trial t;
    uint64_t gen;
    int awakened=0;
    start_case(&t,stack,0,
        "main(){e=getent(\"actor\",\"targetname\");level thread shared\\listener::arm(e,\"ready\");"
        "level waittill(\"complete\");shared\\record::emit(57);}",
        "arm(e,msg){println(e,\" waiting \",msg);e waittill(msg);"
        "shared\\helper::resume(e,msg);self notify(\"complete\");}",
        "resume(e,msg){println(e,\" resumed \",msg);}",1);
    check(&t,t.gates==2&&t.events==4&&!t.count,"before wait");
    check(&t,gsc_r237_frame_begin(t.vm,50,&gen),"begin");
    check(&t,gsc_notify_entity_with_payload(t.vm,&source,"ready",NULL,0,&awakened)&&!awakened,"wrong receiver");
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"ready",NULL,0,&awakened)&&awakened==1,"right receiver");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"drain");
    check(&t,t.gates==4&&t.events==8,"after wake");
    expect(&t,0,57);
    check(&t,gsc_r237_advance_exclusive(t.vm,gen),"advance");
    finish(&t,1);
}
static void lifecycle(int stack){
    Trial t;
    uint64_t gen;
    GscEventValue value={0};
    int awakened=0;
    start(&t,stack,0,
        "main(){src=getent(\"source\",\"targetname\");"
        "level thread shared\\listener::arm(src,1);level thread shared\\listener::arm(src,2);"
        "level thread shared\\helper::filtered(src);level thread shared\\helper::abort(src);"
        "level waittill(\"complete\",v);shared\\record::emit(v);}",
        "arm(s,n){s waittill(\"spawned\",e);e setorigin((n,0,0));"
        "e waittill(\"death\",v);shared\\record::emit(n+v);"
        "if(n==2){wait 0.05;level notify(\"complete\",99);}}",
        "filtered(s){s waittillmatch(\"note\",\"end\");shared\\record::emit(3);}"
        "abort(s){s endon(\"stop\");s waittill(\"spawned\",v);shared\\record::emit(98);}");
    check(&t,!t.count,"no early dispatch");
    check(&t,gsc_r237_frame_begin(t.vm,50,&gen),"begin");
    value.kind=GSC_EVENT_ENTITY;value.entity=actor;
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"spawned",&value,1,&awakened)&&!awakened,"wrong receiver");
    check(&t,gsc_notify_entity_with_payload(t.vm,&source,"spawned",&value,1,&awakened)&&awakened==3,"spawned");
    check(&t,gsc_notify_entity_with_payload(t.vm,&source,"stop",NULL,0,&awakened)&&!awakened&&!t.count,"endon");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"service spawned");
    expect(&t,0,1);expect(&t,1,2);
    value.kind=GSC_EVENT_STRING;strcpy(value.string,"start");
    check(&t,gsc_notify_entity_with_payload(t.vm,&source,"note",&value,1,&awakened)&&!awakened,"filter miss");
    strcpy(value.string,"end");
    check(&t,gsc_notify_entity_with_payload(t.vm,&source,"note",&value,1,&awakened)&&awakened==1,"filter match");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"animation wake");
    expect(&t,2,3);
    value.kind=GSC_EVENT_NUMBER;value.number=40;
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"death",&value,1,&awakened)&&awakened==2,"death");
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"death",&value,1,&awakened)&&!awakened,"repeat");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"death wake");
    expect(&t,3,41);expect(&t,4,42);
    check(&t,gsc_r237_advance_exclusive(t.vm,gen)&&t.count==5,"deadline remains exclusive");
    bucket(&t,100);expect(&t,5,99);
    finish(&t,6);
}
/* This fixture supplies the live row and GAME storage. The prevention
 * kernel, handler for the outer Think, Session handoff, payload stacks,
 * interpreter and scheduler are the campaign implementations. */
#include "g_cod1_script_damage_plan.h"
enum {C1_DAMAGE_REFUSED=0,C1_DAMAGE_APPLIED=1,C1_DAMAGE_IGNORED=2,
      C1_DAMAGE_SCRIPT_LOCATION=2,ENTITYNUM_WORLD=2046};
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex;} cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;unsigned body;} C1MCPrepared;
typedef struct {struct {struct {uint64_t runtime;}key;}binding;int gameFrame,now;} C1MCRequest;
typedef struct {struct {const C1MCRequest*q;C1MCPrepared owner;}clock;const C1MCPrepared*borrowed;} C1MapPoseCall;
typedef struct {
    int alive,allowDeathCC,deathPendingD0;
 int deferredDirectionValid;float deferredDirection[3];
    struct {struct {int health,takedamage,nativeEntityFlags,cell01bc,cell01c0;}entity;} nativeData;
    cod1ActorCriticalState_t states;
} cod1ActorRecord_t;
typedef struct {int health,client;struct {float currentOrigin[3];}r;} gentity_t;
static struct {float values[19];}cod1DamageTable;
static struct {int integer;}g_reloading,g_debugMove;
static cod1ActorRecord_t cod1Actors[1];
static gentity_t g_entities[2047];
static C1MCRequest request;
static C1MCPrepared prepared;
static int valid,changed,finalChecks,deny,done,hits,commands;
static uint64_t runtimeId;
static cod1ActorRecord_t* ActorDamageRecord(GscEntityRef ref,uint64_t serial){
    return valid&&same(&actor,&ref)&&serial==prepared.lease.serial?cod1Actors:NULL;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){return ActorDamageRecord(l->entity,l->serial)!=NULL;}
static int G_Cod1DamageTableCurrent(uint64_t epoch){return epoch==actor.epoch;}
static int G_Cod1GscMapPoseCurrent(const C1MCRequest*q,const C1MCPrepared*row){
    return valid&&q==&request&&row==&prepared&&q->gameFrame==20&&q->now==1000;
}
/* Brush contacts have their own integration probe. A refused drain
 * must prevent the later D0 hit even if this actor is still current. */
static int holdContacts,expectVector;
static int G_Cod1GscHurtDrain(const C1MCRequest*q,const C1MCPrepared*row){
    assert(q==&request&&row==&prepared);return !holdContacts;
}
static int ActorMapPublishCurrent(C1MapPoseCall*c){
    return G_Cod1GscMapPoseCurrent(c->clock.q,c->borrowed)&&ActorLeaseValid(&c->clock.owner.lease);
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->states;}
static int ActorDamageAdmitted(cod1ActorRecord_t*a,uint64_t runtime,const C1ScriptDamage*p){
    return runtime==runtimeId&&a==cod1Actors&&p->take>0;
}
static int G_Cod1ActorDamageComplete(GscEntityRef ref,uint64_t serial,uint64_t runtime,
                                    const float*point,const C1ScriptDamage*p,int killed){
    cod1ActorRecord_t*a=ActorDamageRecord(ref,serial);
    cod1ActorCriticalState_t queue;
    assert(a&&runtime==runtimeId&&a->alive&&p->take>0);
    assert(a->nativeData.entity.health==g_entities[ref.slot].health&&
           killed==(a->nativeData.entity.health<=0));
    if(killed&&a->deathPendingD0){
        assert(!p->hasDirection&&p->hasActorVector==a->deferredDirectionValid);
        if(p->hasActorVector)assert(!memcmp(p->direction,a->deferredDirection,12));
    }else assert(p->hasActorVector==expectVector);
    if(expectVector&&p->hasActorVector){
        const uint32_t bits[3]={1,14,0};
        assert(!p->hasDirection&&!memcmp(p->direction,bits,sizeof(bits)));
    }
    if(p->hasDirection){
        assert(point[0]==12&&point[1]==8&&point[2]==2);
        hits++;
        if(!killed)return p->prevented&&a->deathPendingD0;
    }else{
        assert(killed&&!memcmp(point,g_entities[ref.slot].r.currentOrigin,12));
    }
    assert(SDQueuePlan(&a->states,1,2,0,&queue)==SD_PENDING);
    a->states=queue;a->alive=0;done++;
    return 1;
}
/* damage owner */

typedef struct GscSession {
    int busy,abort_requested,root_map_enabled,event_payloads_enabled,structs_enabled;
    struct {char error[2];int state;uint64_t session_id;int logical_ms;
            int64_t last_host_ms,origin_host_ms;}view;
    GscDamageHost damage;
    GscShotHost magicbullet;
    GscMapExecutionCertificate root_map;
    GscRuntime *runtime;
} GscSession;
enum {GSC_SESSION_RUNNING=1};
static GscSession session,*gscTestSession=&session;
static uint64_t gscTestId=17;
static int session_enter(GscSession*s,char*why,size_t n){
    if(s!=&session||s->busy)return 0;
    s->busy=1;return 1;
}
static int session_animation_namespace_certificate(GscSession*s,const GscMapExecutionCertificate*m){
    return s==&session&&s->busy&&m->current(m->receipt);
}
static int session_failed(GscSession*s,const char*what,char*error,size_t n){
    fprintf(stderr,"%s: %s\n",what,gsc_runtime_error(s->runtime));abort();return 0;
}
#define gsc_session_world_trigger actual_session_world_trigger
#define gsc_session_world_event actual_session_world_event
/* session notification */
typedef struct {
    GscSession*session;uint64_t id,actorSerial;
    int frame,time,damage,take;
    GscEntityRef ticket;
} GscWorldCombat;
static void G_Cod1GscTestCombatCapture(gentity_t*e,gentity_t*world,GscEntityRef*ticket){
    assert(e==&g_entities[actor.slot]&&world==&g_entities[ENTITYNUM_WORLD]);*ticket=actor;
}
static int GscTestWorldCurrent(const void*ctx,GscWorldEvent e){
    const GscWorldCombat*b=ctx;
    if(session.busy&&++finalChecks==deny)return 0;
    if(!valid||b->session!=&session||b->id!=17||b->actorSerial!=prepared.lease.serial||
       !same(&e.owner,&b->ticket)||e.epoch!=actor.epoch||b->frame!=20||b->time!=1000||
       b->damage!=e.damage||b->take!=e.take)return 0;
    if((session.busy&&changed==finalChecks&&changed>0)||(!session.busy&&changed==-1)){
        valid=0;prepared.lease.serial++;changed=0;return 0;
    }
    return 1;
}
/* Minimal storage and allocation lookups for the live script command. */
static int session_animation_namespace_private(const GscSession*s,const void*p,size_t n){
    return s!=&session||!p||!(n==sizeof(GscDamageRequest)||n==sizeof(GscShotRequest)||n==192);
}
/* session command */
enum {GT_SINGLE_PLAYER=2,COD1_DAMAGE_SOURCE_WORLD=3};
typedef struct {int kind;uint64_t worldEpoch;}cod1DamageSource_t;
static int gscTestBusy=1,gscTestCompleted,gscTestStopRequested,gscTestEntityMode=43;
static struct {int integer;}g_gametype={GT_SINGLE_PLAYER};
static struct {int time,framenum;}level;
static int G_Cod1DamageSourceCapture(gentity_t*e,cod1DamageSource_t*out){
    if(e!=g_entities+ENTITYNUM_WORLD)return 0;
    *out=(cod1DamageSource_t){COD1_DAMAGE_SOURCE_WORLD,actor.epoch};return 1;
}
static int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*s){
    return s->kind==COD1_DAMAGE_SOURCE_WORLD&&s->worldEpoch==actor.epoch;
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*ref){
    if(e!=g_entities+actor.slot)return 0;
    *ref=actor;return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){return valid&&same(ref,&actor);}
static uint64_t G_Cod1ActorDamageIdentity(GscEntityRef ref){
    return G_Cod1EntitySameAllocation(&ref)?prepared.lease.serial:0;
}
static int G_Cod1MapEntities(void){return valid;}
static int GscTestModuleReadCurrent(void){return valid;}
int G_Cod1ScriptPlayerDamage(const GscDamageRequest *q,GscDamageGate gate,uintptr_t token,
                             GscDamageFence alive,void*context){
    assert(0 && "actor command routed to player");return 0;
}
/* game command */
static int command(void*user,const GscDamageRequest*q,GscDamageGate gate,uintptr_t token){
    Trial*t=user;
    assert(t->vm==session.runtime&&session.busy&&q->now_ms==100&&q->session==0&&q->runtime==runtimeId);
    check(t,q->inline_owner_origin==t->inline_origin,"inline origin proof");
    expectVector=t->inline_origin;
    commands++;
    return damage_session_dispatch(&session,q,gate,token);
}
/* game notification */
/* outer think */

static C1MapPoseCall setup_actor(Trial*t){
    C1MapPoseCall c={0};
    cod1ActorRecord_t*a=cod1Actors;
    memset(a,0,sizeof(*a));memset(&session,0,sizeof(session));
    session.runtime=t->vm;session.view.session_id=gscTestId;session.view.state=GSC_SESSION_RUNNING;
    session.root_map_enabled=session.event_payloads_enabled=session.structs_enabled=1;
    session.root_map=(GscMapExecutionCertificate){actor.epoch,map_current};
    valid=1;changed=done=finalChecks=deny=g_reloading.integer=0;
    hits=commands=expectVector=0;
    level.time=1000;level.framenum=20;
    session.view.origin_host_ms=900;session.view.last_host_ms=1000;session.view.logical_ms=100;
    session.damage=(GscDamageHost){&session,GscTestDamageDispatch};
    runtimeId=gsc_runtime_instance_identity(t->vm);assert(runtimeId);
    request.binding.key.runtime=runtimeId;request.gameFrame=20;request.now=1000;
    prepared.lease=(cod1ActorLease_t){actor,81,0};
    c.clock.q=&request;c.borrowed=&prepared;c.clock.owner=prepared;
    a->alive=a->nativeData.entity.takedamage=a->nativeData.entity.cell01bc=a->nativeData.entity.cell01c0=1;
    a->states.stack[0]=2;cod1DamageTable.values[2]=4;
    g_entities[actor.slot].r.currentOrigin[0]=32;
    return c;
}
static void health_views(int stack){
    Trial t;
    cod1ActorRecord_t*a=cod1Actors;
    gentity_t*e=g_entities+actor.slot;
    C1ScriptDamage plan;
    float point[3]={12,8,2};
    start(&t,stack,0,"main(){wait .05;}","unused(){}","unused(){}");
    setup_actor(&t);
    a->states.stack[0]=4;
    a->allowDeathCC=1;
    e->health=a->nativeData.entity.health=350;
    assert(G_Cod1ActorDamageApply(actor,81,runtimeId,400,point,&plan)==C1_DAMAGE_APPLIED);
    assert(plan.take==1600&&e->health==-1250&&a->nativeData.entity.health==-1250);
    assert(G_Cod1ActorDamageAfterNotify(actor,81)==1&&e->health==-999&&a->nativeData.entity.health==-999);
    /* A callback can legitimately change the same Actor's health. */
    e->health=a->nativeData.entity.health=12;
    assert(!G_Cod1ActorDamageAfterNotify(actor,81)&&a->nativeData.entity.health==12&&e->health==12);
    assert(G_Cod1ActorDamageApply(actor,81,runtimeId,2,point,&plan)==C1_DAMAGE_APPLIED);
    assert(e->health==4&&a->nativeData.entity.health==4&&!G_Cod1ActorDamageAfterNotify(actor,81));
    e->health=-1400;
    assert(G_Cod1ActorDamageAfterNotify(actor,81)<0&&!G_Cod1ActorDamageApply(actor,81,runtimeId,2,point,&plan));
    assert(e->health==-1400&&a->nativeData.entity.health==4);
    e->health=a->nativeData.entity.health=-1600;
    assert(G_Cod1ActorDamageAfterNotify(actor,0)<0&&G_Cod1ActorDamageAfterNotify(actor,82)<0);
    GscEntityRef stale=actor;stale.generation++;
    assert(G_Cod1ActorDamageAfterNotify(stale,81)<0);
    valid=0;
    assert(G_Cod1ActorDamageAfterNotify(actor,81)<0&&e->health==-1600&&a->nativeData.entity.health==-1600);
    valid=1;
    bucket(&t,50);bucket(&t,100);
    finish(&t,0);
}
static void deferred(int stack,int hp,int protection,int allow){
    Trial t;
    start(&t,stack,0,
        "main(){e=getent(\"actor\",\"targetname\");"
        "level thread shared\\listener::wound(e);level thread shared\\listener::end(e);"
        "level thread shared\\helper::cancel(e);level waittill(\"sent\");shared\\record::emit(6);}",
        "wound(e){e waittill(\"damage\",n,w);if(isdefined(w)) shared\\record::emit(n);}"
        "end(e){e waittill(\"death\",w);if(isdefined(w)) shared\\record::emit(5);level notify(\"sent\");}",
        "cancel(e){e endon(\"death\");e waittill(\"damage\",n);shared\\record::emit(96);}");
    C1MapPoseCall c=setup_actor(&t);
    cod1ActorRecord_t*a=cod1Actors;
    gentity_t*e=g_entities+actor.slot;
    C1ScriptDamage plan;
    float point[3]={12,8,2};
    a->states.stack[1]=protection;a->states.top=1;e->health=a->nativeData.entity.health=hp;
    assert(G_Cod1ActorDamageApply(actor,81,runtimeId,300.0f,point,&plan)==C1_DAMAGE_APPLIED);
    assert(a->deathPendingD0&&plan.prevented&&plan.take==hp-1&&e->health==1&&a->nativeData.entity.health==1);
    assert(a->deferredDirectionValid&&plan.hasDirection&&!memcmp(a->deferredDirection,plan.direction,12));
    {C1ScriptDamage next=plan;next.direction[1]+=1;
     SDDeferImpact(&next,&a->deathPendingD0,&a->deferredDirectionValid,a->deferredDirection);
     assert(!memcmp(a->deferredDirection,plan.direction,12));}
    a->allowDeathCC=allow;e->health=a->nativeData.entity.health=hp;
    holdContacts=1;
    assert(!ActorMapDeferredHit(&c)&&!done&&!finalChecks&&e->health==hp&&a->deathPendingD0);
    holdContacts=0;
    assert(ActorMapDeferredHit(&c)&&!done&&e->health==hp);
    a->states.stack[1]=20-protection;
    assert(ActorMapDeferredHit(&c)&&!done&&!finalChecks);
    a->states.top=0;
    g_reloading.integer=1;assert(ActorMapDeferredHit(&c)&&!finalChecks);g_reloading.integer=0;
    a->nativeData.entity.nativeEntityFlags=1;assert(ActorMapDeferredHit(&c)&&!finalChecks);
    a->nativeData.entity.nativeEntityFlags=0;
    c.clock.owner.lease.serial++;assert(!ActorMapDeferredHit(&c)&&!finalChecks);
    c.clock.owner.lease.serial--;
    a->states.command_count=-1;assert(!ActorMapDeferredHit(&c));a->states.command_count=0;
    assert(!done&&!t.count&&e->health==hp&&a->alive);
    /* Retire during preflight and during each VM validation. Roll back
     * only the mock allocation between independent rejection trials. */
    changed=-1;
    assert(!ActorMapDeferredHit(&c)&&!valid&&!done&&e->health==hp&&!finalChecks);
    valid=1;prepared.lease=c.clock.owner.lease;
    for(int stage=1;stage<=3;stage++){
        changed=stage;finalChecks=0;
        assert(!G_Cod1GscMapDeferredEvent(&request,&prepared,DD_DAMAGE,18));
        assert(!valid&&!session.busy&&!done&&!t.count&&finalChecks==stage);
        valid=1;prepared.lease=c.clock.owner.lease;
    }
    finalChecks=0;
    /* A final validation failure must leave endon and both listeners
     * subscribed. No runtime error or partial wake is permitted. */
    deny=3;
    assert(!G_Cod1GscMapDeferredEvent(&request,&prepared,DD_DEATH,0)&&finalChecks==3);
    deny=0;finalChecks=0;
    check(&t,ActorMapDeferredHit(&c),"native deferred damage");
    assert(done==1&&!t.count&&!a->alive&&a->deathPendingD0);
    assert(e->health==(hp>331?-999:hp-4*(hp+1))&&e->health==a->nativeData.entity.health);
    assert(a->states.command_count==1&&!a->states.top&&a->states.stack[0]==6);
    assert(ActorMapDeferredHit(&c)&&done==1&&!session.busy);
    bucket(&t,50);
    expect(&t,0,5);expect(&t,1,6);expect(&t,2,(hp+1)*4);finish(&t,3);
}
/* Reuse the slot of an older cancelled waiter. A queued endon must
 * remove only the cancelled listener. Registration order survives both
 * slot reuse and growth of the Task directory. */
static void fanout(int stack,int count){
    Trial t;
    uint64_t gen;
    int awakened=0,index=0;
    GscEventValue value={0};
    char main[1024];
    snprintf(main,sizeof(main),
        "main(){e=getent(\"actor\",\"targetname\");"
        "level thread shared\\listener::watch(e,1);level thread shared\\helper::idle(e);"
        "level thread shared\\listener::watch(e,2);level thread shared\\listener::watch(e,3);"
        "e notify(\"detach\");i=4;while(i<=%d){level thread shared\\listener::watch(e,i);i++;}"
        "level thread shared\\helper::both(e);level waittill(\"complete\");shared\\record::emit(2000);}",count);
    start(&t,stack,1,main,
        "watch(e,n){if(n==2)e endon(\"stop\");e waittill(\"release\",a,b);"
        "if(!isdefined(b))shared\\record::emit(n+a);"
        "e waittill(\"next\",v);shared\\helper::call(shared\\record::emit,n+v);"
        "if(n==1)level notify(\"complete\");}",
        "idle(e){e endon(\"detach\");e waittill(\"release\");shared\\record::emit(700);}"
        "both(e){e endon(\"release\");e waittill(\"release\",v);shared\\record::emit(701);}"
        "call(f,v){[[f]](v);}");
    check(&t,!t.count&&gsc_active_threads(t.vm)==count+2,"active subscriptions");
    check(&t,gsc_r237_frame_begin(t.vm,50,&gen),"begin fanout");
    value.kind=GSC_EVENT_NUMBER;value.number=10;
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"release",&value,1,&awakened)&&
          awakened==count&&!t.count,"first signal");
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"stop",NULL,0,&awakened)&&!awakened,"retire second");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"remaining listeners");
    for(int i=1;i<=count;i++)if(i!=2)expect(&t,index++,10+i);
    assert(t.count==index);
    value.number=1000;
    check(&t,gsc_notify_entity_with_payload(t.vm,&actor,"next",&value,1,&awakened)&&
          awakened==count-1&&t.count==index,"second signal");
    check(&t,gsc_r237_run_current_bucket(t.vm,gen),"nested notification");
    for(int i=1;i<=count;i++)if(i!=2){
        expect(&t,index++,1000+i);
        if(i==1)expect(&t,index++,2000);
    }
    check(&t,gsc_r237_advance_exclusive(t.vm,gen),"close fanout");
    finish(&t,index);
}
static void damage_origin(int stack){
    static const char *cases[]={
        "e DoDamage(e.health+50,e.origin);",
        "a=[];k=0;a[k]=e;a[k] DoDamage(a[k].health+50,a[k].origin);",
        "level.a=e;level.a DoDamage(level.a.health+50,level.a.origin);",
        "p=e.origin;e DoDamage(150,p);",
        "p=e.origin;e DoDamage(150,(32,0,0));",
        "e DoDamage(150,other.origin);",
        "e DoDamage(amount(),e.origin);",
        "e DoDamage(150,point(e));"
    };
    for(int i=0;i<(int)(sizeof(cases)/sizeof(cases[0]));i++){
        Trial t;
        char script[512];
        snprintf(script,sizeof(script),
            "hit(e){other=getent(\"source\",\"targetname\");e.health=100;wait 0.05;%s}"
            "amount(){return 150;}point(e){return e.origin;}",cases[i]);
        start(&t,stack,0,
            "main(){e=getent(\"actor\",\"targetname\");level thread shared\\helper::hit(e);}",
            "unused(){}",script);
        setup_actor(&t);
        cod1ActorRecord_t*a=cod1Actors;
        gentity_t*e=g_entities+actor.slot;
        e->health=a->nativeData.entity.health=100;a->allowDeathCC=1;
        bucket(&t,50);
        check(&t,!t.reads&&!commands&&e->health==100,"early origin");
        t.inline_origin=i<3;
        session.busy=1;bucket(&t,100);session.busy=0;
        check(&t,t.reads==1&&commands==1&&!hits&&done==1&&!a->alive&&e->health==-500,cases[i]);
        finish(&t,0);
    }
}
static void damage_order(int stack){
    Trial t;
    start(&t,stack,0,
        "main(){e=getent(\"actor\",\"targetname\");level thread shared\\helper::hit(e);}",
        "unused(){}",
        "hit(e){victim(e) DoDamage(amount(),point());shared\\record::emit(5);}"
        "victim(e){shared\\record::emit(4);return e;}"
        "amount(){shared\\record::emit(3);return 300;}"
        "point(){shared\\record::emit(1);wait 0.05;shared\\record::emit(2);return (12,8,2);}");
    setup_actor(&t);
    cod1ActorRecord_t*a=cod1Actors;
    gentity_t*e=g_entities+actor.slot;
    e->health=a->nativeData.entity.health=100;a->allowDeathCC=1;
    bucket(&t,50);
    expect(&t,0,1);
    check(&t,t.count==1&&!commands&&e->health==100,"damage point suspended");
    session.busy=1;bucket(&t,100);session.busy=0;
    for(int i=1;i<5;i++)expect(&t,i,i+1);
    check(&t,commands==1&&hits==1&&done==1&&!a->alive&&e->health==-999,"damage arguments");
    finish(&t,5);
}

static void scripted(int stack,int hp,int protection,int allow,int ignore){
    Trial t;
    start(&t,stack,0,
        "main(){e=getent(\"actor\",\"targetname\");"
        "level thread shared\\listener::wound(e);level thread shared\\listener::end(e);"
        "level thread shared\\helper::cancel(e);level thread shared\\helper::later(e);"
        "level waittill(\"sent\");shared\\record::emit(6);}",
        "wound(e){e waittill(\"damage\",n,w);if(isdefined(w)) shared\\record::emit(n);"
        "if(n==99){e waittill(\"damage\",n,w);shared\\record::emit(n);}}"
        "end(e){e waittill(\"death\",w);if(isdefined(w)) shared\\record::emit(5);level notify(\"sent\");}",
        "cancel(e){e endon(\"death\");wait 0.2;shared\\record::emit(97);}"
        "later(e){e endon(\"death\");wait 0.05;hit(e);shared\\record::emit(4);}"
        "hit(e){e DoDamage(300,(12,8,2));}");
    C1MapPoseCall c=setup_actor(&t);
    cod1ActorRecord_t*a=cod1Actors;
    gentity_t*e=g_entities+actor.slot;
    e->health=a->nativeData.entity.health=hp;a->allowDeathCC=allow;
    if(protection){a->states.top=1;a->states.stack[1]=protection;}
    if(ignore==1)g_reloading.integer=1;
    if(ignore==2)a->nativeData.entity.takedamage=0;
    if(ignore==3)a->nativeData.entity.nativeEntityFlags=1;
    bucket(&t,50);assert(!commands&&!t.count&&e->health==hp);
    session.busy=1;bucket(&t,100);session.busy=0;
    expect(&t,0,4);assert(commands==1);
    int index=1;
    if(ignore){
        assert(!hits&&!done&&t.count==1&&e->health==hp&&!a->deathPendingD0);
        g_reloading.integer=0;
        /* A later native hit cleans up the remaining subscriptions. */
        a->nativeData.entity.takedamage=1;a->nativeData.entity.nativeEntityFlags=0;
        a->deathPendingD0=1;
        assert(ActorMapDeferredHit(&c)&&done==1);
        bucket(&t,150);
    }else if(protection&&!allow){
        assert(!done&&e->health==1&&a->deathPendingD0&&hits==(hp>1));
        if(hp>1)expect(&t,index++,99);
        assert(t.count==index&&ActorMapDeferredHit(&c)&&!done);
        a->states.top=0;
        assert(ActorMapDeferredHit(&c)&&done==1&&!a->alive&&e->health==-7);
        bucket(&t,150);
    }else{
        assert(done==1&&hits==1&&!a->alive&&e->health==-999&&!a->deathPendingD0);
    }
    expect(&t,index++,5);expect(&t,index++,6);
    expect(&t,index++,ignore?4*(hp+1):protection&&!allow?8:1200);
    assert(commands==1&&done==1&&a->nativeData.entity.health==e->health);
    finish(&t,index);
}
static int trigger_checks,trigger_deny;
static int trigger_valid(const void*ctx,GscWorldEvent e){
    return ctx==&session&&session.busy&&e.epoch==actor.epoch&&same(&e.owner,&actor)&&
           ++trigger_checks!=trigger_deny;
}
void check_world_fields(GscRuntime*,uint64_t);
static void world_trigger(int stack){
    Trial t;
    start(&t,stack,0,
        "main(){e=getent(\"actor\",\"targetname\");level thread shared\\listener::wound(e);"
        "level thread shared\\helper::cancel(e);level waittill(\"sent\");shared\\record::emit(6);}",
        "wound(e){e waittill(\"damage\",n,w);"
        "if(!isdefined(w)||isdefined(w.vehicletype)) shared\\record::emit(90);"
        "w.tally=77;w.spare=e;w.peer[0]=e;w.tally+=22;shared\\record::emit(n);"
        "e waittill(\"trigger\",s,x);"
        "if(isdefined(s)&&s==w&&!isdefined(x)&&s.spare==e&&s.peer[0]==e&&s.TALLY==99) shared\\record::emit(5);"
        "s.spare=undefined;if(isdefined(w.spare)) shared\\record::emit(91);"
        "level notify(\"sent\");}",
        "cancel(e){e endon(\"trigger\");e waittill(\"never\");shared\\record::emit(96);}");
    setup_actor(&t);
    GscWorldEvent e={actor,actor.epoch,1,18};
    assert(gsc_session_world_trigger(&session,17,e,trigger_valid,&session)<0);
    assert(gsc_session_world_event(&session,17,e,trigger_valid,&session)==1);
    bucket(&t,50);expect(&t,0,18);
    e.damage=0;
    assert(gsc_session_world_trigger(&session,17,e,trigger_valid,&session)<0);
    e.take=0;e.epoch++;
    assert(gsc_session_world_trigger(&session,17,e,trigger_valid,&session)<0);
    e.epoch--;
    assert(gsc_session_world_trigger(&session,18,e,trigger_valid,&session)<0);
    for(trigger_deny=1;trigger_deny<=3;trigger_deny++){
        trigger_checks=0;
        assert(gsc_session_world_trigger(&session,17,e,trigger_valid,&session)<0);
        assert(!session.busy&&trigger_checks==trigger_deny&&t.count==1);
    }
    trigger_deny=trigger_checks=0;
    assert(gsc_session_world_trigger(&session,17,e,trigger_valid,&session)==1&&!session.busy);
    bucket(&t,100);expect(&t,1,5);expect(&t,2,6);
    check_world_fields(t.vm,actor.epoch);finish(&t,3);
    printf("PASS mode=%d WORLD damage, trigger, scalar, entity, array, cache retirement and 190 refusals\n",stack);
}
/* Observe both real bridges without simulating a trace. The GAME fixture
 * drives the accepted sequence and attacks the lifetime of each borrow. */
static GscShotGate previous_gate;
static uintptr_t previous_token;
static int shot_mode,shot_count,shot_checks;
static int shot_current(void*ctx){
    assert(ctx==&session);
    return ++shot_checks!=3||shot_mode!=1;
}
static int shot_host(void*user,const GscShotRequest*q,GscShotGate gate,uintptr_t token,char*error,size_t n){
    GscEntityRef empty={0},alias=actor;
    assert(user==&session&&q->runtime==runtimeId&&q->session==17&&q->now_ms==1000&&q->epoch==44);
    assert(session.busy&&n>=100&&error);
    if(shots==2){
        assert(!q->valid_vectors&&!q->weapon[0]&&same(&q->vehicle,&truck)&&
               q->program==gsc_runtime_program_identity(session.runtime));
    }else assert(!strcmp(q->weapon,"bar")&&!q->vehicle.epoch&&!q->program);
    ++shot_count;
    if(previous_gate)assert(!previous_gate(previous_token,q,SH_CHECK,empty,0,shot_current,user));
    previous_gate=gate;previous_token=token;
    if(!gate(token,q,SH_CHECK,empty,0,shot_current,user))return 0;
    if(shot_mode==2)return 1;
    if(shot_mode==3)session.view.logical_ms++;
    if(shot_mode==4)session.view.last_host_ms++;
    if(shot_mode==5)session.view.session_id++;
    if(shot_mode==6)session.root_map.receipt++;
    if(shot_mode==7)session.abort_requested=1;
    if(shot_mode==8)alias.generation++;
    if(shot_mode==9)alias.epoch++;
    if(shot_mode==10)return gate(token,q,SH_DEATH,actor,0,shot_current,user);
    if(shot_mode==11)return gate(token,q,SH_DAMAGE,actor,0,shot_current,user);
    if(shot_mode==12)return gate(token,q,SH_TRIGGER,actor,8,shot_current,user);
    if(shot_mode==13){GscShotRequest copy=*q;return gate(token,&copy,SH_CHECK,empty,0,shot_current,user);}
    if(shot_mode==14){((GscShotRequest*)q)->start[1]++;return gate(token,q,SH_CHECK,empty,0,shot_current,user);}
    if(shot_mode==19)staleTruck=1;
    if(shot_mode==20)((GscShotRequest*)q)->program++;
    if(shot_mode==15&&shots==2)return gate(token,q,SH_NO_SHOT,empty,0,shot_current,user);
    if(shot_mode==15){assert(!q->valid_vectors);return gate(token,q,SH_DISCHARGE,empty,0,shot_current,user);}
    if(shots!=2)assert(q->valid_vectors&&q->start[0]==2&&q->start[1]==3&&q->start[2]==4&&
           q->destination[0]==5&&q->destination[1]==6&&q->destination[2]==7);
    if(shot_mode==-1)return gate(token,q,SH_NO_SHOT,empty,0,shot_current,user);
    if(!gate(token,q,SH_DAMAGE,alias,33,shot_current,user))return 0;
    if(shot_mode==16)return gate(token,q,SH_NO_SHOT,empty,0,shot_current,user);
    if(shot_mode==17)return gate(token,q,SH_DEATH,source,0,shot_current,user);
    if(!gate(token,q,SH_DEATH,actor,0,shot_current,user)||
       !gate(token,q,SH_TRIGGER,source,0,shot_current,user)||
       !gate(token,q,SH_DISCHARGE,empty,0,shot_current,user))return 0;
    if(shot_mode==18)gate(token,q,SH_CHECK,empty,0,shot_current,user);
    return 1;
}
static int shot_request(void*user,const GscShotRequest*q,GscShotGate gate,uintptr_t token,char*error,size_t n){
    assert(user&&session.runtime==((Trial*)user)->vm&&q->now_ms==100&&!q->session&&q->epoch==44);
    return magicbullet_session_dispatch(&session,q,gate,token,error,n);
}
static void shot_script(int stack,int mode,int kind){
    Trial t;
    shot_mode=mode;shot_checks=shot_count=staleTruck=0;shots=kind;
    if(kind==2)start(&t,stack,0,mode?
        "main(){wait 0.05;shared\\helper::fire();}":
        "main(){a=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
        "v=getent(\"truck\",\"targetname\");level thread shared\\listener::wound(a,v);"
        "level thread shared\\listener::end(a,v);level thread shared\\listener::brush(s,v);"
        "wait 0.05;shared\\helper::fire();shared\\record::emit(4);}",
        "wound(a,v){a waittill(\"damage\",n,w);if(w==v)shared\\record::emit(n);}"
        "end(a,v){a waittill(\"death\",w);if(w==v)shared\\record::emit(5);}"
        "brush(s,v){s waittill(\"trigger\",w);if(w==v)shared\\record::emit(6);}",
        mode?"fire(){v=getent(\"truck\",\"targetname\");v fireTurret();}":
        "fire(){v=getent(\"truck\",\"targetname\");v fireTurret(extra(),undefined);}"
        "extra(){shared\\record::emit(2);return 1;}");
    else start(&t,stack,0,mode?
        "main(){wait 0.05;shared\\helper::fire();shared\\record::emit(4);}":
        "main(){a=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
        "level thread shared\\listener::wound(a);level thread shared\\listener::end(a);"
        "level thread shared\\listener::brush(s);a endon(\"death\");wait 0.05;"
        "shared\\helper::fire();shared\\record::emit(4);}",
        "wound(a){a waittill(\"damage\",n,w);if(isdefined(w))shared\\record::emit(n);}"
        "end(a){a waittill(\"death\",w);if(isdefined(w))shared\\record::emit(5);}"
        "brush(s){s waittill(\"trigger\",w);if(isdefined(w))shared\\record::emit(6);}",
        mode==15?"fire(){magicbullet(\"bar\",(2,3,4),9);}":
        "fire(){magicbullet(\"bar\",(2,3,4),(5,6,7));}");
    setup_actor(&t);session.magicbullet=(GscShotHost){&session,shot_host};
    bucket(&t,50);assert(!shot_count&&!t.count);
    session.busy=1;
    if(mode>0){
        uint64_t gen;
        int ok=gsc_r237_frame_begin(t.vm,100,&gen)&&gsc_r237_run_current_bucket(t.vm,gen)&&
               gsc_r237_advance_exclusive(t.vm,gen);
        check(&t,!ok&&gsc_runtime_error(t.vm)[0]&&!t.count&&shot_count==1,"refused shot");
        gsc_runtime_free(t.vm);gsc_program_free(t.program);
    }else{
        bucket(&t,100);
        assert(shot_count==1&&session.busy);
        if(kind==2){
            expect(&t,0,2);expect(&t,1,4);expect(&t,2,6);expect(&t,3,5);expect(&t,4,33);
            finish(&t,5);
        }else if(!mode){
            expect(&t,0,4);
            /* The three events were posted in ray order. Ready tasks
             * run newest first, after the issuing statement returns. */
            expect(&t,1,6);expect(&t,2,5);expect(&t,3,33);
            finish(&t,4);
        }else{expect(&t,0,4);finish(&t,1);}
    }
    staleTruck=0;
    assert(!shot_session_call&&!previous_gate(previous_token,NULL,SH_CHECK,actor,0,shot_current,&session));
    shots=0;session.busy=0;
}
static void repeated_formals(int stack){
    Trial t;
    char why[512]={0};
    for(int i=0;i<2;++i){
        GscProgram*g=gsc_program_create_with_structs();
        assert(g&&(!i||gsc_program_select_local_identifier_case(g)));
        assert(!gsc_module_compile(g,"maps/caller","main(){} f(x,y,x){}",why,sizeof(why))&&
               strstr(why,"duplicate parameter"));
        gsc_program_free(g);
    }
    shared_formals=1;
    start(&t,stack,0,
       "main(){e=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
       "level thread shared\\listener::arm(e,s,5,e);"
       "shared\\helper::direct(e,e,6,7,\"tail\");"
       "p=shared\\helper::direct;[[p]](e,e,8,9,\"tail\");}",
       "arm(Target,src,n,target){src endon(\"death\");target endon(\"death\");"
       "wait 0.05;Target setorigin((n,0,0));}",
       "direct(e,e,x,y,z){n=x+y;if(z==\"tail\")e setorigin((n,0,0));}");
    expect(&t,0,13);expect(&t,1,17);
    bucket(&t,100);expect(&t,2,5);finish(&t,3);
    const char*bad[]={"e,2,s","e,2","3,2,3","e,2,undefined","e,2,e,7"};
    for(int i=0;i<5;i++){
        uint64_t gen;
        char main[512];
        snprintf(main,sizeof(main),
            "main(){e=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
            "wait 0.05;shared\\listener::consume(%s);}",bad[i]);
        start(&t,stack,0,main,"consume(e,n,e){shared\\record::emit(n);}","unused(){}");
        int ok=gsc_r237_frame_begin(t.vm,100,&gen)&&gsc_r237_run_current_bucket(t.vm,gen)&&
               gsc_r237_advance_exclusive(t.vm,gen);
        check(&t,!ok&&!t.count&&strstr(gsc_runtime_error(t.vm),
              i==4?"too many parameters":"repeated parameter"),"refuse before body");
        gsc_runtime_free(t.vm);gsc_program_free(t.program);
    }
    shared_formals=0;
    printf("PASS mode=%d repeated entity formal, following slots, thread, direct, computed, 5 refusals\n",stack);
}
static void shot_names(int stack){
    Trial t;shots=1;
    start(&t,stack,0,
       "main(){magicbullet(1);shared\\helper::magicbullet();}magicbullet(n){shared\\record::emit(n);}",
       "unused(){}","magicbullet(){shared\\record::emit(2);}");
    expect(&t,0,1);expect(&t,1,2);finish(&t,2);shots=0;
    const char*bad[]={"main(){magicbullet(\"bar\",(1,2,3),(4,5,6));}","main(){magicbullet(1);}",
       "main(){a=magicbullet(\"bar\",(1,2,3),(4,5,6));}","main(){missing::magicbullet(1,2,3);}"};
    for(int i=0;i<4;i++){
        GscProgram*g=gsc_program_create_with_structs();char why[512]={0};
        assert(g&&!gsc_program_select_magicbullet(g)&&gsc_program_select_damage(g));
        if(i)assert(gsc_program_select_magicbullet(g));
        assert(gsc_module_compile(g,"maps/caller",bad[i],why,sizeof(why)));
        assert(!gsc_program_link_with_structs(g,"maps/caller",why,sizeof(why))&&why[0]);
        gsc_program_free(g);
    }
}
int main(void){
    for(int stack=0;stack<2;stack++){
        health_views(stack);
        printf("PASS mode=%d paired health before damage/death, floor, healing and stale identity\n",stack);
        console_wait(stack);
        printf("PASS mode=%d entity println across wait, nested resume and notify\n",stack);
        missing_display(stack);
        printf("PASS mode=%d missing diagnostic arguments and seven ordinary evaluation refusals\n",stack);
        lifecycle(stack);
        world_trigger(stack);
        repeated_formals(stack);
        shot_names(stack);
        for(int mode=-1;mode<=18;mode++)shot_script(stack,mode,1);
        for(int mode=0;mode<=20;mode++)shot_script(stack,mode,2);
        printf("PASS mode=%d fireTurret, argument side effect, launcher on damage/death/trigger and 20 refusals\n",stack);
        printf("PASS mode=%d magicbullet statement, local and qualified precedence, trigger, death, 22 refusals\n",stack);
        fanout(stack,4);fanout(stack,31);fanout(stack,137);
        printf("PASS mode=%d fanout 4/31/137, reuse, cancellation, missing actual, function value, nested notify\n",stack);
        for(int p=0;p<=2;p++)for(int allow=0;allow<=1;allow++)for(int h=0;h<2;h++)
            scripted(stack,h?100:1,p==1?9:p==2?11:0,allow,0);
        for(int ignore=1;ignore<=3;ignore++)scripted(stack,100,0,1,ignore);
        damage_origin(stack);
        printf("PASS mode=%d direct DoDamage origin, array, level, copy, literal, peer and nested calls\n",stack);
        damage_order(stack);
        printf("PASS mode=%d DoDamage evaluates point across wait, then amount, then receiver once\n",stack);
        printf("PASS mode=%d 15 DoDamage calls, nested script, Session clock, WORLD, prevented and ignored hits\n",stack);
        int hp[]={1,25,100,331,332,390};
        for(int i=0;i<6;i++)for(int state=9;state<=11;state+=2)
            for(int allow=-1;allow<=1;allow++)deferred(stack,hp[i],state,allow);
        printf("PASS mode=%d 36 native deferred hits, state 9/11, WORLD, final invalidation, one SET 6\n",stack);
        printf("PASS mode=%d four linked modules, spawn, cancel, animation, death, deadline and completion\n",stack);
    }
    return 0;
}
"""


def source():
    def function(unit, name):
        s = (HOST / f"g_cod1_{unit}.inc").read_text(encoding="utf-8")
        i = s.index(name)
        return s[i:s.index("\n}", i)+2]

    owner = "\n".join(function("actor_damage_owner", n) for n in
                      ("static int ActorDamageFilter(", "int G_Cod1ActorDamageApply(",
                       "int G_Cod1ActorDamageAfterNotify(", "int G_Cod1ActorDamageDeferredRead("))
    bridge = (ROOT / "src/game/cod1_gsc/gsc_session_world_event.inc").read_text(encoding="utf-8")
    session = (ROOT / "src/game/cod1_gsc/gsc_session_damage_command.inc").read_text(encoding="utf-8")
    game = (HOST / "g_cod1_damage_command.inc").read_text(encoding="utf-8")
    return (CHECK.replace("/* damage owner */", owner)
            .replace("/* session command */", session[session.index("typedef struct"):])
            .replace("/* game command */", game[game.index("typedef struct"):game.index("/* Closed Actor visit")])
            .replace("/* session notification */", bridge)
            .replace("/* game notification */", function("damage_command", "int G_Cod1GscMapDeferredEvent("))
            .replace("/* outer think */", function("actor_map_ready", "static int ActorMapDeferredHit(")))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "chain.c").write_text(source(), encoding="utf-8")
        (path / "world.c").write_text(WORLD, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", CAMPAIGN / "src/game", "/I", HOST.parent, "chain.c", "world.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "chain.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

"""Run linked synthetic GSC modules against the actual campaign VM and event bridge."""
from pathlib import Path
import argparse
import subprocess
import tempfile

from run_campaign_vehicle_event_test import CAMPAIGN, stage

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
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
    int calls[256], count;
} Trial;

void __cdecl G_Printf(const char *fmt,...) { (void)fmt; }
static const GscEntityRef source = {44, 71, 3}, actor = {44, 541, 7};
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
    return same(ref,&source)||same(ref,&actor);
}
static int fog(void *context,const GscFogEvent *value) { return 0; }
static int lookup(void *ctx,const char *name,const char *key,GscEntityRef *out,
                  int *found,char *why,size_t cap) {
    *found=!strcmp(key,"targetname")&&(!strcmp(name,"source")||!strcmp(name,"actor"));
    if(*found)*out=!strcmp(name,"source")?source:actor;
    return 1;
}
static int record(void *user,const GscEntityRef *target,const float xyz[3],char *why,size_t cap) {
    Trial *t=user;
    assert(same(target,&actor)&&t->count<256&&xyz[1]==0&&xyz[2]==0);
    t->calls[t->count++]=(int)xyz[0];
    return 1;
}
static int map_current(uint64_t id) {return id==91||id==actor.epoch;}
static int current(void *user) {return ((Trial*)user)->vm!=NULL;}
static void start(Trial*t,int stack,const char*main,const char*listener,const char*helper){
    GscEntityHost entities={t,lookup,record,alive};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscMapExecutionCertificate map={44,map_current};
    memset(t,0,sizeof(*t));
    controls.user=t;controls.setorigin=record;
    t->program=gsc_program_create_with_structs();
    check(t,t->program!=NULL,"program");
    GscProgram*g=t->program;
    check(t,gsc_program_select_endon(g)&&gsc_program_select_waittillmatch(g)&&
          gsc_program_select_owned_wait_delivery(g)&&gsc_program_select_r237_frame_buckets(g)&&
          gsc_program_select_r243_thread_start(g)&&gsc_program_select_r243_same_bucket_wait(g),"program options");
    check(t,gsc_module_compile(g,"maps/caller",main,t->why,sizeof(t->why)),"caller");
    check(t,gsc_module_compile(g,"shared/listener",listener,t->why,sizeof(t->why)),"listener");
    check(t,gsc_module_compile(g,"shared/helper",helper,t->why,sizeof(t->why)),"helper");
    check(t,gsc_module_compile(g,"shared/record",
          "emit(i){e=getent(\"actor\",\"targetname\");e setorigin((i,0,0));}",
          t->why,sizeof(t->why)),"record");
    check(t,gsc_program_link_with_structs(g,"maps/caller",t->why,sizeof(t->why)),"link");
    t->vm=gsc_runtime_new_with_structs(g,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,t->why,sizeof(t->why));
    check(t,t->vm!=NULL,"runtime");
    GscRuntime*r=t->vm;
    check(t,gsc_runtime_select_endon(r)&&gsc_runtime_select_waittillmatch(r)&&
          gsc_runtime_select_owned_wait_delivery(r)&&gsc_runtime_select_r237_frame_buckets(r)&&
          gsc_runtime_select_r243_thread_start(r)&&gsc_runtime_select_r243_same_bucket_wait(r),"runtime options");
    if(stack)check(t,gsc_runtime_select_stack_vm(r,t->why,sizeof(t->why)),"stack");
    check(t,gsc_start_with_map(r,&map,current,t),"start");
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
static void lifecycle(int stack){
    Trial t;
    uint64_t gen;
    GscEventValue value={0};
    int awakened=0;
    start(&t,stack,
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
    struct {struct {int takedamage,nativeEntityFlags,cell01bc,cell01c0;}entity;} nativeData;
    cod1ActorCriticalState_t states;
} cod1ActorRecord_t;
typedef struct {int health;struct {float currentOrigin[3];}r;} gentity_t;
static struct {float values[19];}cod1DamageTable;
static struct {int integer;}g_reloading,g_debugMove;
static cod1ActorRecord_t cod1Actors[1];
static gentity_t g_entities[2047];
static C1MCRequest request;
static C1MCPrepared prepared;
static int valid,changed,finalChecks,deny,done;
static cod1ActorRecord_t* ActorDamageRecord(GscEntityRef ref,uint64_t serial){
    return valid&&same(&actor,&ref)&&serial==prepared.lease.serial?cod1Actors:NULL;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){return ActorDamageRecord(l->entity,l->serial)!=NULL;}
static int G_Cod1DamageTableCurrent(uint64_t epoch){return epoch==actor.epoch;}
static int G_Cod1GscMapPoseCurrent(const C1MCRequest*q,const C1MCPrepared*row){
    return valid&&q==&request&&row==&prepared&&q->gameFrame==20&&q->now==1000;
}
static int ActorMapPublishCurrent(C1MapPoseCall*c){
    return G_Cod1GscMapPoseCurrent(c->clock.q,c->borrowed)&&ActorLeaseValid(&c->clock.owner.lease);
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->states;}
static int ActorDamageAdmitted(cod1ActorRecord_t*a,uint64_t runtime,const C1ScriptDamage*p){
    return runtime==19&&a==cod1Actors&&p->take>0;
}
static int G_Cod1ActorDamageComplete(GscEntityRef ref,uint64_t serial,uint64_t runtime,
                                    const float*point,const C1ScriptDamage*p,int killed){
    cod1ActorRecord_t*a=ActorDamageRecord(ref,serial);
    cod1ActorCriticalState_t queue;
    assert(a&&runtime==19&&killed&&a->alive&&!p->hasDirection&&p->take>0);
    assert(!memcmp(point,g_entities[ref.slot].r.currentOrigin,12));
    assert(SDQueuePlan(&a->states,1,2,0,&queue)==SD_PENDING);
    a->states=queue;a->alive=0;done++;
    return 1;
}
/* damage owner */

typedef struct GscSession {
    int busy,abort_requested,root_map_enabled,event_payloads_enabled,structs_enabled;
    struct {char error[2];int state;uint64_t session_id;}view;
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
    request.binding.key.runtime=19;request.gameFrame=20;request.now=1000;
    prepared.lease=(cod1ActorLease_t){actor,81,0};
    c.clock.q=&request;c.borrowed=&prepared;c.clock.owner=prepared;
    a->alive=a->nativeData.entity.takedamage=a->nativeData.entity.cell01bc=a->nativeData.entity.cell01c0=1;
    a->states.stack[0]=2;cod1DamageTable.values[2]=4;
    g_entities[actor.slot].r.currentOrigin[0]=32;
    return c;
}
static void deferred(int stack,int hp,int protection,int allow){
    Trial t;
    start(&t,stack,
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
    a->states.stack[1]=protection;a->states.top=1;e->health=hp;
    assert(G_Cod1ActorDamageApply(actor,81,19,300.0f,point,&plan)==C1_DAMAGE_APPLIED);
    assert(a->deathPendingD0&&plan.prevented&&plan.take==hp-1&&e->health==1);
    a->allowDeathCC=allow;e->health=hp;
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
    assert(e->health==(hp>331?-999:hp-4*(hp+1)));
    assert(a->states.command_count==1&&!a->states.top&&a->states.stack[0]==6);
    assert(ActorMapDeferredHit(&c)&&done==1&&!session.busy);
    bucket(&t,50);
    expect(&t,0,5);expect(&t,1,6);expect(&t,2,(hp+1)*4);finish(&t,3);
}
int main(void){
    for(int stack=0;stack<2;stack++){
        lifecycle(stack);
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
                       "int G_Cod1ActorDamageDeferredRead("))
    bridge = (ROOT / "src/game/cod1_gsc/gsc_session_world_event.inc").read_text(encoding="utf-8")
    return (CHECK.replace("/* damage owner */", owner)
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
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", CAMPAIGN / "src/game", "/I", HOST.parent, "chain.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "chain.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()

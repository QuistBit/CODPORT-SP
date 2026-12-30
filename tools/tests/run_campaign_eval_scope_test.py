"""Differential checks of the actor expression scope and its control boundaries.

Use the actual VM and Session selector with controlled GAME gates and field
providers. Run the separate native GAME admission test for the live reply.
This test does not execute the game or use installed PK3 files.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_actor_eye_query_test import function
from gsc_unexpected_readers import NO_PLACED
from run_campaign_vehicle_event_test import ROOT, stage


INTRO = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "gsc_fixture.c"
""" + NO_PLACED + r"""
#include "gsc_session.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
struct GscSession {
    GscSessionSnapshot view;
    GscRuntime *runtime;
    const GscProgram *program;
    int busy,abort_requested,entities_enabled,actor_program_enabled,actor_bootstrap_enabled;
    int map_actor_program_enabled,turret_program_admitted,root_map_enabled;
    int map_developer_selected,developer_selected,animation_namespace_enabled;
    int start_origin_enabled,turret_program_enabled,actor_program_busy,actor_map_busy;
    int animation_namespace_map_busy;
    GscEntityHost entities;
    GscMapExecutionCertificate animation_namespace_map,root_map;
    GscDeveloperScriptSelection developer;
    GscSessionActorBootstrapHost actor_bootstrap;
    struct {unsigned count;} map_animation_names;
    const void *animation_namespace_catalogs[GSC_MAP_ANIMATION_CATALOGS];
};
static GscRuntime v;
static GscProgram p;
static GscSession s;
static Expr expressions[24];
static Instr instructions[24];
static Func functions[4];
static char modules[1][MAX_MODULE_PATH]={"maps/test"};
static int setting_reads,actor_reads,allocation_reads,attempts,issued,mode;
static int generation,serial,enabled,allocated,action,shape,trap_shadow;
static int dispatch,reads,writes,foreign,sequence;
static float sink;
enum {
    SAME, PLACED_MATCH, LEGACY, ALIEN_DEVELOPER, WRONG_SESSION, WRONG_CATALOG, PLACED, RESERVED,
    BAD_PROGRAM, NO_FRAME, ALIEN_ACTOR, REENTER_SOURCE, WRONG_NAMESPACE, DISABLED,
    CHANGE_CONTROL, RETIRE_ACTOR, REUSE_SLOT, STOP_CLOCK, LOST_PROVIDER, WRONG_MAP,
    ALTER_TOKEN, REENTER_VM, BAD_FIELD, READ_REFUSED, WRITE_REFUSED, CHANGE_SESSION, END_CASES
};
enum { ARITHMETIC, CHILD, ENTRY, FIELD, STORE, LOOP, DYNAMIC, LAST_SHAPE };
static int active(void){return 1;}
static int alien_frame(void){++foreign;return 1;}
static int setting(uint64_t id){
    ++setting_reads;
    if(trap_shadow&&setting_reads==2)return 0;
    if(action==REENTER_SOURCE&&setting_reads==1){assert(!entity_task_current(&v));return 0;}
    return id==3&&enabled;
}
static int alien_developer(uint64_t id){++foreign;return setting(id);}
static int animation(uint64_t id){return id==5;}
static int developer_after(uint64_t id,uint64_t epoch,uint64_t session){
    return id==3&&epoch==5&&session==9;
}
static int cohort(uint64_t id){return id==13;}
static int allocation(void *u,const GscEntityRef *q){
    ++allocation_reads;
    return u==&v&&allocated&&q->epoch==5&&q->slot==4&&q->generation==generation;
}
static int session_entity_validate(void *u,const GscEntityRef *q){
    return u==&s&&s.entities.validate(s.entities.user,q);
}
static int certificate(const GscEntityRef *q,uint64_t id){
    ++actor_reads;
    return id==serial&&allocated&&q->epoch==5&&q->slot==4&&q->generation==generation;
}
static int alien_actor(const GscEntityRef *q,uint64_t id){++foreign;return certificate(q,id);}
int G_Cod1NativeAnimationFrame(const GscReadOnlyContext *c){return c->frame_active==active;}
int G_Cod1NativeActorReader(const GscEntityHost *h,const GscEntityRef *q,const GscReadOnlyContext *c){
    return h==&s.entities&&h->user==&v&&h->validate==allocation&&q->slot==4&&
        c->actor_current==certificate&&action!=RESERVED;
}
int G_Cod1NativeAnimationPair(const GscSession *h,uint64_t id,
    GscMapExecutionCertificate root,GscMapExecutionCertificate dev,GscDeveloperAfterProgram after){
    return h==&s&&id==9&&root.current==animation&&root.receipt==5&&dev.current==setting&&
           dev.receipt==3&&after==developer_after;
}
int G_Cod1NativeAnimationCohort(GscMapExecutionCertificate c){
    return c.current==cohort&&c.receipt==13;
}
int G_Cod1PlacedExpressionCohort(const GscSessionActorBootstrapHost *h){
    return action==PLACED_MATCH&&h==&s.actor_bootstrap&&h->placed_count==1&&
        h->spawner_count==1&&G_Cod1NativeAnimationCohort(h->map_certificate);
}
int G_Cod1ProgramValuesActive(void){return mode&&action!=DISABLED;}
int G_Cod1ProgramActivation(const GscMapExecutionCertificate *dev,int *native){
    int ok;
    assert(v.entity_certificate_busy&&dev&&dev->current==setting&&native&&!*native);
    ++attempts;
    ok=dev->current(dev->receipt);
    if(ok&&action!=LEGACY){++issued;*native=1;}
    return ok;
}
ActorQueryValidator gsc_session_actor_query_validation(const GscRuntime *r,
    const GscReadOnlyContext *c,void *u,ActorQueryValidator alloc,const GscEntityRef *q,
    ActorQueryValidator validate,int stance){
    (void)r;(void)c;(void)u;(void)alloc;(void)q;(void)validate;(void)stance;
    assert(!"unexpected Actor query");return NULL;
}
int gsc_session_actor_receiver_read(const GscRuntime *,const GscReadOnlyContext *,void *,
    int (*)(void *,const GscEntityRef *),const GscEntityRef *);
static int classify(void*,const GscEntityRef*,const char*,char*,size_t);
int gsc_session_actor_classification(const GscRuntime *r,const GscReadOnlyContext *c,
    const GscEntityFieldHost *fields,ActorQueryValidator validate,const GscEntityRef *q,const char *name){
    return fields->classify==classify&&fields->user==&s&&
        gsc_session_actor_receiver_read(r,c,fields->user,validate,q)&&!strcmp(name,"sample");
}
"""

DRIVER = r"""
static void external_step(int n){
    Task *t=v.executing_task;
    ++dispatch;
    sequence=sequence*10+n;
    if(n==1)return;
    switch(action){
    case CHANGE_CONTROL:enabled=0;break;
    case CHANGE_SESSION:++s.view.session_id;break;
    case RETIRE_ACTOR:++serial;break;
    case REUSE_SLOT:++generation;break;
    case STOP_CLOCK:v.r243_time_root->closing=1;break;
    case LOST_PROVIDER:p.developer.certificate.current=alien_developer;break;
    case WRONG_MAP:t->map_certificate.receipt++;break;
    case ALTER_TOKEN:v.animation_namespace.runtime_identity++;break;
    case REENTER_VM:{
        int nested=0;
        assert(v.entity_field_busy);
        assert(results_guard_read(&v,t,37,&nested));
        assert(!eval_run(nested));
        break;
    }
    default:break;
    }
}
static int classify(void *u,const GscEntityRef *q,const char *name,char *err,size_t size){
    assert(u==&s&&q->slot==4&&!strcmp(name,"sample")&&err&&size);
    external_step(1);
    return action==BAD_FIELD?-1:shape==DYNAMIC?GSC_ENTITY_FIELD_DYNAMIC:GSC_ENTITY_FIELD_VALUE;
}
static int value_read(void *u,const GscEntityRef *q,const char *name,GscStringCastValue *out,char *err,size_t size){
    assert(u==&s&&q->slot==4&&!strcmp(name,"sample")&&out&&err&&size);
    ++reads;external_step(2);
    memset(out,0,sizeof(*out));
    out->type=4;out->number=2.75f;
    return action!=READ_REFUSED;
}
static int value_write(void *u,const GscEntityRef *q,const char *name,const GscStringCastValue *value,char *err,size_t size){
    assert(u==&s&&q->slot==4&&!strcmp(name,"sample")&&value&&value->type==4&&err&&size);
    ++writes;external_step(3);sink=value->number;
    return action!=WRITE_REFUSED;
}

typedef struct {
    int ok,status,retired,depth,budget,sequence,reads,writes,foreign,resultKind;
    float result,sink;
    char error[512];
} Outcome;

static void var(int i,const char *name){
    Expr *e=&expressions[i];e->kind=E_VAR;strcpy(e->name,name);
}
static void source(int i,int kind,int op,int a,int b){
    Expr *e=&expressions[i];e->kind=kind;e->op=op;e->a=a;e->b=b;e->float_arithmetic=2;
}
static void set(int i,const char *name,int expression){
    Instr *code=&instructions[i];code->kind=I_SET;code->expr=expression;strcpy(code->name,name);
}
static void assemble(Task *t){
    Frame *f=&t->frames[0];
    Value x={0},counter={0};
    memset(instructions,0,sizeof(instructions));memset(expressions,0,sizeof(expressions));
    memset(functions,0,sizeof(functions));
    p.code=instructions;p.expr=expressions;p.funcs=functions;
    p.modules=modules;p.code_count=6;p.expr_count=12;p.func_count=2;p.module_count=1;
    functions[0].start=0;functions[0].end=5;
    functions[1].start=5;functions[1].end=6;

    for(int k=0;k<6;k++){instructions[k].kind=I_EMPTY;instructions[k].line=10+k;}
    var(0,"x");
    source(1,E_CAST,GSC_CAST_INT,0,0);
    source(2,E_CAST,GSC_CAST_FLOAT,1,0);
    source(3,E_BINARY,'+',0,2);
    var(4,"self");
    expressions[5].kind=E_FIELD;expressions[5].a=4;
    strcpy(expressions[5].name,"sample");
    expressions[6].kind=E_SCOPED_CALL;expressions[6].target=1;
    var(7,"n");var(8,"answer");var(9,"zero");

    x.kind=V_NUMBER;x.number=6.5f;
    assert(assignment(&v,f,"x",x,11));
    scalar_integer(&counter,0);
    assert(assignment(&v,f,"zero",counter,11)&&assignment(&v,f,"n",counter,11));
    set(0,"answer",3);
    switch(shape){
    case CHILD:set(1,"discard",6);break;
    case ENTRY:instructions[1].kind=I_CALL;instructions[1].target=1;break;
    case FIELD:set(1,"x",5);break;
    case DYNAMIC:set(1,"discard",5);break;
    case STORE:instructions[1].kind=I_GAME_SET;instructions[1].dest=5;instructions[1].expr=3;break;
    case LOOP:{
        ResultsPending *pending=&t->results->pending[0];
        t->results->active[0]=1;t->results->written_frames=1;
        instructions[0].kind=I_WHILE;pending->instruction=0;pending->stage=2;
        pending->loop.kind=I_WHILE;pending->loop.cond=9;pending->loop.end=1;
        f->pc=1;
        break;
    }
    }
    instructions[2].kind=I_MUTATE;instructions[2].dest=7;
    instructions[2].expr=-1;instructions[2].op=GSC_MUT_INC;
    set(3,"answer",3);
    instructions[4].kind=I_RETURN;instructions[4].expr=8;
    instructions[5].kind=I_RETURN;instructions[5].expr=-1;
}

static int reserve_spare;
static Task *setup(Value *result){
    Task *t=v.tasks;
    Frame *f=&t->frames[0];
    memset(&s,0,sizeof(s));memset(t,0,sizeof(*t));
    v.executing_task=t;v.task_count=1;v.started=1;v.error[0]=0;
    v.r243_time_root->closing=0;
    v.state_enabled=v.entities_enabled=v.actor_animations_enabled=1;
    v.map_actor_animations_enabled=v.anim_data_enabled=v.animation_namespace_enabled=1;
    v.native_readonly_scan=1;v.array_token=17;
    v.lifetime_enabled=v.expand_map_tasks=1;
    v.r243_thread_start_enabled=v.r238_array_value_cow_enabled=1;
    v.scalar_switch_enabled=v.float_arithmetic_enabled=v.map_source_float_enabled=1;
    v.results_enabled=v.flow_enabled=v.names_enabled=v.entity_fields_enabled=1;
    v.entity_fields.user=&s;v.entity_fields.classify=classify;
    v.entity_fields.read=value_read;v.entity_fields.write=value_write;
    v.animation_namespace.program=&p;
    v.animation_namespace.runtime_identity=v.array_token;v.animation_namespace.identity=51;
    v.anim_data.receipt=5;v.anim_data.current=animation;
    v.animation_namespace.map_certificate=v.anim_data;
    v.entities.user=v.readonly_entity_user=&s;
    v.entities.validate=v.readonly_entity_validate=session_entity_validate;
    p.animation_namespace_selected=p.developer_selected=p.map_developer_selected=1;
    p.map_source_float_selected=p.r232_source_float_selected=p.float_arithmetic_selected=1;
    p.float_arithmetic_profile.precision_bits=53;
    p.float_arithmetic_profile.rounding=GSC_FLOAT_ROUND_NEAREST;
    p.function_program_token=83;
    p.developer.certificate.receipt=3;
    p.developer.certificate.current=action==ALIEN_DEVELOPER?alien_developer:setting;
    v.readonly_context.frame_active=action==NO_FRAME?alien_frame:active;
    v.readonly_context.actor_current=action==ALIEN_ACTOR?alien_actor:certificate;
    v.readonly_context.animation=v.readonly_context.developer_program=v.anim_data;
    v.readonly_context.developer=p.developer.certificate;
    v.readonly_context.developer_after_program=developer_after;
    v.readonly_context.map.receipt=13;v.readonly_context.map.current=cohort;
    generation=7;serial=19;enabled=action!=BAD_PROGRAM;allocated=1;
    setting_reads=actor_reads=allocation_reads=attempts=issued=0;
    dispatch=reads=writes=foreign=sequence=0;sink=0;

    t->serial=2;t->status=TASK_READY;t->depth=1;t->directory_slot=1;
    t->map_certificate=v.readonly_context.map;
    t->certificate.current=v.readonly_context.actor_current;t->certificate.serial=serial;
    t->certificate.owner.epoch=5;t->certificate.owner.generation=generation;
    t->certificate.owner.slot=4;
    t->initial_self.kind=V_ENTITY;t->initial_self.entity=t->certificate.owner;
    t->initial_thread_result=result;
    t->results=calloc(1,sizeof(*t->results));assert(t->results);
    f->self=t->initial_self;f->allocation=t->frame_sequence=1;
    f->classic=calloc(1,sizeof(*f->classic));assert(f->classic);
    assert(!v.classic_spare);
    if(reserve_spare)v.classic_spare=calloc(1,sizeof(ClassicFrameStorage));

    s.runtime=&v;s.program=&p;s.busy=s.root_map_enabled=s.actor_bootstrap_enabled=1;
    s.entities_enabled=s.actor_program_enabled=s.map_actor_program_enabled=1;
    s.map_developer_selected=s.developer_selected=s.animation_namespace_enabled=1;
    s.root_map=s.animation_namespace_map=v.anim_data;
    s.actor_bootstrap.map_certificate=t->map_certificate;
    s.actor_bootstrap.spawner_count=1;s.actor_bootstrap.placed_count=action==PLACED||action==PLACED_MATCH;
    s.entities.user=&v;s.entities.validate=allocation;
    s.map_animation_names.count=1;
    s.animation_namespace_catalogs[0]=action==WRONG_CATALOG?NULL:&p;
    s.developer=p.developer;s.view.state=GSC_SESSION_RUNNING;
    s.view.session_id=action==WRONG_SESSION?11:9;
    if(action==WRONG_NAMESPACE)s.animation_namespace_map.receipt=6;
    assemble(t);
    return t;
}
static void finish(Task *t){
    for(int k=0;k<MAX_FRAMES;k++){
        if(t->frames[k].classic)assert(t->frames[k].classic!=v.classic_spare);
        free(t->frames[k].classic);
    }
    free(t->results);free(v.classic_spare);v.classic_spare=NULL;
}
static Outcome run(int entry,int steps){
    Value result={0};
    Outcome out={0};Task *t;
    mode=entry;t=setup(&result);
    out.budget=steps;
    out.ok=run_task_results(&v,t,&out.budget);
    assert(!v.entity_certificate_busy&&!v.entity_field_busy&&!v.entity_method_busy);
    out.status=t->status;out.retired=t->context_retired;out.depth=t->depth;
    out.sequence=sequence;out.reads=reads;out.writes=writes;out.foreign=foreign;
    out.resultKind=result.kind;out.result=result.number;out.sink=sink;
    snprintf(out.error,sizeof(out.error),"%s",v.error);
    finish(t);
    return out;
}
static int compared,selected,rejected;
static void pair(int steps){
    Outcome reference=run(0,steps);
    int prior=setting_reads;
    assert(!issued&&!attempts);
    Outcome now=run(1,steps);
    if(memcmp(&reference,&now,sizeof(now))){
        fprintf(stderr,"mismatch shape=%d action=%d steps=%d spare=%d old=%d/%d/%d new=%d/%d/%d %s / %s\n",
            shape,action,steps,reserve_spare,reference.ok,reference.retired,reference.budget,
            now.ok,now.retired,now.budget,reference.error,now.error);
        assert(0);
    }
    if(!issued)assert(prior==setting_reads);
    if((action==SAME||action==PLACED_MATCH)&&steps==1000){
        if(!now.ok)fprintf(stderr,"shape=%d error=%s\n",shape,now.error);
        assert(now.ok&&now.resultKind==V_NUMBER);
        assert(now.result==(shape==FIELD?4.75f:12.5f));
        assert(now.reads==(shape==FIELD)&&now.writes==(shape==STORE));
        if(shape==DYNAMIC)assert(now.sequence==1);
        if(shape==STORE)assert(now.sink==12.5f);
        assert(issued);
        ++selected;
        printf("shape=%d spare=%d developer=%d/%d attempts=%d\n",shape,reserve_spare,
            prior,setting_reads,attempts);fflush(stdout);
#if GSC_EVAL_VERIFY
        assert(prior==setting_reads);
#else
        assert(prior>setting_reads);
#endif
    }
    if(action==LEGACY&&steps>0)assert(!issued&&attempts&&setting_reads==prior);
    if(action>=ALIEN_DEVELOPER&&action<=DISABLED)assert(!issued);
    if(steps==1000&&((action==READ_REFUSED&&shape==FIELD)||(action==WRITE_REFUSED&&shape==STORE)
       ||action==CHANGE_CONTROL||action==REUSE_SLOT||action==RETIRE_ACTOR||action==STOP_CLOCK||
         action==REENTER_SOURCE||action==BAD_PROGRAM||action==BAD_FIELD)){
        assert(!now.ok||now.retired||now.error[0]);
        ++rejected;
    }
    ++compared;
}
int main(void){
    v.program=&p;p.linked=1;
    v.r243_controller_enabled=v.r237_frame_buckets_enabled=v.advancing=v.entity_sequence_busy=1;
    assert(r243_time_root_construct(&v)&&v.r243_time_root);v.entity_sequence_busy=0;
    for(reserve_spare=0;reserve_spare<2;reserve_spare++){
        for(shape=ARITHMETIC;shape<LAST_SHAPE;shape++){
            for(action=SAME;action<END_CASES;action++){
                if(action>=CHANGE_CONTROL&&shape!=FIELD&&shape!=STORE)continue;
                pair(1000);
            }
            for(action=SAME;action<=PLACED_MATCH;action++)
                for(int steps=0;steps<=48;steps++)pair(steps);
        }
    }
#if GSC_EVAL_VERIFY
    shape=ARITHMETIC;action=SAME;trap_shadow=1;
    Outcome broken=run(1,1000);
    assert(!broken.ok&&issued==1&&setting_reads==2&&!broken.sequence);
    trap_shadow=0;
#endif
    v.r243_time_root->closing=0;v.error[0]=0;
    v.executing_task=NULL;v.task_count=0;v.advancing=0;
    assert(r243_time_root_free_begin(&v));r243_time_root_release_mains(&v);
    r243_time_root_free_end(&v);assert(!v.r243_time_root&&!r243_time_root_find(&v));
    printf("EvalScope comparisons=%d successful groups=%d explicit failures=%d checked=%d\n",
        compared,selected,rejected,GSC_EVAL_VERIFY);
    return 0;
}
"""


def body(game):
    session = (game / "cod1_gsc/gsc_session.c").read_text(encoding="utf-8")
    actor = (game / "cod1_gsc/gsc_session_actor_bootstrap.inc").read_text(encoding="utf-8")
    code = INTRO
    code += function(session, "static int session_map_scan_matches(")
    code += function(session, "int gsc_session_actor_receiver_read(")
    code += function(actor, "static int session_actor_native_pair(")
    code += function(session, "static int session_expression_readers(")
    code += function(session, "GscActivationReader gsc_session_actor_program_activation(")
    return code + DRIVER


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "scope.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"scope_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "scope.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()

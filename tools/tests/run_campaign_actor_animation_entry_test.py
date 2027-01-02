"""Check ordinary Actor call admission against the previous two entry checks.

Run the real VM request matcher, caller selection, Session lease and dispatch.
A controlled program, resource reader, execution certificate, map and receiver
exercise failure and mutation at dispatch without executing an animation.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_classification_test as fields
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import CAMPAIGN, stage


def edit(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


RUNTIME = r"""
    uint64_t array_token;
    int now_ms,actor_animations_enabled,flagged_all_enabled,flagged_all_restart_enabled;
    int r243_source_step_active,r243_controller_capture,r243_controller_busy;
    int r237_frame_open,advancing;
    void *r243_source_dispatch,*r402_source_dispatch;
    GscActorAnimationHost actor_animations;
    struct {uint64_t identity;} animation_namespace;
"""
SESSION = r"""
    int map_actor_animations_enabled,actor_animations_enabled;
    int map_flagged_all_enabled,actor_animation_end_enabled;
    uint64_t actor_animation_end_runtime,actor_animation_end_catalog;
    GscSessionActorProgramPlan actor_program;
    GscActorAnimationHost actor_animations;
"""
READERS = r"""
enum { MAX_FRAMES=3 };
static int dispatches,action,foreignAction,externalCalls,resourceCalls,actorCalls;
static int priorReader,savedResources;
static int session_map_ordinary_invoke(const SessionMapActorAnimationLease*,int (**)(void *));
int G_Cod1ProgramValuesActive(void){return 1;}
/* This guard fixture counts task reads. Real VM owner and time-root
 * handling are exercised in the dedicated integration fixture. */
static int actor_frame_task_current(GscRuntime *v,Task *t){
    assert(t==v->executing_task);
    return entity_task_current(v);
}
static int sourceCalls,validationCalls,frameCalls,programRetired;
static int external_frame(void){
    if(++frameCalls==2){
        if(foreignAction==1)++s.view.logical_ms;
        if(foreignAction==2){r.error[0]=1;return 0;}
        if(foreignAction==3)s.abort_requested=1;
    }
    return 1;
}
static int external_owner(const GscEntityRef *q,uint64_t serial){
    assert(q->slot==3&&serial==4);
    if(++externalCalls==2){
        if(foreignAction==1)retired=1;
        if(foreignAction==2)return 0;
        if(foreignAction==3)s.abort_requested=1;
    }
    return 1;
}
static int check_foreign_owner(void){
    return task.certificate.current!=external_owner||
        task.certificate.current(&task.certificate.owner,task.certificate.serial);
}
uint64_t gsc_runtime_instance_identity(const GscRuntime *v){return v->array_token;}
uint64_t gsc_runtime_program_identity(const GscRuntime *v){return v==&r?23:0;}
static int animation_namespace_scope(const GscRuntime *v){
    return v==&r&&v->animation_namespace_enabled&&v->program==&program;
}
static int r243_source_runtime_current(GscRuntime *v){
    if(v->r243_source_dispatch||v->r402_source_dispatch||v->r243_source_step_active)++sourceCalls;
    return 1;
}
static int anim_data_current(GscRuntime *v,Task *t){return v==&r&&t==&task;}
static int state_entity_live(GscRuntime *v,const GscEntityRef *q){return v->entities.validate(v->entities.user,q);}
static int Cod1ActorProgramCurrent(void *user,uint64_t epoch,uint64_t receipt){
    assert(s.actor_program_busy);++actorCalls;
    return !user&&epoch==7&&receipt==12&&!programRetired;
}
static int otherProgram(void *user,uint64_t epoch,uint64_t receipt){
    assert(s.actor_program_busy);++externalCalls;
    if(foreignAction==1&&externalCalls==3)retired=1;
    if(foreignAction==2&&externalCalls==3)s.abort_requested=1;
    if(foreignAction==3&&externalCalls==3)return 0;
    return !user&&epoch==7&&receipt==12;
}
static int foreignCurrent(void *ctx){
    (void)ctx;++externalCalls;
    if(foreignAction==1&&externalCalls==2)s.view.logical_ms++;
    if(foreignAction==2&&externalCalls==2)return 0;
    if(foreignAction==3&&externalCalls==2)s.abort_requested=1;
    return 1;
}
static int session_animation_resources_current(GscSession *ss){
    assert(ss==&s);++resourceCalls;
    return !s.abort_requested;
}
static int session_animation_namespace_private(const GscSession *v,const void *p,size_t n){
    (void)v;(void)p;(void)n;return 0;
}
static int R242ExactATRBytesEqual(const void *p,const void *q,size_t n){return !memcmp(p,q,n);}
static const R232ActorAnimationLease *mapModeLease;
static void *r243CommandActive;
"""
BRIDGE = r"""
static SessionMapActorAnimationLease *sessionMapValidation,*sessionMapCommandActive,*sessionMapModeActive;
static uintptr_t sessionMapValidationSerial,sessionMapCommandNonce;
static int MapSessionLookCaller(int (*current)(void*)){(void)current;return 0;}
static int session_map_command_current(void *p){(void)p;return 0;}
static int R243CommandExactCurrent(const GscActorAnimationRequest *q,int(*f)(void*),void *u){
    (void)q;(void)f;(void)u;return 0;
}
static int R243MapPathFlagged(const GscActorAnimationRequest *q,int(*f)(void*),void *u){
    return R243CommandExactCurrent(q,f,u);
}
static int R232MapPathMode(const GscRuntime *v,const GscActorAnimationRequest *q,int(*f)(void*),void *u){
    (void)v;return R243CommandExactCurrent(q,f,u);
}
static uint64_t R232MapModeFrame(const GscRuntime *v,const GscActorAnimationRequest *q,int(*f)(void*),void *u){
    return R232MapPathMode(v,q,f,u);
}
uint64_t MapSessionSideTask(const GscActorAnimationRequest*,int(*)(void*),void*,uint64_t,int);
static int dispatch(void *user,const GscActorAnimationRequest *q,char *e,size_t cap,
                    int(*current)(void*),void *ctx){
    SessionMapActorAnimationLease *l=sessionMapValidation;
    (void)user;(void)e;(void)cap;
    assert(l&&l->taken==-1&&q==&l->q&&l->nonce==(uintptr_t)ctx);
    ++dispatches;l->taken=2;
    if(action>=161&&action<=163){
        GscActorAnimationRequest copy=*q;
        /* Supply the GAME copy and host clock. Only the exact Session can
         * rebind them to this independent script task at logical time. */
        assert(q!=l->borrowed&&q->now_ms==1250&&l->borrowed->now_ms==1200);
        assert(MapSessionSideTask(q,current,ctx,4,0)==15);
        assert(!MapSessionSideTask(l->borrowed,current,ctx,4,0));
        assert(!MapSessionSideTask(&copy,current,ctx,4,0));
        assert(!MapSessionSideTask(q,current,ctx,5,0));
        assert(!MapSessionSideTask(q,current,(void*)(l->nonce+1),4,0));
        assert(!MapSessionSideTask(q,foreignCurrent,ctx,4,0));
#define DENY_SIDE(expr,undo) do{expr;assert(!MapSessionSideTask(q,current,ctx,4,0));undo;}while(0)
        DENY_SIDE(task.map_path_main=8,task.map_path_main=0);
        DENY_SIDE(task.serial++,task.serial--);
        DENY_SIDE(task.frames[0].pc++,task.frames[0].pc--);
        DENY_SIDE(task.context_retired=1,task.context_retired=0);
        DENY_SIDE(task.depth++,task.depth--);
        DENY_SIDE(r.r243_controller_busy=1,r.r243_controller_busy=0);
        DENY_SIDE(r.r243_controller_capture=1,r.r243_controller_capture=0);
        DENY_SIDE(r.r237_frame_open=0,r.r237_frame_open=1);
        DENY_SIDE(r.advancing=0,r.advancing=1);
        DENY_SIDE(l->q.notify[3]++,l->q.notify[3]--);
        DENY_SIDE(l->taken=1,l->taken=2);
        DENY_SIDE(l->initialSetTaken=1,l->initialSetTaken=0);
        DENY_SIDE(l->checking=1,l->checking=0);
#undef DENY_SIDE
        assert(current(ctx)&&MapSessionSideTask(q,current,ctx,4,0)==15);
        assert(!l->initialSetTaken&&!MapSessionSideTask(q,current,ctx,4,2));
        assert(MapSessionSideTask(q,current,ctx,4,1)==15);
        assert(l->initialSetTaken&&!MapSessionSideTask(q,current,ctx,4,1));
    }
    switch(action){
    case 1:return 0;
    case 2:s.view.logical_ms++;break;
    case 3:retired=1;break;
    case 4:expired=1;break;
    case 5:programRetired=1;break;
    case 6:l->q.notify[1]^=1;break;
    case 7:((GscActorAnimationRequest *)l->borrowed)->notify[2]^=1;break;
    case 8:l->forwardedOwner.generation++;break;
    case 9:cod1EntityGeneration[3]++;break;
    case 10:s.abort_requested=1;break;
    case 11:++validationCalls;assert(current(ctx));break;
    case 12:l->taken=1;break;
    case 13:++validationCalls;assert(!current((void*)(l->nonce+1)));break;
    case 14:++validationCalls;retired=1;assert(!current(ctx));break;
    case 15:++validationCalls;assert(current(ctx));s.actor_program.current=otherProgram;break;
    }
    return 1;
}
"""

TEST = r"""
typedef struct {
    int result,dispatched,retired,expired,aborted,error,dead,program,foreign,changed,validations,source,frame,reservations;
    int resources,programReads,mapReads,taskReads;
} Outcome;
static Outcome run(int prior,int fault,int effect,int extra){
    R232ActorAnimationLease vm={0};
    MapValidationInput input={0};
    GscActorAnimationRequest q={0},expected;
    int (*current)(void*)=actor_animation_current;
    char error[128]={0};
    Outcome answer={0};
    reset(0);
    mapModeLease=NULL;r243CommandActive=NULL;
    action=effect;foreignAction=extra;priorReader=prior;savedResources=0;
    dispatches=externalCalls=resourceCalls=actorCalls=sourceCalls=validationCalls=frameCalls=programRetired=0;
    sessionMapValidationSerial=42;sessionMapCommandNonce=16;
    sessionMapModeActive=sessionMapCommandActive=sessionMapValidation=NULL;
    task.depth=1;task.serial=15;task.frames[0].fn=7;task.frames[0].pc=4;
    s.actor_program.current=Cod1ActorProgramCurrent;
    s.actor_program.epoch=7;s.actor_program.receipt=12;
    s.view.origin_host_ms=50;s.view.last_host_ms=1250;
    s.actor_animations.invoke=dispatch;
    s.map_actor_animations_enabled=s.actor_animations_enabled=s.actor_animation_end_enabled=1;
    r.actor_animations_enabled=r.entity_method_busy=1;
    r.array_token=17;r.now_ms=1200;r.animation_namespace.identity=52;
    r.readonly_context.frame_active=GscCampaignScanActive;
    vm.runtime=&r;vm.task=&task;vm.serial=task.serial;vm.entity=task.certificate.owner;
    vm.instance=r.array_token;vm.catalog=r.animation_namespace.identity;vm.now=r.now_ms;
    q.entity=vm.entity;q.method=GSC_ACTOR_ANIMATION_SET;
    q.runtime_identity=vm.instance;q.catalog_identity=vm.catalog;q.now_ms=vm.now;
    if(effect>=161&&effect<=163){
        q.method=effect==161?GSC_ACTOR_ANIMATION_KNOB_ALL:
                 effect==162?GSC_ACTOR_ANIMATION_PRONE_NODES:GSC_ACTOR_ANIMATION_ENTER_PRONE;
        r.r237_frame_open=r.advancing=1;
    }
    expected=q;
    input.lease=&vm;input.current=current;input.context=&vm;
    input.borrowed=&q.entity;input.request=&q;input.expected=&expected;
    input.program=23;input.serial=4;input.depth=1;input.fn=7;input.pc=4;
    mapValidationInput=&input;
    switch(fault){
    case 0:break;
    case 1:mapValidationInput=NULL;break;
    case 2:input.request=&expected;break;
    case 3:input.borrowed=&expected.entity;break;
    case 4:input.expected=NULL;break;
    case 5:input.serial++;break;
    case 6:input.lease=NULL;break;
    case 7:input.context=NULL;break;
    case 8:input.current=foreignCurrent;break;
    case 9:vm.checking=1;break;
    case 10:mapModeLease=&vm;break;
    case 11:r243CommandActive=&vm;break;
    case 12:q.method=expected.method=GSC_ACTOR_ANIMATION_ANIM_MODE;break;
    case 13:q.method=expected.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;break;
    case 14:r.r243_source_step_active=1;break;
    case 15:r.r243_source_dispatch=&vm;break;
    case 16:r.r402_source_dispatch=&vm;break;
    case 17:r.r243_controller_capture=1;break;
    case 18:r.r243_controller_busy=1;break;
    case 19:r.state_enabled=0;break;
    case 20:r.state_arena_busy=1;break;
    case 21:r.entity_prepare_busy=1;break;
    case 22:r.entity_certificate_busy=1;break;
    case 23:expected.notify[63]=2;break;
    case 24:vm.catalog++;break;
    case 25:task.context_retired=1;break;
    case 26:task.status=TASK_DEAD;break;
    case 27:input.depth=0;break;
    case 28:input.depth=4;break;
    case 29:input.fn++;break;
    case 30:input.pc++;break;
    case 31:input.program++;break;
    case 32:task.certificate.serial++;break;
    case 33:task.returned_body.serial=4;break;
    case 34:task.map_certificate=program.developer.certificate;break;
    case 35:task.certificate.current=observer;break;
    case 36:task.certificate.owner.slot++;break;
    case 37:r.readonly_context.frame_active=external_frame;break;
    case 38:s.entities.validate=other_validator;break;
    case 39:s.entities.user=&task;break;
    case 40:cod1ScriptReservation[3]=8;break;
    case 41:s.actor_bootstrap.placed_count=1;break;
    case 42:s.actor_bootstrap.spawner_count=0;break;
    case 43:cod1ActorPrefix.placedRows=1;break;
    case 44:cod1ActorPrefix.runComplete=0;break;
    case 45:s.actor_program.current=otherProgram;break;
    case 46:s.actor_program.user=&r;break;
    case 47:s.actor_program.epoch++;break;
    case 48:s.actor_program.receipt++;break;
    case 49:s.actor_program_busy=1;break;
    case 50:r.native_readonly_scan=0;break;
    case 51:r.r55_breakdown_scope=1;break;
    case 52:r.readonly_context.developer_after_program=NULL;break;
    case 53:controls=0;break;
    case 54:selected=0;break;
    case 55:task.serial++;break;
    case 56:current=input.current=foreignCurrent;break;
    case 57:expired=1;break;
    case 58:programRetired=1;break;
    case 59:retired=1;break;
    case 60:sessionMapValidationSerial=UINTPTR_MAX;break;
    case 61:cod1EntityGeneration[3]++;break;
    case 62:s.developer.certificate.receipt++;break;
    case 63:s.actor_bootstrap.map_certificate.current=foreign_map;break;
    case 64:s.root_map.current=foreign_map;break;
    case 65:s.turret_program_enabled=1;break;
    case 66:s.start_origin_enabled=1;break;
    case 67:s.actor_map_busy=1;break;
    case 68:s.entities_enabled=0;break;
    case 69:input.look=(const GscActorLookRequest *)&q;break;
    case 70:input.lookExpected=(const GscActorLookRequest *)&q;break;
    case 71:input.program=0;break;
    case 72:r.readonly_context.actor_current=task.certificate.current=external_owner;break;
    case 73:r.readonly_entity_user=NULL;break;
    case 74:r.readonly_entity_validate=other_validator;break;
    case 75:r.entities.user=NULL;break;
    case 76:r.entities.validate=other_validator;break;
    case 77:s.animation_namespace_map.current=foreign_map;break;
    case 78:r.readonly_context.developer.current=foreign_map;break;
    case 79:r.readonly_context.developer_program.receipt++;break;
    case 80:r.readonly_context.animation.current=foreign_map;break;
    case 81:r.anim_data.current=foreign_map;break;
    case 82:s.root_map.receipt++;break;
    case 83:r.animation_refs_enabled=1;break;
    case 84:r.developer_admitted=1;break;
    case 85:program.developer_value_only=1;break;
    case 86:input.serial=0;break;
    case 87:vm.now++;break;
    case 88:vm.host.user=&s;break;
    case 89:s.actor_bootstrap.map_certificate.receipt++;break;
    case 90:task.returned_body.serial=task.certificate.serial;break;
    default:assert(0);
    }
    answer.result=(prior?previous_invoke:session_map_actor_animation_invoke)(
        &s,&q,error,sizeof(error),current,&vm);
    answer.dispatched=dispatches;answer.retired=retired;answer.expired=expired;
    answer.aborted=s.abort_requested;answer.error=!!r.error[0]||!!s.view.error[0];
    answer.dead=task.status==TASK_DEAD;answer.program=programRetired;answer.foreign=externalCalls+foreign;
    answer.changed=memcmp(&q,&expected,sizeof(q))!=0;
    answer.validations=validationCalls;answer.source=sourceCalls;answer.frame=frameCalls;
    answer.reservations=reserved;answer.resources=resourceCalls;answer.programReads=actorCalls;
    answer.mapReads=maps;answer.taskReads=checks;
    assert(!sessionMapValidation&&!sessionMapCommandActive&&!sessionMapModeActive);
    mapValidationInput=NULL;
    return answer;
}
static void compare(int fault,int action,int extra,int saved){
    Outcome before=run(1,fault,action,extra),after=run(0,fault,action,extra);
#if !defined(COD1_GSC_TEST_WIP) || !COD1_GSC_TEST_WIP
    saved=0;
#endif
    if(extra)assert(!before.result&&!before.dispatched);
    if(!fault){
        assert(before.dispatched==1);
        assert(before.result==(action==0||action==11||action==13||action==15));
        if(!action)assert(before.resources==(COD1_GSC_TEST_WIP?6:12)&&before.programReads==6&&before.mapReads==12&&before.taskReads==3);
    }
    {
        int held=0;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
        /* The first query completes before the effect. Successful nested
         * reads count separately. A foreign replacement at dispatch
         * cannot use the receipt on return. */
        static const int expected[16]={2,1,1,1,1,1,1,1,1,1,1,3,1,2,1,2};
        held=!fault?expected[action]:(fault==60);
#endif
        if(held!=savedResources){
            printf("case %d/%d/%d held %d/%d\n",fault,action,extra,held,savedResources);fflush(stdout);
            assert(0);
        }
#if COD1_VERIFY_ACTOR_FRAME && !COD1_ACTOR_FRAME_REFERENCE
        /* The independent validator restores the original second
         * resource read and adds a private task check on native hits. */
        before.taskReads+=held;
#else
        before.resources-=held;before.programReads-=held;before.mapReads-=held*2;
#endif
    }
    before.resources-=saved*2;before.programReads-=saved*2;
    before.mapReads-=saved*4;before.taskReads-=saved;
    if(memcmp(&before,&after,sizeof(before))){
        printf("case %d/%d/%d resources %d/%d task %d/%d\n",fault,action,extra,
           before.resources,after.resources,before.taskReads,after.taskReads);fflush(stdout);
        assert(0);
    }
    ++cases;
}
int main(void){
    int i;
    for(int kind=161;kind<=163;kind++){
        Outcome pose=run(0,0,kind,0);assert(pose.result&&pose.dispatched==1);
    }
    for(i=0;i<16;++i)compare(0,i,0,1);
    for(i=1;i<=90;++i)compare(i,0,0,i==60);
    for(i=1;i<=3;++i){compare(37,0,i,0);compare(45,0,i,0);compare(56,0,i,0);compare(72,0,i,0);}
    printf("PASS %u Actor animation entry cases, campaign=%d\n",cases,COD1_GSC_TEST_WIP);
    return 0;
}
"""


def body(game):
    cod=game / "cod1_gsc"
    read=lambda name: (cod / name).read_text(encoding="utf-8")
    main=lambda name: (CAMPAIGN / "src/game/gsc_host" / name).read_text(encoding="utf-8")
    vm=read("gsc_vm_r232_actor_animations.inc")
    boot=read("gsc_session_actor_bootstrap.inc")
    session=read("gsc_session_map_actor_animations.inc")
    mode=read("gsc_session_animation_namespace.inc")
    base=fields.body(game)
    code=base[:base.index("static void run(const char *name,int entry,")]
    code=edit(code,"    int status,context_retired;",
              "    int status,context_retired,depth; uint64_t serial,map_path_main; struct {int pc,fn;} frames[3];")
    code=edit(code,"static int entity_task_current(GscRuntime *rt){",
              "static int check_foreign_owner(void);\nstatic int entity_task_current(GscRuntime *rt){")
    code=edit(code,"    if(removeRef)rt->entity_fields.read_reference=NULL;",
              "    if(!check_foreign_owner())return 0;")
    code=edit(code,"struct GscRuntime {","struct GscRuntime {"+RUNTIME)
    code=edit(code,"struct GscSession {","struct GscSession {"+SESSION)
    lease=vm[vm.index("typedef struct {\n    GscRuntime *runtime;Task *task;"):vm.index("static int actor_animation_scope(")]
    descriptor=vm[vm.index("typedef struct {\n const R232ActorAnimationLease *lease;"):vm.index("/* The animation command and the look request")]
    holder=session[session.index("typedef struct {"):session.index("static int session_map_actor_animation_scope(")]
    game_host=main("g_cod1_actor_bootstrap_host.inc")
    code+='\n#include "gsc_map_ordinary_source.h"\n'+lease+descriptor+holder+READERS
    code+=fields.actor_only_bsp_reader(read("gsc_vm_state.inc"))
    code+=function(read("gsc_vm_state.inc"),"static int readonly_context_selected(const GscRuntime *r,")
    for name in ("actor_animation_scope","actor_same_native_reader","actor_readonly_entity_live","actor_animation_current"):
        code+=function(vm,"static int "+name+"(")
    code+=function(read("gsc_vm_state.inc"),"static int actor_query_entry(")
    code+=function(vm,"static int actor_animation_from_frame(")
    code+=function(vm,"int R232MapOrdinaryRead(")
    code+=function(game_host,"int G_Cod1NativeProgramReader(")
    code+=function(read("gsc_session_r237_frame_buckets.inc"),"static int session_r237_frame_resources_current(")
    code+=function(mode,"static int session_animation_namespace_overlap(")
    for name in ("session_actor_program_native_read","session_actor_program_current"):
        code+=function(boot,"static int "+name+"(")
    code+=BRIDGE
    for name in ("session_map_actor_animation_scope","session_map_actor_animation_resources",
                 "session_map_actor_animation_current","session_map_actor_animation_begin",
                 "session_map_validation_current","session_map_ordinary_invoke"):
        signature="static int "+name+"("
        if name=="session_map_ordinary_invoke":
            signature+="const SessionMapActorAnimationLease *l,int (**frame)(void *))"
        block=function(session,signature)
        if name=="session_map_actor_animation_current":
            block=edit(block,"int ordinary=entered&&","int ordinary=!priorReader&&entered&&")
            block=edit(block," if(ok&&ordinary){"," if(ok&&ordinary){++savedResources;")
        code+=block
    code+=function(vm,"uint64_t R232MapSideTask(")
    code+=function(session,"uint64_t MapSessionSideTask(")
    invoke=function(session,"static int session_map_actor_animation_invoke(")
    previous=edit(invoke,"static int session_map_actor_animation_invoke(","static int previous_invoke(")
    previous=edit(previous," ordinary=session_map_ordinary_invoke(&l,NULL);"," ordinary=0;")
    return code+previous+invoke+TEST


def shadow_body(game):
    """The verifier must catch a provider breaking its read-only contract."""
    code = body(game)
    code = code[:code.index("static void compare(int fault,")]
    code = edit(code, "static int priorReader,savedResources;",
                "static int priorReader,savedResources,poison,receiver,uses;")
    code = edit(code, "    return entity_task_current(v);",
                "    int ok=entity_task_current(v);++uses;if(poison)expired=1;return ok;")
    code = edit(code, "    answer.result=(prior?previous_invoke:session_map_actor_animation_invoke)(",
                """    if(receiver){
        SessionMapActorAnimationLease session={0};
        input.request=NULL;input.expected=NULL;input.serial=receiver==1?0:4;
        assert(session_map_actor_animation_begin(&s,&q.entity,q.runtime_identity,q.now_ms,
            &session,error,sizeof(error),current,&vm));
        session.taken=receiver==2?2:0;
        answer.result=session_map_actor_animation_current(&session);
        assert(!session.checking);
    }else answer.result=(prior?previous_invoke:session_map_actor_animation_invoke)(""")
    return code + r"""
int main(void){
    for(receiver=0;receiver<=2;++receiver){
        Outcome answer;
        poison=uses=0;
        answer=run(0,0,0,0);
        assert(answer.result&&!answer.aborted&&!answer.error&&uses==(receiver?1:2));
        poison=1;uses=0;
        answer=run(0,0,0,0);
        assert(!answer.result&&!answer.dispatched&&answer.aborted&&answer.error&&uses==1);
    }
    puts("PASS Actor frame verifier rejected 3 injected map changes");
    return 0;
}
"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        stage(path)
        (path/"actor-entry.c").write_text(body(path/"src/game"), encoding="utf-8")
        flags=["/Od","/fsanitize=address","/Zi"] if args.asan else ["/O2"]
        for campaign,verify in ((0,0),(1,0),(1,1)):
            image=f"actor-entry-{campaign}-{verify}.exe"
            subprocess.run(["cl","/nologo","/W3","/MT","/std:c11",*flags,f"/Fe{image}",
                            "/D_CRT_SECURE_NO_WARNINGS","/Isrc/game","/Isrc/game/cod1_gsc",
                            f"/DCOD1_VERIFY_ACTOR_FRAME={verify}",
                            f"/DCOD1_GSC_TEST_WIP={campaign}","actor-entry.c","/link","/incremental:no","/stack:8388608"],
                           check=True,cwd=path)
            subprocess.run([path/image],check=True,cwd=path)
        (path/"actor-shadow.c").write_text(shadow_body(path/"src/game"), encoding="utf-8")
        subprocess.run(["cl","/nologo","/W3","/MT","/std:c11",*flags,
                        "/D_CRT_SECURE_NO_WARNINGS","/Isrc/game","/Isrc/game/cod1_gsc",
                        "/DCOD1_GSC_TEST_WIP=1","/DCOD1_VERIFY_ACTOR_FRAME=1",
                        "actor-shadow.c","/link","/incremental:no","/stack:8388608"],
                       check=True,cwd=path)
        subprocess.run([path/"actor-shadow.exe"],check=True,cwd=path)


if __name__=="__main__":
    main()
